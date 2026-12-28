//! Project participation in the selected store, with a separate ordering and
//! lifecycle from the append-only project. A failed capture never rolls back
//! a contribution and cannot advance a review pin.
use super::{Project, Store, evidence};
use anyhow::{Context, Result, ensure};
use serde_json::{Value, json};
use sqlx::{AnyConnection, Connection, Row, query, query_scalar};
use std::collections::HashMap;
use uuid::Uuid;

const SQL: &str = include_str!("../../migrations/activity-001.sql");
const UNAVAILABLE: &str =
    "activity unavailable: check activity tables and permissions with the maintainer";

fn checksum() -> String {
    evidence::digest(SQL.replace("\r\n", "\n").as_bytes())
}

async fn installed(db: &mut AnyConnection, postgres: bool) -> Result<bool> {
    let exists = if postgres {
        "SELECT count(*) FROM information_schema.tables WHERE table_schema=current_schema() AND table_name='simplex_activity_schema'"
    } else {
        "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='simplex_activity_schema'"
    };
    if query_scalar::<_, i64>(exists).fetch_one(&mut *db).await? == 0 {
        return Ok(false);
    }
    let versions = query("SELECT version,checksum FROM simplex_activity_schema")
        .fetch_all(db)
        .await?;
    ensure!(
        versions.len() == 1
            && versions[0].try_get::<i64, _>("version")? == 1
            && versions[0].try_get::<String, _>("checksum")? == checksum(),
        "incompatible activity schema"
    );
    Ok(true)
}

pub(super) async fn provision(db: &mut AnyConnection, postgres: bool) -> Result<()> {
    if !installed(db, postgres).await? {
        sqlx::raw_sql(SQL).execute(&mut *db).await?;
        query("INSERT INTO simplex_activity_schema VALUES (1, $1)")
            .bind(checksum())
            .execute(db)
            .await?;
    }
    Ok(())
}

async fn advance(db: &mut AnyConnection, project: &str) -> Result<i64> {
    query_scalar(
        "INSERT INTO simplex_activity_head(project_id,last_seq)
        SELECT $1,1 FROM simplex_activity_schema WHERE version=1 AND checksum=$2
        AND (SELECT count(*) FROM simplex_activity_schema)=1
        ON CONFLICT(project_id) DO UPDATE SET last_seq=simplex_activity_head.last_seq+1
        RETURNING last_seq",
    )
    .bind(project)
    .bind(checksum())
    .fetch_one(db)
    .await
    .context(UNAVAILABLE)
}

pub enum Filter<'a> {
    All,
    Session(&'a str),
    Operation(&'a str),
    Attempt(Uuid),
    Reference(&'static str, String),
}

impl Store {
    pub async fn activity_installed(&mut self) -> Result<bool> {
        installed(&mut self.db, self.postgres_endpoint.is_some()).await
    }

    pub fn actor(&self) -> &str {
        &self.actor
    }

    /// Only call after the project operation and output, on the outgoing
    /// connection. Bound the wait behind other writers on both backends.
    pub async fn capture(&mut self, project: &Project, id: Uuid, entry: &Value) -> Result<()> {
        // Serialize before taking the writer lock, even for large connected results.
        let detail = entry.to_string();
        if self.postgres_endpoint.is_none() {
            query("PRAGMA busy_timeout=150")
                .execute(&mut self.db)
                .await?;
        }
        let mut tx = self.db.begin_with(self.begin_statement(true)).await?;
        if self.postgres_endpoint.is_some() {
            query("SET LOCAL lock_timeout='250ms'")
                .execute(&mut *tx)
                .await?;
        }
        let seq = advance(&mut tx, &project.id).await?;
        query("INSERT INTO simplex_activity (project_id,seq,attempt,session_label,operation_id,detail)
            VALUES ($1,$2,$3,$4,$5,$6)")
            .bind(&project.id).bind(seq).bind(id.to_string()).bind(entry["session"].as_str())
            .bind(entry["operation_id"].as_str()).bind(detail).execute(&mut *tx).await?;
        // Inverted index by the identities actually returned. Never index
        // the search text or requested ID as if it were a hit.
        let mut refs = Vec::new();
        for key in ["receipts", "claims", "revisions"] {
            if let Some(ids) = entry["result"][key].as_array() {
                refs.extend(ids.iter().map(|v| {
                    (
                        key,
                        v.as_str()
                            .map(str::to_owned)
                            .unwrap_or_else(|| v.to_string()),
                    )
                }));
            }
        }
        for chunk in refs.chunks(200) {
            let values = (0..chunk.len())
                .map(|i| format!("($1,$2,${},${})", 3 + 2 * i, 4 + 2 * i))
                .collect::<Vec<_>>()
                .join(",");
            let insert = format!(
                "INSERT INTO simplex_activity_ref(project_id,seq,kind,value) VALUES {values}"
            );
            let mut q = query(&insert).bind(&project.id).bind(seq);
            for (kind, value) in chunk {
                q = q.bind(*kind).bind(value);
            }
            q.execute(&mut *tx).await?;
        }
        tx.commit().await?;
        Ok(())
    }

    pub async fn state_use(
        &mut self,
        project: &Project,
        from: Uuid,
        to: Option<Uuid>,
        mut detail: Value,
    ) -> Result<Value> {
        let mut tx = self.db.begin_with(self.begin_statement(true)).await?;
        let seq = advance(&mut tx, &project.id).await?;
        let origin = from.to_string();
        let target = to.map(|id| id.to_string());
        ensure!(
            target.as_ref() != Some(&origin),
            "the two attempts must be distinct"
        );
        for id in std::iter::once(&origin).chain(target.as_ref()) {
            let record: String = query_scalar(
                "SELECT detail FROM simplex_activity WHERE project_id=$1 AND attempt=$2",
            )
            .bind(&project.id)
            .bind(id)
            .fetch_optional(&mut *tx)
            .await?
            .context("unknown attempt in this project")?;
            let entry: Value = serde_json::from_str(&record)?;
            if id == &origin {
                ensure!(
                    entry["status"] == "ok",
                    "expected a successful source attempt"
                );
                for (name, key) in [("receipt", "receipts"), ("claim", "claims")] {
                    if !detail[name].is_null() {
                        ensure!(
                            entry["result"][key]
                                .as_array()
                                .is_some_and(|ids| ids.contains(&detail[name])),
                            "identity absent from source result"
                        );
                    }
                }
            }
        }
        detail["from"] = json!(from);
        detail["to"] = json!(to);
        detail["actor"] = json!(self.actor);
        detail["seq"] = json!(seq);
        query(
            "INSERT INTO simplex_activity_statement (project_id,seq,origin,target,detail)
               VALUES ($1,$2,$3,$4,$5)",
        )
        .bind(&project.id)
        .bind(seq)
        .bind(origin)
        .bind(target)
        .bind(detail.to_string())
        .execute(&mut *tx)
        .await?;
        tx.commit().await?;
        Ok(detail)
    }

    /// Retain the high-water mark. A page from before a clear must never
    /// silently become a page in another sequence.
    pub async fn clear_activity(&mut self, project: &Project, through: i64) -> Result<u64> {
        let mut tx = self.db.begin_with(self.begin_statement(true)).await?;
        let n=query("UPDATE simplex_activity_head SET cleared_through=last_seq WHERE project_id=$1 AND last_seq=$2")
            .bind(&project.id).bind(through).execute(&mut *tx).await?;
        ensure!(
            n.rows_affected() == 1,
            "activity changed or missing: inspect the latest sequence before clearing"
        );
        let n = query("DELETE FROM simplex_activity WHERE project_id=$1")
            .bind(&project.id)
            .execute(&mut *tx)
            .await?;
        tx.commit().await?;
        Ok(n.rows_affected())
    }

    pub async fn activity(
        &mut self,
        project: &Project,
        filter: Filter<'_>,
        after: i64,
        through: Option<i64>,
        limit: i64,
    ) -> Result<Value> {
        let mode = if self.postgres_endpoint.is_some() {
            "BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY"
        } else {
            "BEGIN"
        };
        let mut tx = self.db.begin_with(mode).await?;
        let head =
            query("SELECT last_seq,cleared_through FROM simplex_activity_head WHERE project_id=$1")
                .bind(&project.id)
                .fetch_optional(&mut *tx)
                .await
                .context(UNAVAILABLE)?;
        let (last, cleared) = if let Some(r) = head {
            (
                r.try_get::<i64, _>("last_seq")?,
                r.try_get::<i64, _>("cleared_through")?,
            )
        } else {
            (0, 0)
        };
        let end = through.unwrap_or(last);
        // A first page starts at zero and discloses any cleared prefix. A
        // continuation must still have its range, even at the exact clear end.
        ensure!(
            (cleared..=last).contains(&end)
                && (after == 0 || (cleared..=end).contains(&after))
                && (1..=500).contains(&limit),
            "invalid or cleared activity range"
        );
        let mut sql = String::from(
            "SELECT seq,detail FROM simplex_activity WHERE project_id=$1 AND seq>$2 AND seq<=$3",
        );
        let mut args = Vec::new();
        let selection = match filter {
            Filter::All => Value::Null,
            Filter::Attempt(id) => {
                sql.push_str(" AND attempt=$5");
                args.push(id.to_string());
                json!({"attempt":id})
            }
            Filter::Session(s) => {
                sql.push_str(" AND session_label=$5");
                args.push(s.to_owned());
                json!({"session":s})
            }
            Filter::Operation(s) => {
                sql.push_str(" AND operation_id=$5");
                args.push(s.to_owned());
                json!({"operation_id":s})
            }
            Filter::Reference(kind, value) => {
                sql.push_str(" AND seq IN (SELECT seq FROM simplex_activity_ref WHERE project_id=$1 AND kind=$5 AND value=$6)");
                let selected = json!({(kind):value});
                args.extend([kind.to_owned(), value]);
                selected
            }
        };
        sql.push_str(" ORDER BY seq LIMIT $4");
        let mut q = query(&sql)
            .bind(&project.id)
            .bind(after)
            .bind(end)
            .bind(limit + 1);
        for arg in args {
            q = q.bind(arg);
        }
        let rows = q.fetch_all(&mut *tx).await?;
        let mut attempts = Vec::new();
        let mut positions = HashMap::new();
        let mut ids = Vec::new();
        for row in rows.iter().take(limit as usize) {
            let mut entry: Value = serde_json::from_str(row.try_get("detail")?)?;
            let id = entry["id"]
                .as_str()
                .context("missing activity ID")?
                .to_owned();
            positions.insert(id.clone(), attempts.len());
            ids.push(id);
            entry["seq"] = json!(row.try_get::<i64, _>("seq")?);
            entry["statements"] = json!([]);
            attempts.push(entry);
        }
        if !ids.is_empty() {
            let slots = (3..ids.len() + 3)
                .map(|n| format!("${n}"))
                .collect::<Vec<_>>()
                .join(",");
            let statement = format!(
                "SELECT detail FROM simplex_activity_statement WHERE project_id=$1 AND seq<=$2
                AND (origin IN ({slots}) OR target IN ({slots})) ORDER BY seq"
            );
            let mut q = query(&statement).bind(&project.id).bind(end);
            for id in ids {
                q = q.bind(id);
            }
            for row in q.fetch_all(&mut *tx).await? {
                let detail: Value = serde_json::from_str(row.try_get("detail")?)?;
                for key in ["from", "to"] {
                    if let Some(i) = detail[key].as_str().and_then(|id| positions.get(id)) {
                        attempts[*i]["statements"]
                            .as_array_mut()
                            .context("invalid statement list")?
                            .push(detail.clone());
                    }
                }
            }
        }
        tx.commit().await?;
        let next =
            (rows.len() > limit as usize).then(|| attempts[limit as usize - 1]["seq"].clone());
        Ok(
            json!({"project":project.id,"after":after,"through":end,"cleared_through":cleared,
            "attempts":attempts,"next_after":next,"filter":selection,"limit":limit,
            "scope":"Recorded attempts in this project, in capture order. Missing, interrupted, disabled or failed capture can leave gaps. Shared references are leads. Output and timing alone cannot establish receipt, attention or reliance."}),
        )
    }
}
