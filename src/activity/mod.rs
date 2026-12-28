//! Observe the existing CLI response, without re-running the lookup. The
//! project operation and the optional record of its use have separate fates.
mod request;
mod result;

use crate::Command;
use anyhow::{Context, Result, ensure};
use clap::{Args, Subcommand, ValueEnum};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use simplex::store::{Project, Store, activity::Filter};
use std::{
    env,
    fs::File,
    io::Write,
    path::PathBuf,
    time::{SystemTime, UNIX_EPOCH},
};
use uuid::Uuid;

#[derive(Args)]
#[command(args_conflicts_with_subcommands = true)]
pub(crate) struct Options {
    #[command(subcommand)]
    action: Option<Action>,
    /// Select one recorded attempt by its UUID.
    #[arg(long, group = "filter")]
    attempt: Option<Uuid>,
    /// Include results that refer to this receipt.
    #[arg(long, group = "filter")]
    receipt: Option<Uuid>,
    /// Include results that refer to this claim.
    #[arg(long, group = "filter")]
    claim: Option<String>,
    /// Include reviewed and cited versions at this revision.
    #[arg(long, group="filter",value_parser=clap::value_parser!(i64).range(1..))]
    revision: Option<i64>,
    #[arg(long, group = "filter")]
    session_filter: Option<String>,
    #[arg(long, group = "filter")]
    operation_filter: Option<String>,
    /// Resume with the same filter, after next_after at the original through.
    #[arg(long,requires="through",value_parser=clap::value_parser!(i64).range(0..))]
    after: Option<i64>,
    /// Inclusive activity sequence, separate from project events.
    #[arg(long,value_parser=clap::value_parser!(i64).range(0..))]
    through: Option<i64>,
    #[arg(long,default_value_t=100,value_parser=clap::value_parser!(i64).range(1..=500))]
    limit: i64,
    /// Write just this page to a NEW offline HTML file. Contains search terms.
    #[arg(long)]
    html: Option<PathBuf>,
}

#[derive(Subcommand)]
enum Action {
    /// Inspect this store's capture scope without recording a lookup.
    Status,
    /// Attribute a statement about an attempt. Requires --expect-destination.
    Record {
        from: Uuid,
        /// A related attempt, such as submitting a correction.
        #[arg(long)]
        to: Option<Uuid>,
        #[arg(long, value_enum)]
        kind: Kind,
        /// Source for this account, e.g. an owner reply or a review URL.
        #[arg(long)]
        source: String,
        #[arg(long, conflicts_with = "claim")]
        receipt: Option<Uuid>,
        #[arg(long)]
        claim: Option<String>,
    },
    /// Delete this project's shared participation history only, if unchanged.
    Clear {
        /// Confirm the latest activity sequence and supply --expect-destination.
        #[arg(long,value_parser=clap::value_parser!(i64).range(1..))]
        through: i64,
    },
}

#[derive(Clone, ValueEnum, serde::Serialize)]
#[serde(rename_all = "snake_case")]
enum Kind {
    Received,
    Clipped,
    Consulted,
    Relied,
    Rejected,
    Independent,
}

pub(crate) fn now() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap_or_default()
        .as_millis() as u64
}

pub(crate) fn session(label: Option<String>, project: &str) -> Option<String> {
    label
        .or_else(|| env::var("SIMPLEX_RUN").ok())
        .filter(|s| !s.trim().is_empty())
        .or_else(|| {
            let thread = env::var("CODEX_THREAD_ID").ok()?.parse::<Uuid>().ok()?;
            let digest = Sha256::digest(format!("{project}:{thread}"));
            Some(format!("codex-{:x}", digest))
        })
}

impl Options {
    pub(crate) async fn execute(
        self,
        store: &mut Store,
        project: &Project,
        destination: String,
        guarded: bool,
        session: Option<String>,
    ) -> Result<Value> {
        let installed = store.activity_installed().await?;
        if let Some(Action::Status) = &self.action {
            return Ok(
                json!({"project":project.id,"destination":destination,"tables_visible":installed,
                "client_capture":!paused(),"scope":concat!(
                    "client_capture means this client will attempt capture. Neither flag confirms a write. ",
                    "Automatic for all projects in a provisioned store, including exact queries and misses. ",
                    "Activity is shared with the database audience. Clearing a project affects all clients ",
                    "and leaves backups and offline copies intact.")}),
            );
        }
        ensure!(
            installed,
            "activity unavailable: ask the maintainer to check provisioning and access"
        );
        if let Some(action) = self.action {
            ensure!(guarded, "activity changes require --expect-destination");
            return match action {
                Action::Status => unreachable!(),
                Action::Record {
                    from,
                    to,
                    kind,
                    source,
                    receipt,
                    claim,
                } => {
                    ensure!(
                        !source.trim().is_empty(),
                        "supply a source for the statement"
                    );
                    store
                        .state_use(
                            project,
                            from,
                            to,
                            json!({"kind":kind,"source":source,"receipt":receipt,
                        "claim":claim,"session":session,"recorded_ms":now()}),
                        )
                        .await
                }
                Action::Clear { through } => {
                    let cleared = store.clear_activity(project, through).await?;
                    Ok(json!({"project":project.id,"through":through,"attempts_cleared":cleared}))
                }
            };
        }
        let filter = if let Some(id) = self.attempt {
            Filter::Attempt(id)
        } else if let Some(id) = self.receipt {
            Filter::Reference("receipts", id.to_string())
        } else if let Some(id) = self.claim {
            Filter::Reference("claims", id)
        } else if let Some(r) = self.revision {
            Filter::Reference("revisions", r.to_string())
        } else if let Some(s) = &self.session_filter {
            Filter::Session(s)
        } else if let Some(s) = &self.operation_filter {
            Filter::Operation(s)
        } else {
            Filter::All
        };
        let mut page = store
            .activity(
                project,
                filter,
                self.after.unwrap_or(0),
                self.through,
                self.limit,
            )
            .await?;
        page["destination"] = json!(destination);
        page["paused"] = json!(paused());
        if let Some(path) = self.html {
            let mut options = File::options();
            options.create_new(true).write(true);
            #[cfg(unix)]
            {
                use std::os::unix::fs::OpenOptionsExt;
                options.mode(0o600);
            }
            let mut file = options
                .open(path)
                .context("expected a new file for the activity page")?;
            // A selector can contain markup, including a closing script tag.
            let encoded = page.to_string().replace('<', "\\u003c");
            file.write_all(
                include_str!("reader.html")
                    .replace("__ACTIVITY_JSON__", &encoded)
                    .as_bytes(),
            )?;
            file.flush()?;
            return Ok(
                json!({"project":project.id,"through":page["through"],"next_after":page["next_after"],
                "exported":page["attempts"].as_array().map(Vec::len)}),
            );
        }
        Ok(page)
    }
}

pub(crate) struct Capture {
    pub store: Store,
    pub project: Project,
    pub destination: Option<String>,
    pub session: Option<String>,
    pub group: Option<String>,
    pub request: (&'static str, Value),
}

fn paused() -> bool {
    env::var("COMMONBASIS_ACTIVITY").is_ok_and(|value| {
        matches!(
            value.trim().to_ascii_lowercase().as_str(),
            "" | "off" | "false" | "no" | "0"
        )
    })
}

pub(crate) fn request(command: &Command) -> Option<(&'static str, Value)> {
    if paused() {
        return None;
    }
    request::describe(command)
}

fn error_class(error: &anyhow::Error) -> &'static str {
    let message = error.to_string();
    for class in [
        "request_conflict",
        "stale_base",
        "review_changed",
        "invalid view pin",
        "unknown claim",
        "unknown receipt",
        "different project",
        "evidence_mismatch",
        "invalid cursor",
        "timeout",
    ] {
        if message.contains(class) {
            return class;
        }
    }
    "command_failed"
}

impl Capture {
    pub(crate) async fn finish(
        mut self,
        outcome: Result<Value>,
        output: Option<&str>,
        written: bool,
        started_ms: u64,
        elapsed: u64,
    ) -> Result<()> {
        let (op, request) = self.request;
        let id = Uuid::new_v4();
        let success = outcome.is_ok();
        let (mut data, status, error) = match outcome {
            Ok(data) if written => (data, "ok", None),
            Ok(data) => (data, "output_failed", Some("output_failed")),
            Err(e) => (Value::Null, "error", Some(error_class(&e))),
        };
        let mut result = if success {
            result::project(op, &mut data)
        } else {
            Value::Null
        };
        if matches!(op, "note" | "relate" | "publish" | "workstream-record")
            && let Some(event) = data["event"].as_i64()
        {
            result["already_at_observed_head"] = json!(event <= self.project.last_event);
        }
        let mut pin = data
            .get("pin")
            .or_else(|| data.pointer("/account/pin"))
            .cloned();
        let mut through = data["through"].as_i64();
        // Full history, evidence and legacy inbox replies don't echo pins.
        // Don't treat a receipt's arrival event as the snapshot of a read.
        if success && pin.is_none() && matches!(op, "history" | "evidence" | "inbox" | "preview") {
            pin = request.get("at").cloned();
            if pin.is_none() && through.is_none() {
                through = Some(self.project.last_event);
            }
        }
        let mut entry = json!({"id":id, "started_ms":started_ms,"elapsed_ms":elapsed,
            "actor":self.store.actor(),"session":self.session,"operation":op,"operation_id":self.group,
            "destination":self.destination,"observed_head":self.project.last_event,
            "client":{"name":env!("CARGO_BIN_NAME"),"version":env!("CARGO_PKG_VERSION"),
                "commit":env!("SIMPLEX_REVISION"),"tree":env!("SIMPLEX_TREE"),"target":env!("SIMPLEX_TARGET")},
            "request":request,"status":status,"error":error,"pin":pin,"through":through,
            "bytes":output.filter(|_|written).map(|s|s.len()+1),
            "json_sha256":output.map(|s|format!("{:x}",Sha256::digest(s.as_bytes()))),
            "next_after":data["next_after"],"next_cursor":data["next_cursor"]});
        entry["result"] = result;
        self.store.capture(&self.project, id, &entry).await
    }
}
