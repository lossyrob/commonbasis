use anyhow::{Context, Result, bail, ensure};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use sqlx::{AnyConnection, Connection, Row, any::AnyRow, query, query_scalar};
use uuid::Uuid;

pub const SCHEMA: i64 = 1;
const INTAKE: &str = include_str!("../migrations/001-intake.sql");

#[derive(Serialize)]
pub struct Project {
    pub id: String,
    pub name: String,
    pub last_event: i64,
}

#[derive(Serialize, Deserialize, PartialEq)]
#[serde(rename_all = "snake_case")]
pub enum Relation {
    Challenges(Uuid),
    Corroborates(Uuid),
    Corrects(Uuid),
}

#[derive(Serialize, Deserialize, PartialEq)]
pub struct Finding {
    pub note: String,
    pub source: Option<String>,
    pub source_revision: Option<String>,
    pub relation: Option<Relation>,
}

#[derive(Serialize)]
pub struct Receipt {
    pub project: String,
    pub receipt: String,
    pub event: i64,
    pub actor: String,
    pub request: String,
    pub run: String,
    pub client_build: String,
    pub received_at: String,
    pub state: &'static str,
    pub finding: Finding,
}

impl Receipt {
    fn read(row: AnyRow) -> Result<Self> {
        Ok(Self {
            project: row.try_get("project_id")?,
            receipt: row.try_get("id")?,
            event: row.try_get("event")?,
            actor: row.try_get("actor")?,
            request: row.try_get("request_id")?,
            run: row.try_get("run_id")?,
            client_build: row.try_get("client_build")?,
            received_at: row.try_get("received_at")?,
            state: "pending",
            finding: serde_json::from_str(row.try_get("finding")?)?,
        })
    }
}

pub struct Store {
    db: AnyConnection,
    actor: String,
    postgres: bool,
}

impl Store {
    pub async fn open(url: &str, initialize: bool) -> Result<Self> {
        sqlx::any::install_default_drivers();
        let mut db = AnyConnection::connect(url)
            .await
            .context("cannot connect to the selected store")?;
        let postgres = db.backend_name() == "PostgreSQL";
        let actor = if postgres {
            query_scalar("SELECT CAST(session_user AS TEXT)")
                .fetch_one(&mut db)
                .await?
        } else {
            whoami::fallible::username().context("cannot identify the local user")?
        };
        let mut store = Self {
            db,
            actor,
            postgres,
        };
        store.check_schema(initialize).await?;
        Ok(store)
    }

    fn begin_statement(&self, write: bool) -> &'static str {
        // After a lock wait, the next query must see the previous writer's commit.
        match (self.postgres, write) {
            (true, _) => "BEGIN ISOLATION LEVEL READ COMMITTED",
            (false, true) => "BEGIN IMMEDIATE",
            (false, false) => "BEGIN",
        }
    }

    async fn check_schema(&mut self, initialize: bool) -> Result<()> {
        let checksum = format!("{:x}", Sha256::digest(INTAKE.replace("\r\n", "\n")));
        let mut tx = self.db.begin_with(self.begin_statement(initialize)).await?;
        if self.postgres && initialize {
            query("SELECT pg_advisory_xact_lock(hashtext('simplex_schema'))")
                .execute(&mut *tx)
                .await?;
        }
        let exists = if self.postgres {
            "SELECT count(*) FROM information_schema.tables
             WHERE table_schema = current_schema() AND table_name = 'simplex_schema'"
        } else {
            "SELECT count(*) FROM sqlite_master WHERE type = 'table' AND name = 'simplex_schema'"
        };
        if query_scalar::<_, i64>(exists).fetch_one(&mut *tx).await? == 0 {
            ensure!(
                initialize,
                "store not initialized; ask the maintainer to initialize it"
            );
            sqlx::raw_sql(INTAKE).execute(&mut *tx).await?;
            query("INSERT INTO simplex_schema (version, checksum) VALUES ($1, $2)")
                .bind(SCHEMA)
                .bind(&checksum)
                .execute(&mut *tx)
                .await?;
        }
        let rows = query("SELECT version, checksum FROM simplex_schema")
            .fetch_all(&mut *tx)
            .await?;
        ensure!(
            rows.len() == 1,
            "expected a single schema version; contact the maintainer"
        );
        let version: i64 = rows[0].try_get("version")?;
        ensure!(
            version == SCHEMA,
            "incompatible store schema; this client requires version {SCHEMA}; found {version}; contact the maintainer"
        );
        ensure!(
            rows[0].try_get::<String, _>("checksum")? == checksum,
            "store migration checksum mismatch"
        );
        tx.commit().await?;
        Ok(())
    }

    pub async fn create(&mut self, name: &str) -> Result<Project> {
        ensure!(
            !name.trim().is_empty() && name.trim() == name && Uuid::parse_str(name).is_err(),
            "choose a nonempty project name, not a UUID or a name with surrounding whitespace"
        );
        let id = Uuid::new_v4().to_string();
        let result = query(
            "INSERT INTO simplex_project (id, name) VALUES ($1, $2)
             ON CONFLICT (name) DO NOTHING",
        )
        .bind(&id)
        .bind(name)
        .execute(&mut self.db)
        .await?;
        ensure!(
            result.rows_affected() == 1,
            "project already exists: {name}"
        );
        Ok(Project {
            id,
            name: name.to_owned(),
            last_event: 0,
        })
    }

    pub async fn project(&mut self, selector: &str) -> Result<Project> {
        let selector = Uuid::parse_str(selector)
            .map(|id| id.to_string())
            .unwrap_or_else(|_| selector.to_owned());
        let row =
            query("SELECT id, name, last_event FROM simplex_project WHERE name = $1 OR id = $1")
                .bind(&selector)
                .fetch_optional(&mut self.db)
                .await?
                .with_context(|| format!("unknown project: {selector}"))?;
        Ok(Project {
            id: row.try_get("id")?,
            name: row.try_get("name")?,
            last_event: row.try_get("last_event")?,
        })
    }

    pub async fn submit(
        &mut self,
        project: &Project,
        finding: Finding,
        request: Uuid,
        run: &str,
        build: &str,
    ) -> Result<Receipt> {
        ensure!(
            !finding.note.trim().is_empty(),
            "a finding needs a nonempty sentence"
        );
        let mut tx = self.db.begin_with(self.begin_statement(true)).await?;
        // Rolling back a retry also returns the unused event number.
        let event: i64 = query_scalar(
            "UPDATE simplex_project SET last_event = last_event + 1
             WHERE id = $1 RETURNING last_event",
        )
        .bind(&project.id)
        .fetch_one(&mut *tx)
        .await?;
        if let Some(previous) = by_request(&mut tx, &project.id, &self.actor, request).await? {
            tx.rollback().await?;
            ensure!(
                previous.finding == finding,
                "request_conflict: same key, different finding"
            );
            return Ok(previous);
        }
        let related = finding.relation.as_ref().map(|relation| match relation {
            Relation::Challenges(id) | Relation::Corroborates(id) | Relation::Corrects(id) => {
                id.to_string()
            }
        });
        if let Some(id) = &related {
            let found = query("SELECT id FROM simplex_receipt WHERE project_id = $1 AND id = $2")
                .bind(&project.id)
                .bind(id)
                .fetch_optional(&mut *tx)
                .await?;
            if found.is_none() {
                bail!("related receipt not found in this project: {id}");
            }
        }
        // Override the v1 default without changing the migration checksum.
        // PostgreSQL's CURRENT_TIMESTAMP is fixed before waiting for the lock.
        let received_at = if self.postgres {
            r#"to_char(clock_timestamp() AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"')"#
        } else {
            "strftime('%Y-%m-%dT%H:%M:%fZ', 'now')"
        };
        let insert = format!(
            "INSERT INTO simplex_receipt
             (project_id, id, event, actor, request_id, run_id, client_build, finding, related_id, received_at)
             VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,{received_at}) RETURNING *"
        );
        let row = query(&insert)
            .bind(&project.id)
            .bind(Uuid::new_v4().to_string())
            .bind(event)
            .bind(&self.actor)
            .bind(request.to_string())
            .bind(run)
            .bind(build)
            .bind(serde_json::to_string(&finding)?)
            .bind(related)
            .fetch_one(&mut *tx)
            .await?;
        let receipt = Receipt::read(row)?;
        tx.commit().await?;
        Ok(receipt)
    }

    pub async fn receipt(&mut self, project: &Project, id: Uuid) -> Result<Receipt> {
        let row = query("SELECT * FROM simplex_receipt WHERE project_id = $1 AND id = $2")
            .bind(&project.id)
            .bind(id.to_string())
            .fetch_optional(&mut self.db)
            .await?
            .context("receipt not found in this project")?;
        Receipt::read(row)
    }

    pub async fn request(&mut self, project: &Project, request: Uuid) -> Result<Receipt> {
        by_request(&mut self.db, &project.id, &self.actor, request)
            .await?
            .context("request not found for this actor and project")
    }

    pub async fn inbox(
        &mut self,
        project: &Project,
        after: i64,
        through: i64,
        limit: i64,
    ) -> Result<Vec<Receipt>> {
        ensure!(
            0 <= after && after <= through && through <= project.last_event,
            "expected 0 <= after <= through <= {}",
            project.last_event
        );
        ensure!(
            (1..=500).contains(&limit),
            "expected a page size from 1 to 500"
        );
        let rows = query(
            "SELECT * FROM simplex_receipt WHERE project_id = $1
             AND event > $2 AND event <= $3 ORDER BY event LIMIT $4",
        )
        .bind(&project.id)
        .bind(after)
        .bind(through)
        .bind(limit)
        .fetch_all(&mut self.db)
        .await?;
        rows.into_iter().map(Receipt::read).collect()
    }
}

async fn by_request(
    db: &mut AnyConnection,
    project: &str,
    actor: &str,
    request: Uuid,
) -> Result<Option<Receipt>> {
    query("SELECT * FROM simplex_receipt WHERE project_id = $1 AND actor = $2 AND request_id = $3")
        .bind(project)
        .bind(actor)
        .bind(request.to_string())
        .fetch_optional(db)
        .await?
        .map(Receipt::read)
        .transpose()
}
