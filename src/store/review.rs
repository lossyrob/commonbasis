//! Append-only, project-scoped changes. A stored receipt is never rewritten.
use super::{Project, Receipt, Relation, Store, by_request};
use anyhow::{Context, Result, ensure};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use sqlx::{AnyConnection, Connection, Row, any::AnyRow, query, query_scalar};
use std::collections::{BTreeMap, HashMap, HashSet};
use uuid::Uuid;

#[derive(Serialize, Deserialize, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Claim {
    pub id: String,
    pub text: String,
    pub scope: String,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub alternatives: Vec<String>,
}

#[derive(Serialize, Deserialize, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Evidence {
    pub source: String,
    pub revision: String,
    pub passage: String,
    pub sha256: String,
}

#[derive(Serialize, Deserialize, PartialEq, Copy, Clone)]
#[serde(rename_all = "snake_case")]
pub enum Disposition {
    Incorporated,
    NoChange,
}

#[derive(Serialize, Deserialize, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Input {
    pub receipt: Uuid,
    pub disposition: Disposition,
    pub reason: String,
}

#[derive(Serialize, Deserialize, PartialEq)]
#[serde(deny_unknown_fields)]
pub struct Change {
    pub project: Uuid,
    pub base: i64,
    pub claim: Claim,
    pub inputs: Vec<Input>,
    pub evidence: Vec<Evidence>,
    pub reason: String,
    pub holds: String,
    pub unknown: String,
    pub next: String,
}

impl Change {
    fn verify_evidence(&self) -> Result<()> {
        ensure!(
            !self.evidence.is_empty()
                && self
                    .evidence
                    .iter()
                    .all(|e| [&e.source, &e.revision, &e.passage]
                        .iter()
                        .all(|v| !v.trim().is_empty())),
            "retain at least one nonempty passage with its source and revision"
        );
        for evidence in &self.evidence {
            ensure!(
                format!("{:x}", Sha256::digest(evidence.passage.as_bytes())) == evidence.sha256,
                "evidence digest mismatch for {} at {}",
                evidence.source,
                evidence.revision
            );
        }
        Ok(())
    }

    fn selected(&self) -> impl Iterator<Item = Uuid> + '_ {
        self.inputs.iter().map(|input| input.receipt)
    }
}

#[derive(Serialize)]
pub struct Preview {
    pub digest: String,
    pub candidate: Change,
    pub inputs: Vec<Receipt>,
    pub challenges: Vec<Receipt>,
}

#[derive(Serialize)]
pub struct Publication {
    pub revision: i64,
    pub event: i64,
    pub reviewer: String,
    pub request: String,
    pub digest: String,
    pub change: Change,
}

#[derive(Serialize)]
pub struct Reading {
    pub last_reviewed: i64,
    pub carried_forward: bool,
    pub change: Change,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub challenges: Option<Vec<Receipt>>,
}

#[derive(Serialize)]
pub struct Account {
    pub revision: i64,
    pub pin: String,
    pub claims: BTreeMap<String, Reading>,
    pub considered: BTreeMap<String, Evaluation>,
}

#[derive(Serialize)]
pub struct Evaluation {
    pub revision: i64,
    pub claim: String,
    pub disposition: Disposition,
    pub reason: String,
}

pub(super) async fn head(db: &mut AnyConnection, project: &str, through: i64) -> Result<i64> {
    Ok(query_scalar(
        "SELECT COALESCE(max(revision),CAST(0 AS BIGINT)) FROM simplex_revision
                     WHERE project_id = $1 AND event <= $2",
    )
    .bind(project)
    .bind(through)
    .fetch_one(db)
    .await?)
}

pub(super) async fn cutoff(
    db: &mut AnyConnection,
    project: &Project,
    pin: &str,
    reviewed_only: bool,
) -> Result<i64> {
    let (kind, rest) = pin.split_once(':').context("expected a Simplex pin")?;
    let (id, rest) = rest
        .split_once(':')
        .context("expected a project and revision")?;
    ensure!(id == project.id, "pin belongs to a different project");
    if kind == "rev" {
        ensure!(reviewed_only, "use --reviewed-only with a revision pin");
        let revision = rest.parse::<i64>()?;
        if revision == 0 {
            return Ok(0);
        }
        return query_scalar("SELECT event FROM simplex_revision WHERE project_id=$1 AND revision=$2 AND event <= $3")
            .bind(id).bind(revision).bind(project.last_event)
            .fetch_optional(db).await?.context("invalid revision pin");
    }
    ensure!(kind == "at", "expected a view pin");
    let (revision, through) = rest
        .split_once(':')
        .context("expected at:project:revision:through")?;
    let through = through.parse::<i64>()?;
    ensure!(
        (0..=project.last_event).contains(&through)
            && head(db, id, through).await? == revision.parse::<i64>()?,
        "invalid view pin"
    );
    Ok(through)
}

impl Publication {
    fn read(row: AnyRow) -> Result<Self> {
        let change: Change = serde_json::from_str(row.try_get("change_json")?)?;
        change.verify_evidence()?;
        Ok(Self {
            revision: row.try_get("revision")?,
            event: row.try_get("event")?,
            reviewer: row.try_get("actor")?,
            request: row.try_get("request_id")?,
            digest: row.try_get("digest")?,
            change,
        })
    }
}

pub(super) async fn published(
    db: &mut AnyConnection,
    project: &str,
    actor: &str,
    key: Uuid,
) -> Result<Option<Publication>> {
    query("SELECT * FROM simplex_revision WHERE project_id=$1 AND actor=$2 AND request_id=$3")
        .bind(project)
        .bind(actor)
        .bind(key.to_string())
        .fetch_optional(db)
        .await?
        .map(Publication::read)
        .transpose()
}

// Walk down from the selected inputs only. Publishing holds the project write
// lock, so avoid loading every unrelated thread to find a new correction.
async fn related(
    db: &mut AnyConnection,
    project: &str,
    through: i64,
    selected: &[Uuid],
) -> Result<Related> {
    let mut records = HashMap::new();
    let mut children = HashMap::<Uuid, Vec<Uuid>>::new();
    for batch in selected.chunks(500) {
        let slots = (3..=batch.len() + 2)
            .map(|i| format!("${i}"))
            .collect::<Vec<_>>()
            .join(",");
        // CROSS JOIN keeps SQLite from scanning every event once per parent.
        let sql = format!(
            "WITH RECURSIVE linked(id) AS (
                 SELECT id FROM simplex_receipt
                 WHERE project_id=$1 AND event <= $2 AND id IN ({slots})
                 UNION
                 SELECT r.id FROM linked CROSS JOIN simplex_receipt r
                 WHERE r.project_id=$1 AND r.related_id=linked.id AND r.event <= $2
             )
             SELECT r.* FROM linked CROSS JOIN simplex_receipt r
             WHERE r.project_id=$1 AND r.id=linked.id"
        );
        let mut read = query(&sql).bind(project).bind(through);
        for id in batch {
            read = read.bind(id.to_string());
        }
        for row in read.fetch_all(&mut *db).await? {
            let id = Uuid::parse_str(row.try_get("id")?)?;
            if let std::collections::hash_map::Entry::Vacant(entry) = records.entry(id) {
                if let Some(parent) = row.try_get::<Option<&str>, _>("related_id")? {
                    children
                        .entry(Uuid::parse_str(parent)?)
                        .or_default()
                        .push(id);
                }
                entry.insert(Receipt::read(row)?);
            }
        }
    }
    Ok(Related { records, children })
}

struct Related {
    records: HashMap<Uuid, Receipt>,
    children: HashMap<Uuid, Vec<Uuid>>,
}

// A new evaluation can select just the correction. Keep watching prior inputs
// for that claim without representing them as freshly evaluated.
async fn claim_inputs(
    db: &mut AnyConnection,
    project: &str,
    revision: i64,
    claim: Option<&str>,
) -> Result<BTreeMap<String, HashSet<Uuid>>> {
    let mut inputs = BTreeMap::<String, HashSet<Uuid>>::new();
    let rows = query(
        "SELECT claim_id, receipt_id FROM simplex_claim_input
         WHERE project_id=$1 AND first_revision <= $2 AND (claim_id=$3 OR $3 IS NULL)",
    )
    .bind(project)
    .bind(revision)
    .bind(claim)
    .fetch_all(db)
    .await?;
    for row in rows {
        inputs
            .entry(row.try_get("claim_id")?)
            .or_default()
            .insert(Uuid::parse_str(row.try_get("receipt_id")?)?);
    }
    Ok(inputs)
}

impl Related {
    fn challenges(&self, mut reached: HashSet<Uuid>) -> Vec<Receipt> {
        let mut queue: Vec<_> = reached.iter().copied().collect();
        let mut pending = vec![];
        while let Some(id) = queue.pop() {
            for &child in self.children.get(&id).into_iter().flatten() {
                if reached.insert(child) {
                    queue.push(child);
                    let receipt = &self.records[&child];
                    if matches!(
                        &receipt.finding.relation,
                        Some(Relation::Challenges(_) | Relation::Corrects(_))
                    ) {
                        pending.push(receipt.clone());
                    }
                }
            }
        }
        pending.sort_by_key(|receipt| receipt.event);
        pending
    }
}

async fn prepare(
    db: &mut AnyConnection,
    project: &Project,
    candidate: Change,
    through: i64,
) -> Result<Preview> {
    ensure!(
        candidate.project.to_string() == project.id,
        "change belongs to a different project"
    );
    ensure!(
        head(db, &project.id, through).await? == candidate.base,
        "stale_base: review the current revision"
    );
    let claim = &candidate.claim;
    for text in [
        &claim.id,
        &claim.text,
        &claim.scope,
        &candidate.reason,
        &candidate.holds,
        &candidate.unknown,
        &candidate.next,
    ] {
        ensure!(
            !text.trim().is_empty(),
            "claim, scope and review grounds must not be empty"
        );
    }
    ensure!(
        claim
            .alternatives
            .iter()
            .all(|text| !text.trim().is_empty()),
        "empty alternative"
    );
    candidate.verify_evidence()?;
    let selected: Vec<_> = candidate.selected().collect();
    ensure!(
        !selected.is_empty()
            && selected.iter().collect::<HashSet<_>>().len() == selected.len()
            && candidate
                .inputs
                .iter()
                .all(|input| !input.reason.trim().is_empty()),
        "select distinct input receipts and explain each disposition"
    );
    let mut prior = claim_inputs(db, &project.id, candidate.base, Some(&claim.id)).await?;
    let mut watched = prior.remove(&claim.id).unwrap_or_default();
    watched.extend(&selected);
    let roots: Vec<_> = watched.iter().copied().collect();
    let linked = related(db, &project.id, through, &roots).await?;
    let inputs = selected
        .iter()
        .map(|id| {
            linked
                .records
                .get(id)
                .cloned()
                .with_context(|| format!("unknown input: {id}"))
        })
        .collect::<Result<Vec<_>>>()?;
    let challenges = linked.challenges(watched);
    let digest = format!(
        "{:x}",
        Sha256::digest(serde_json::to_vec(&(&candidate, &inputs, &challenges))?)
    );
    Ok(Preview {
        digest,
        candidate,
        inputs,
        challenges,
    })
}

impl Store {
    pub async fn cutoff(
        &mut self,
        project: &Project,
        pin: &str,
        reviewed_only: bool,
    ) -> Result<i64> {
        cutoff(&mut self.db, project, pin, reviewed_only).await
    }

    pub async fn preview(&mut self, project: &Project, candidate: Change) -> Result<Preview> {
        prepare(&mut self.db, project, candidate, project.last_event).await
    }

    pub async fn publish(
        &mut self,
        project: &Project,
        change: Change,
        digest: &str,
        key: Uuid,
    ) -> Result<Publication> {
        let mut tx = self.db.begin_with(self.begin_statement(true)).await?;
        let event: i64 = query_scalar(
            "UPDATE simplex_project SET last_event=last_event+1
                                   WHERE id=$1 RETURNING last_event",
        )
        .bind(&project.id)
        .fetch_one(&mut *tx)
        .await?;
        if let Some(old) = published(&mut tx, &project.id, &self.actor, key).await? {
            tx.rollback().await?;
            ensure!(
                old.change == change && old.digest == digest,
                "request_conflict: different publication"
            );
            return Ok(old);
        }
        ensure!(
            by_request(&mut tx, &project.id, &self.actor, key)
                .await?
                .is_none(),
            "request_conflict: key used for submission"
        );
        let preview = prepare(&mut tx, project, change, event - 1).await?;
        ensure!(
            preview.digest == digest,
            "review_changed: candidate or inputs changed; preview again"
        );
        let row = query(
            "INSERT INTO simplex_revision
             (project_id, revision, event, actor, request_id, digest, change_json)
             VALUES ($1,$2,$3,$4,$5,$6,$7) RETURNING *",
        )
        .bind(&project.id)
        .bind(preview.candidate.base + 1)
        .bind(event)
        .bind(&self.actor)
        .bind(key.to_string())
        .bind(digest)
        .bind(serde_json::to_string(&preview.candidate)?)
        .fetch_one(&mut *tx)
        .await?;
        let result = Publication::read(row)?;
        for input in &result.change.inputs {
            query(
                "INSERT INTO simplex_claim_input (project_id, claim_id, receipt_id, first_revision)
                 VALUES ($1,$2,$3,$4) ON CONFLICT (project_id, claim_id, receipt_id) DO NOTHING",
            )
            .bind(&project.id)
            .bind(&result.change.claim.id)
            .bind(input.receipt.to_string())
            .bind(result.revision)
            .execute(&mut *tx)
            .await?;
        }
        tx.commit().await?;
        Ok(result)
    }

    pub async fn history(&mut self, project: &Project, through: i64) -> Result<Vec<Publication>> {
        query(
            "SELECT * FROM simplex_revision WHERE project_id=$1 AND event <= $2 ORDER BY revision",
        )
        .bind(&project.id)
        .bind(through)
        .fetch_all(&mut self.db)
        .await?
        .into_iter()
        .map(Publication::read)
        .collect()
    }

    pub async fn account(
        &mut self,
        project: &Project,
        through: i64,
        pending: bool,
    ) -> Result<Account> {
        let history = self.history(project, through).await?;
        let revision = history.last().map_or(0, |r| r.revision);
        let mut claims = BTreeMap::new();
        let mut considered = BTreeMap::new();
        for item in history {
            for input in &item.change.inputs {
                considered.insert(
                    input.receipt.to_string(),
                    Evaluation {
                        revision: item.revision,
                        claim: item.change.claim.id.clone(),
                        disposition: input.disposition,
                        reason: input.reason.clone(),
                    },
                );
            }
            claims.insert(
                item.change.claim.id.clone(),
                Reading {
                    last_reviewed: item.revision,
                    carried_forward: item.revision != revision,
                    change: item.change,
                    challenges: None,
                },
            );
        }
        if pending && !claims.is_empty() {
            let mut watched = claim_inputs(&mut self.db, &project.id, revision, None).await?;
            let selected: Vec<_> = watched.values().flatten().copied().collect();
            let linked = related(&mut self.db, &project.id, through, &selected).await?;
            for (id, claim) in &mut claims {
                let prior = watched.remove(id).context("missing claim inputs")?;
                claim.challenges = Some(linked.challenges(prior));
            }
        }
        Ok(Account {
            revision,
            pin: if pending {
                format!("at:{}:{revision}:{through}", project.id)
            } else {
                format!("rev:{}:{revision}", project.id)
            },
            claims,
            considered,
        })
    }
}
