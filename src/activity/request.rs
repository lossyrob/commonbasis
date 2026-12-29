//! Construct from parsed project operations. Never log argv, draft contents,
//! note text, connection settings, retained bytes or raw diagnostics.
use crate::{ChangesArgs, Command, HistoryArgs, RevisitArgs};
use serde_json::{Value, json};

pub(super) fn describe(command: &Command) -> Option<(&'static str, Value)> {
    let (op, mut fields) = match command {
        Command::Revisit(RevisitArgs {
            source,
            since,
            at,
            after,
            limit,
        }) => (
            "revisit",
            json!({"selector":{"source":source},"since":since,"at":at,"after":after,"limit":limit}),
        ),
        Command::Impact(crate::ImpactArgs {
            query,
            checks,
            at,
            after,
            limit,
        }) => {
            let mut selector = json!(query);
            compact(&mut selector);
            (
                "impact",
                json!({"selector":selector,"at":at,"after":after,"limit":limit,"checks":checks.then_some(true)}),
            )
        }
        Command::Discover {
            query,
            at,
            after,
            limit,
        } => {
            let mut selector = json!(query);
            compact(&mut selector);
            (
                "discover",
                json!({"selector":selector,"at":at,"after":after,"limit":limit}),
            )
        }
        Command::Context {
            query,
            explain,
            at,
            after,
            limit,
        } => {
            let mut selector = json!({"text":query.text, "source":query.source,
                "topic":query.topic, "receipt":query.receipt});
            compact(&mut selector);
            (
                "context",
                json!({"selector":selector,"explain":explain,"at":at,"after":after,"limit":limit}),
            )
        }
        Command::Find { query, at } => {
            let mut selector = json!({"text":query.text, "source":query.source,
                "receipt":query.receipt, "changed_targets":query.changed_targets.then_some(true)});
            compact(&mut selector);
            ("find", json!({"selector":selector,"at":at}))
        }
        Command::Workstream { query, at, request } => {
            if query.record.is_some() {
                ("workstream-record", json!({"request":request}))
            } else {
                (
                    "workstream",
                    json!({"source":query.source,"event":query.event,"receipt":query.receipt,"at":at}),
                )
            }
        }
        Command::Reconcile {
            receipt,
            at,
            results_through,
            ..
        } => (
            "reconcile",
            json!({"receipt":receipt, "at":at, "results_through":results_through}),
        ),
        Command::Trace {
            id,
            withdrawal,
            plan,
            at,
        } => (
            if *plan {
                "plan"
            } else if withdrawal.is_some() {
                "withdrawal"
            } else {
                "trace"
            },
            json!({"id":id,"withdrawal":withdrawal,"at":at}),
        ),
        Command::Reports {
            id,
            pending,
            at,
            cursor,
            limit,
        } => (
            "reports",
            json!({"id":id,"pending":pending,"at":at,"cursor":cursor,"limit":limit}),
        ),
        Command::View {
            id,
            cursor,
            at,
            reviewed_only,
            limit,
        } => (
            "view",
            json!({"id":id,"cursor":cursor,"at":at,"reviewed_only":reviewed_only,"limit":limit}),
        ),
        Command::Changes(ChangesArgs {
            after,
            at,
            cursor,
            limit,
        }) => (
            "changes",
            json!({"after":after,"at":at,"cursor":cursor,"limit":limit}),
        ),
        Command::History(HistoryArgs {
            after_revision,
            at,
            cursor,
            limit,
        }) => (
            "history",
            json!({"after_revision":after_revision,"at":at,"cursor":cursor,"limit":limit}),
        ),
        Command::Inbox {
            after,
            at,
            cursor,
            limit,
        } => (
            "inbox",
            json!({"after":after,"at":at,"cursor":cursor,"limit":limit}),
        ),
        Command::Evidence { id, at, archive } => (
            "evidence",
            json!({"id":id,"at":at,"archive":archive.is_some()}),
        ),
        Command::Receipt(args) => ("receipt", json!({"id":args.id,"request":args.request})),
        Command::Note(n) => (
            "note",
            json!({"basis":n.basis,"request":n.request,"run":n.run,
            "challenges":n.challenges,"corrects":n.corrects,"withdraws":n.withdraws,
            "corroborates":n.corroborates,"partial":n.part.is_some()}),
        ),
        Command::Relate {
            receipt,
            target,
            basis,
            request,
            run,
            ..
        } => (
            "relate",
            json!({"receipt":receipt,"source":target.source,"topic":target.topic,
                "basis":basis,"request":request,"run":run}),
        ),
        Command::Preview { .. } => ("preview", json!({})),
        Command::Publish { request, .. } => ("publish", json!({"request":request})),
        Command::PreviewSet { .. } => ("preview-set", json!({})),
        Command::PublishSet { .. } => ("publish-set", json!({})),
        _ => return None,
    };
    compact(&mut fields);
    Some((op, fields))
}

fn compact(value: &mut Value) {
    if let Some(fields) = value.as_object_mut() {
        fields.retain(|_, v| !v.is_null());
    }
}
