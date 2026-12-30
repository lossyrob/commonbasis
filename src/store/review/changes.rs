//! A bounded read of the project event sequence shared by receipts and publications.
use super::{Project, Publication, Receipt, Store, head, position};
use anyhow::{Context, Result, ensure};
use serde::Serialize;
use sqlx::{query, query_scalar};

#[derive(Serialize)]
#[serde(tag = "kind", rename_all = "snake_case")]
pub enum ProjectEvent {
    Receipt(Box<Receipt>),
    Publication(Box<Publication>),
}

impl ProjectEvent {
    fn event(&self) -> i64 {
        match self {
            Self::Receipt(r) => r.event,
            Self::Publication(p) => p.event,
        }
    }
}

#[derive(Serialize)]
pub struct ChangesPage {
    pub project: String,
    pub pin: String,
    pub revision: i64,
    pub through: i64,
    pub after: i64,
    pub after_revision: i64,
    pub read_through: i64,
    pub events: Vec<ProjectEvent>,
    pub next_cursor: Option<String>,
}

impl Store {
    pub async fn changes_page(
        &mut self,
        project: &Project,
        after_pin: Option<&str>,
        at: Option<&str>,
        cursor: Option<&str>,
        limit: i64,
    ) -> Result<ChangesPage> {
        ensure!(
            (1..=500).contains(&limit),
            "expected a page size from 1 to 500"
        );
        let resume;
        let (start, end) = if let Some(token) = cursor {
            ensure!(
                after_pin.is_none() && at.is_none(),
                "cannot combine a changes cursor with pins"
            );
            let rest = token
                .strip_prefix("changes:")
                .context("expected a changes cursor")?;
            let (revision, rest) = rest.split_once(':').context("invalid changes cursor")?;
            let (event, pin) = rest.split_once(':').context("invalid changes cursor")?;
            resume = format!("at:{}:{revision}:{event}", project.id);
            (Some(resume.as_str()), Some(pin))
        } else {
            (after_pin, at)
        };
        let (revision, through) = match end {
            Some(pin) => position(&mut self.db, project, pin, false).await?,
            None => (
                head(&mut self.db, &project.id, project.last_event).await?,
                project.last_event,
            ),
        };
        let (after_revision, after) = match start {
            Some(pin) => position(&mut self.db, project, pin, false).await?,
            None => (0, 0),
        };
        ensure!(
            (0..=through).contains(&after)
                && (0..=after).contains(&after_revision)
                && after_revision <= revision
                && revision - after_revision <= through - after,
            "inconsistent changes range"
        );
        ensure!(
            cursor.is_none() || (after > 0 && after < through),
            "invalid changes cursor"
        );

        // A view pin verifies the review head, but a missing receipt at
        // either boundary could otherwise pass unnoticed on a quiet read.
        let boundaries: Vec<i64> = query_scalar(
            "SELECT event FROM simplex_receipt WHERE project_id=$1 AND event IN ($2,$3)
             UNION ALL
             SELECT event FROM simplex_revision WHERE project_id=$1 AND event IN ($2,$3)",
        )
        .bind(&project.id)
        .bind(after)
        .bind(through)
        .fetch_all(&mut self.db)
        .await?;
        for event in [after, through] {
            ensure!(
                event == 0 || boundaries.iter().filter(|&&e| e == event).count() == 1,
                "missing or duplicate boundary event {event}"
            );
        }

        // Each table has a unique (project_id, event) index. Bound both
        // reads by the same event interval before decoding any bodies.
        let read_through = after + limit.min(through - after);
        // A range covering a substantial minority of a project can make
        // PostgreSQL scan the entire receipt table, even for one small
        // page. Seek each of the <=500 consecutive event numbers instead.
        // OFFSET 0 retains the correlated probe without hiding duplicates.
        let postgres = self.postgres_endpoint.is_some();
        let receipts = if postgres {
            query(
                "SELECT r.* FROM generate_series(1::bigint, $3::bigint - $2::bigint) s(i)
                 CROSS JOIN LATERAL (SELECT * FROM simplex_receipt
                 WHERE project_id=$1 AND event=$2+s.i OFFSET 0) r",
            )
            .bind(&project.id)
            .bind(after)
            .bind(read_through)
            .fetch_all(&mut self.db)
            .await?
            .into_iter()
            .map(Receipt::read)
            .collect::<Result<Vec<_>>>()?
        } else {
            self.inbox_page(project, after, read_through, limit)
                .await?
                .0
        };
        let mut events: Vec<_> = receipts
            .into_iter()
            .map(Box::new)
            .map(ProjectEvent::Receipt)
            .collect();
        let rows = query(if postgres {
            "SELECT r.* FROM generate_series(1::bigint, $3::bigint - $2::bigint) s(i)
             CROSS JOIN LATERAL (SELECT * FROM simplex_revision
             WHERE project_id=$1 AND event=$2+s.i OFFSET 0) r"
        } else {
            "SELECT * FROM simplex_revision WHERE project_id=$1 AND event > $2 AND event <= $3"
        })
        .bind(&project.id)
        .bind(after)
        .bind(read_through)
        .fetch_all(&mut self.db)
        .await?;
        for row in rows {
            events.push(ProjectEvent::Publication(Box::new(Publication::read(row)?)));
        }
        events.sort_unstable_by_key(ProjectEvent::event);
        ensure!(
            events.len() as i64 == read_through - after,
            "missing or duplicate project event"
        );
        let mut reviewed = after_revision;
        for (event, previous) in events.iter().zip(after..read_through) {
            ensure!(
                event.event() == previous + 1,
                "inconsistent event sequence after {previous}"
            );
            match event {
                // Schema 1 receipts lack this field and predate all
                // publications. Preserve the unknown value in the output.
                ProjectEvent::Receipt(r) => ensure!(
                    r.received_under
                        .map_or(reviewed == 0, |base| base == reviewed),
                    "inconsistent receipt revision at event {}",
                    r.event
                ),
                ProjectEvent::Publication(p) => {
                    ensure!(
                        p.change.project.to_string() == project.id
                            && p.change.base == reviewed
                            && p.revision == reviewed + 1,
                        "inconsistent publication at event {}",
                        p.event
                    );
                    reviewed = p.revision;
                }
            }
        }
        ensure!(
            reviewed <= revision && revision - reviewed <= through - read_through,
            "inconsistent changes end revision"
        );
        let pin = format!("at:{}:{revision}:{through}", project.id);
        let next_cursor =
            (read_through < through).then(|| format!("changes:{reviewed}:{read_through}:{pin}"));
        Ok(ChangesPage {
            project: project.id.clone(),
            pin,
            revision,
            through,
            after,
            after_revision,
            read_through,
            events,
            next_cursor,
        })
    }
}
