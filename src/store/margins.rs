//! A page-local reading of validated suggestions. Both readers keep their
//! own selection and paging. Never infer a use from a direct report hit.
use super::context::{Target, connection};
use super::{Receipt, Relation};
use anyhow::{Context, Result};
use serde::Serialize;
use std::collections::{BTreeSet, HashMap, HashSet};

#[derive(Default)]
pub(super) struct Index {
    roots: HashMap<i64, i64>,
    changes: HashMap<i64, Changes>,
    direct: HashMap<String, Counts>,
    whole: HashSet<i64>,
    parts: HashSet<i64>,
    pub withdrawn: HashSet<String>,
}

#[derive(Default)]
struct Changes {
    count: usize,
    // Keep each kind visible even after a more recent unrelated reply.
    challenge: Option<i64>,
    correction: Option<i64>,
    withdrawal: Option<i64>,
}

pub(super) struct Link {
    pub original: i64,
    pub suggestion: i64,
    pub matched: bool,
}

#[derive(Serialize)]
pub(super) struct Margins {
    scope: &'static str,
    notes: Vec<Margin>,
    retired: Vec<Retired>,
}

#[derive(Serialize)]
struct Margin {
    observation: Reading,
    uses: Vec<Use>,
}

#[derive(Serialize)]
struct Use {
    target: Target,
    matched: bool,
    proposal: Reading,
}

#[derive(Serialize)]
struct Retired {
    target: Target,
    original: String,
    original_withdrawn: bool,
    suggestion: String,
    suggestion_withdrawn: bool,
}

#[derive(Serialize)]
struct Reading {
    #[serde(flatten)]
    entry: Entry,
    review: &'static str,
    thread_changes: Vec<Change>,
    other_changes: usize,
    #[serde(skip_serializing_if = "Counts::empty")]
    omitted_on_receipt: Counts,
}

// Distinguish a hidden change to the receipt itself from an older reply
// elsewhere in its thread, without expanding the three-entry preview.
#[derive(Clone, Copy, Default, Serialize)]
struct Counts {
    challenges: usize,
    corrections: usize,
    withdrawals: usize,
}

impl Counts {
    fn empty(&self) -> bool {
        self.challenges + self.corrections + self.withdrawals == 0
    }

    fn count(&mut self, change: &Relation) -> &mut usize {
        match change {
            Relation::Challenges(_) => &mut self.challenges,
            Relation::Corrects(_) => &mut self.corrections,
            Relation::Withdraws(_) => &mut self.withdrawals,
            Relation::Corroborates(_) => unreachable!(),
        }
    }
}

#[derive(Serialize)]
struct Change {
    #[serde(flatten)]
    entry: Entry,
    withdrawn: bool,
}

#[derive(Serialize)]
struct Entry {
    event: i64,
    receipt: String,
    actor: String,
    run: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    source: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    source_revision: Option<String>,
    excerpt: String,
    clipped: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    relation: Option<Relation>,
    #[serde(skip_serializing_if = "Option::is_none")]
    part: Option<String>,
}

fn preview(text: &str, clipped: &mut bool) -> String {
    match text.char_indices().nth(180) {
        Some((end, _)) => {
            *clipped = true;
            format!("{}…", &text[..end])
        }
        None => text.to_owned(),
    }
}

pub(super) fn excerpt(text: &str) -> String {
    preview(text, &mut false)
}

impl Entry {
    fn new(row: &Receipt, proposal: bool) -> Self {
        let f = &row.finding;
        let mut clipped = false;
        let mut field = |s: &str| preview(s, &mut clipped);
        Self {
            event: row.event,
            receipt: row.receipt.clone(),
            actor: field(&row.actor),
            run: field(&row.run),
            source: if proposal {
                None
            } else {
                f.source.as_deref().map(&mut field)
            },
            source_revision: f.source_revision.as_deref().map(&mut field),
            excerpt: field(&f.note),
            relation: f.relation.clone(),
            part: f.part.as_deref().map(field),
            clipped,
        }
    }
}

impl Index {
    pub fn reply(&mut self, root: i64, row: &Receipt, relation: &Relation) {
        self.roots.insert(row.event, root);
        if matches!(relation, Relation::Corroborates(_)) {
            return;
        }
        let changes = self.changes.entry(root).or_default();
        *self
            .direct
            .entry(relation.target().to_string())
            .or_default()
            .count(relation) += 1;
        changes.count += 1;
        match relation {
            Relation::Challenges(_) => changes.challenge = Some(row.event),
            Relation::Corrects(_) => changes.correction = Some(row.event),
            Relation::Withdraws(id) => {
                changes.withdrawal = Some(row.event);
                if row.finding.part.is_none() {
                    self.withdrawn.insert(id.to_string());
                }
            }
            Relation::Corroborates(_) => unreachable!(),
        }
    }

    pub fn reviewed(&mut self, event: i64, whole: bool) {
        if whole {
            self.whole.insert(event);
        } else {
            self.parts.insert(event);
        }
    }

    pub fn root(&self, event: i64) -> i64 {
        self.roots.get(&event).copied().unwrap_or(event)
    }

    fn changes(&self, event: i64) -> Option<&Changes> {
        self.changes.get(&self.root(event))
    }

    fn latest(&self, event: i64) -> impl Iterator<Item = i64> {
        self.changes(event).into_iter().flat_map(|c| {
            [c.challenge, c.correction, c.withdrawal]
                .into_iter()
                .flatten()
        })
    }

    // Discovery scans metadata once. Reopen only page endpoints and up to
    // three qualifications per thread, all selected within the original pin.
    pub fn required(&self, links: &[Link]) -> Vec<i64> {
        let mut events = BTreeSet::new();
        for link in links {
            for event in [link.original, link.suggestion] {
                events.insert(event);
                events.extend(self.latest(event));
            }
        }
        events.into_iter().collect()
    }

    pub fn render<'a>(
        &self,
        links: &[Link],
        get: impl Fn(i64) -> Option<&'a Receipt>,
    ) -> Result<Option<Margins>> {
        if links.is_empty() {
            return Ok(None);
        }
        let read = |event| get(event).context("missing margin receipt");
        let reading = |row: &Receipt, proposal| -> Result<Reading> {
            let event = row.event;
            let mut thread_changes = Vec::new();
            let mut omitted_on_receipt = self.direct.get(&row.receipt).copied().unwrap_or_default();
            for id in self.latest(event) {
                let reply = read(id)?;
                if let Some(change) = &reply.finding.relation
                    && change.target().to_string() == row.receipt
                {
                    *omitted_on_receipt.count(change) -= 1;
                }
                thread_changes.push(Change {
                    entry: Entry::new(reply, false),
                    withdrawn: self.withdrawn.contains(&reply.receipt),
                });
            }
            thread_changes.sort_by_key(|r| r.entry.event);
            Ok(Reading {
                entry: Entry::new(row, proposal),
                review: if self.whole.contains(&event) {
                    "whole_selected"
                } else if self.parts.contains(&event) {
                    "parts_only"
                } else {
                    "unreviewed"
                },
                other_changes: self.changes(event).map_or(0, |c| c.count) - thread_changes.len(),
                omitted_on_receipt,
                thread_changes,
            })
        };
        let mut notes = Vec::<Margin>::new();
        let mut retired = Vec::new();
        let mut positions = HashMap::new();
        for link in links {
            let original = read(link.original)?;
            let suggestion = read(link.suggestion)?;
            let (_, target) = connection(&suggestion.finding).context("missing suggestion")?;
            let original_withdrawn = self.withdrawn.contains(&original.receipt);
            let suggestion_withdrawn = self.withdrawn.contains(&suggestion.receipt);
            if original_withdrawn || suggestion_withdrawn {
                retired.push(Retired {
                    target,
                    original: original.receipt.clone(),
                    original_withdrawn,
                    suggestion: suggestion.receipt.clone(),
                    suggestion_withdrawn,
                });
                continue;
            }
            let index = *positions.entry(link.original).or_insert(notes.len());
            if index == notes.len() {
                notes.push(Margin {
                    observation: reading(original, false)?,
                    uses: Vec::new(),
                });
            }
            notes[index].uses.push(Use {
                target,
                matched: link.matched,
                proposal: reading(suggestion, true)?,
            });
        }
        Ok(Some(Margins {
            scope: "Page suggestions only. Matches can be partial. Selection records review, not agreement. Latest challenge, correction and withdrawal per thread only. Check omitted_on_receipt and both originals with context --receipt UUID --explain --at PIN. Check outside review separately.",
            notes,
            retired,
        }))
    }
}
