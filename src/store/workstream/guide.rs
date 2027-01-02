//! Point to other views without changing the selector's matches, loading
//! related streams or attempting a read on the caller's behalf.
use super::{Event, Query};
use serde::Serialize;

#[derive(Serialize, Default)]
pub(super) struct Guide {
    reads: Vec<Read>,
}

#[derive(Serialize)]
struct Read {
    action: &'static str,
    #[serde(skip_serializing_if = "Option::is_none")]
    event: Option<Event>,
    args: Vec<String>,
    why: &'static str,
}

impl Guide {
    pub(super) fn for_work(selector: &Query, pin: &str, receipt: Option<&str>) -> Self {
        // An exact match may identify an older plan. Use the supplied
        // selector even on a hit. Keep a source starting with '-' as data.
        let arg = match selector {
            Query::Event(n) => format!("--event={n}"),
            Query::Source(s) => format!("--source={s}"),
            Query::Receipt(id) => format!("--receipt={id}"),
        };
        let mut guide = Self::default();
        guide.reads.push(Read {
            action: "impact",
            event: None,
            args: vec!["impact".into(), "--checks".into(), arg, "--at".into(), pin.into()],
            why: "Look for other checks reached through evidence or suggestions. Even a matching stream can concern a different proposal.",
        });
        match selector {
            Query::Receipt(id) => guide.uses(&id.to_string(), pin),
            Query::Event(_) => {
                if let Some(id) = receipt {
                    guide.uses(id, pin)
                }
            }
            _ => (),
        }
        guide
    }

    pub(super) fn uses(&mut self, id: &str, pin: &str) {
        self.explain(format!("--receipt={id}"), pin, None);
    }

    pub(super) fn connected(&mut self, event: Event, id: &str, pin: &str) {
        self.explain(format!("--receipt={id}"), pin, Some(event));
    }

    pub(super) fn source(&mut self, source: &str, pin: &str) {
        self.explain(format!("--source={source}"), pin, None);
    }

    fn explain(&mut self, selector: String, pin: &str, event: Option<Event>) {
        self.reads.push(Read {
            action: "explain",
            event,
            args: vec!["context".into(), selector, "--explain".into(), "--at".into(), pin.into()],
            why: "Check the original and each proposed use. If someone objected, what did the reply target? Include withdrawals and finish all pages.",
        });
    }

    pub(super) fn proposal(&mut self, event: Event, pin: &str) {
        self.reads.push(Read {
            action: "workstream",
            event: Some(event),
            args: vec!["workstream".into(), "--event".into(), event.to_string(), "--at".into(), pin.into()],
            why: "Check this proposal's reports, adoption and objections. A check name can recur. Inspect the link's own thread separately.",
        });
    }
}
