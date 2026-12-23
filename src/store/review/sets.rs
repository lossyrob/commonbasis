//! One reviewed sequence, committed together as ordinary schema 4 revisions.
use super::{Change, Preview, Project, Publication, Store, prepare};
use crate::store::evidence;
use anyhow::{Context, Result, ensure};
use serde::Serialize;
use sha2::{Digest, Sha256};
use sqlx::{AnyConnection, Connection, query, query_scalar};
use std::collections::HashSet;
use uuid::Uuid;

#[derive(Serialize)]
pub struct SetPreview {
    pub destination: String,
    pub reviewer: String,
    pub through: i64,
    pub digest: String,
    pub requests: Vec<Uuid>,
    pub changes: Vec<Preview>,
}

#[derive(Serialize)]
pub struct SetPublication {
    pub destination: String,
    pub digest: String,
    pub pin: String,
    pub revisions: Vec<Publication>,
}

fn check_members(changes: &[Change]) -> Result<()> {
    ensure!(
        (1..=64).contains(&changes.len()),
        "expected 1 to 64 changes"
    );
    let mut claims = HashSet::new();
    ensure!(
        changes.iter().all(|change| claims.insert(&change.claim.id)),
        "review each claim only once per set"
    );
    Ok(())
}

fn set_digest(destination: &str, reviewer: &str, members: Vec<&str>) -> Result<String> {
    Ok(evidence::digest(&serde_json::to_vec(&(
        "simplex-set-v1",
        destination,
        reviewer,
        members,
    ))?))
}

// The caller can recover every request before sending anything. A retry needs
// the reviewed file and digest, not a second journal or a newly generated key.
fn requests(digest: &str, count: usize) -> Vec<Uuid> {
    (0..count)
        .map(|i| {
            let hash = Sha256::digest(format!("simplex-member-v1:{digest}:{i}"));
            let mut bytes = [0; 16];
            bytes.copy_from_slice(&hash[..16]);
            uuid::Builder::from_custom_bytes(bytes).into_uuid()
        })
        .collect()
}

async fn prepare_set(
    db: &mut AnyConnection,
    project: &Project,
    changes: Vec<Change>,
    through: i64,
) -> Result<Vec<Preview>> {
    let mut previews = Vec::with_capacity(changes.len());
    for (index, change) in changes.into_iter().enumerate() {
        let preview = prepare(db, project, change, through, &previews)
            .await
            .with_context(|| format!("change {}", index + 1))?;
        previews.push(preview);
    }
    Ok(previews)
}

// Check both request namespaces in two reads regardless of set size. Never
// turn a partial match (e.g. a key used by a single publish) into a resume.
async fn prior_set(
    db: &mut AnyConnection,
    project: &Project,
    actor: &str,
    keys: &[Uuid],
) -> Result<Vec<Publication>> {
    let slots = (3..keys.len() + 3)
        .map(|i| format!("${i}"))
        .collect::<Vec<_>>()
        .join(",");
    let filter = format!("WHERE project_id=$1 AND actor=$2 AND request_id IN ({slots})");
    let notes = format!("SELECT count(*) FROM simplex_receipt {filter}");
    let revisions = format!("SELECT * FROM simplex_revision {filter} ORDER BY revision");
    let mut notes = query_scalar::<_, i64>(&notes).bind(&project.id).bind(actor);
    let mut revisions = query(&revisions).bind(&project.id).bind(actor);
    for key in keys {
        notes = notes.bind(key.to_string());
        revisions = revisions.bind(key.to_string());
    }
    ensure!(
        notes.fetch_one(&mut *db).await? == 0,
        "request_conflict: key used for submission"
    );
    revisions
        .fetch_all(db)
        .await?
        .into_iter()
        .map(Publication::read)
        .collect()
}

impl Store {
    pub async fn preview_set(
        &mut self,
        project: &Project,
        changes: Vec<Change>,
        expected: &str,
    ) -> Result<SetPreview> {
        check_members(&changes)?;
        let destination = self.check_destination(project, expected).await?;
        let through = project.last_event;
        let changes = prepare_set(&mut self.db, project, changes, through).await?;
        let digest = set_digest(
            &destination,
            &self.actor,
            changes.iter().map(|p| p.digest.as_str()).collect(),
        )?;
        Ok(SetPreview {
            destination,
            reviewer: self.actor.clone(),
            through,
            requests: requests(&digest, changes.len()),
            digest,
            changes,
        })
    }

    pub async fn publish_set(
        &mut self,
        project: &Project,
        changes: Vec<Change>,
        expected: &str,
        digest: &str,
    ) -> Result<SetPublication> {
        check_members(&changes)?;
        let destination = self.check_destination(project, expected).await?;
        let keys = requests(digest, changes.len());
        let mut tx = self.db.begin_with(self.begin_statement(true)).await?;
        // Lock once and reserve contiguous events. Failed validation and
        // committed retries roll back the entire reservation.
        let through: i64 = query_scalar(
            "UPDATE simplex_project SET last_event=last_event+$2 WHERE id=$1 RETURNING last_event-$2",
        )
        .bind(&project.id)
        .bind(changes.len() as i64)
        .fetch_one(&mut *tx)
        .await?;
        let mut revisions = prior_set(&mut tx, project, &self.actor, &keys).await?;
        if revisions.is_empty() {
            let previews = prepare_set(&mut tx, project, changes, through).await?;
            let current = set_digest(
                &destination,
                &self.actor,
                previews.iter().map(|p| p.digest.as_str()).collect(),
            )?;
            ensure!(
                current == digest,
                "review_changed: review the entire set again"
            );
            for (i, (preview, key)) in previews.into_iter().zip(keys).enumerate() {
                let event = through + i as i64 + 1;
                revisions.push(Self::record(&mut tx, &self.actor, preview, event, key).await?);
            }
            tx.commit().await?;
        } else {
            tx.rollback().await?;
            ensure!(
                revisions.len() == changes.len()
                    && revisions
                        .iter()
                        .zip(&keys)
                        .zip(&changes)
                        .all(|((p, key), change)| p.request == key.to_string()
                            && p.change == *change)
                    && revisions
                        .windows(2)
                        .all(|w| w[1].event == w[0].event + 1 && w[1].revision == w[0].revision + 1)
                    && set_digest(
                        &destination,
                        &self.actor,
                        revisions.iter().map(|p| p.digest.as_str()).collect()
                    )? == digest,
                "request_conflict: incomplete or different change set; inspect history"
            );
        }
        let last = revisions.last().context("empty publication")?;
        Ok(SetPublication {
            destination,
            digest: digest.to_owned(),
            pin: format!("at:{}:{}:{}", project.id, last.revision, last.event),
            revisions,
        })
    }
}
