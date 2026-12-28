//! Navigation is a choice among the records already on the page. Plan reads
//! before clipping the route previews. Never issue the reads on the user's behalf.
use super::{Event, Item};
use serde::Serialize;
use std::collections::BTreeSet;

#[derive(Serialize)]
pub(super) struct Guide {
    reads: Vec<Read>,
    not_on_page: Vec<&'static str>,
    other_reads: usize,
}

#[derive(Serialize)]
struct Read {
    event: Event,
    action: &'static str,
    args: Vec<String>,
    why: &'static str,
    #[serde(skip_serializing_if = "Option::is_none")]
    suggestion: Option<Event>,
}

impl Read {
    fn new(item: &Item, action: &'static str, args: &[&str], why: &'static str) -> Self {
        Self {
            event: item.event,
            action,
            args: args.iter().map(|s| s.to_string()).collect(),
            why,
            suggestion: None,
        }
    }

    fn review(item: &Item, pin: &str) -> Self {
        let id = item.claim.as_deref().unwrap();
        // Some stored IDs cannot fit safely in a process argument. Locate the
        // publication by its numeric revision without repeating a large ID.
        if id.len() > 512 || id.contains('\0') {
            return Self::new(
                item,
                "history",
                &[
                    "history",
                    "--at",
                    pin,
                    "--after-revision",
                    &(item.revision.unwrap() - 1).to_string(),
                    "--limit",
                    "1",
                ],
                "Read this publication by revision. Its ID is unsuitable for a short CLI argument.",
            );
        }
        let why = if item.thread_disputed || item.latest_reply.is_some() {
            "Check the review scope and challenges. Follow latest_reply separately for the input thread."
        } else if item.via.iter().any(|v| v.changed == Some(true)) {
            "Compare the cited revision with the current review before carrying evidence forward."
        } else if item.via.iter().any(|v| v.route == "selected_input") {
            "Inspect the selected input, its disposition and the limits of the review."
        } else {
            "Check the full scope, evidence and qualifications behind this reviewed match."
        };
        Self::new(item, "trace", &["trace", "--at", pin, "--", id], why)
    }

    fn explain(item: &Item, pin: &str) -> Self {
        let why = if item.withdrawn || item.thread_disputed {
            "Inspect the thread, objections and withdrawals before relying on this route."
        } else if item.live_suggestion.is_some() {
            "Follow the suggestion in explanation.routes and check explanation.records even if reviewed_ids is empty."
        } else if item.latest_reply.is_some() {
            "Check the latest reply for a qualification to the original report."
        } else if item.kind == "suggestion" {
            "Verify the suggestion and its original report. A proposed link can remain unreviewed."
        } else {
            "Read the report, replies and indirect reviews in explanation.records."
        };
        let mut read = Self::new(
            item,
            "explain",
            &[
                "context",
                "--receipt",
                item.receipt.as_deref().unwrap(),
                "--explain",
                "--at",
                pin,
            ],
            why,
        );
        read.suggestion = item.live_suggestion;
        read
    }

    fn work(item: &Item, pin: &str) -> Self {
        Self::new(
            item,
            "workstream",
            &[
                "workstream",
                "--event",
                &item.event.to_string(),
                "--at",
                pin,
            ],
            "Check the proposal version, reported adoption and acceptance in delegation, then objections and outstanding checks.",
        )
    }
}

impl Guide {
    pub(super) fn for_page(page: &[Item], pin: &str, not_on_page: Vec<&'static str>) -> Self {
        // One workstream read recovers the other entries in that stream.
        // Use the highest-ranked representative for each.
        let claims: Vec<_> = page.iter().filter(|i| i.claim.is_some()).collect();
        let mut work: Vec<_> = page.iter().filter(|i| i.stream.is_some()).collect();
        let mut reports: Vec<_> = page.iter().filter(|i| i.receipt.is_some()).collect();
        let mut seen = BTreeSet::new();
        work.retain(|i| seen.insert(i.stream));
        let mut reads = Vec::new();
        if let Some(first) = claims.first() {
            reads.push(Read::review(first, pin));
        }
        if let Some(first) = work.first() {
            reads.push(Read::work(first, pin));
        }
        reports.sort_by_key(|i| {
            std::cmp::Reverse((
                !i.exact.is_empty(),
                i.thread_disputed || i.withdrawn,
                i.live_suggestion.is_some(),
                i.latest_reply.is_some(),
            ))
        });
        if let Some(first) = reports.first() {
            reads.push(Read::explain(first, pin));
        }
        // Give each kind room before considering alternatives. On a mixed
        // query the strongest wording may differ from the exact match. On a
        // file return keep a decision reached through an input beside a citation.
        for group in [&claims, &work] {
            let Some((first, rest)) = group.split_first() else {
                continue;
            };
            let choice = rest
                .iter()
                .copied()
                .filter(|i| {
                    !i.withdrawn
                        && (i.matched_terms != first.matched_terms && !i.matched_terms.is_empty()
                            || i.exact != first.exact
                                && (!i.exact.is_empty()
                                    || i.via.iter().any(|r| r.route == "selected_input")))
                })
                .min_by_key(|i| std::cmp::Reverse(i.matched_terms.len()))
                // Two exact hits can represent independent commitments
                // even when their selectors are identical.
                .or_else(|| {
                    rest.iter()
                        .copied()
                        .find(|i| !i.withdrawn && !i.exact.is_empty())
                });
            if let Some(other) = choice {
                reads.push(if other.claim.is_some() {
                    Read::review(other, pin)
                } else {
                    Read::work(other, pin)
                });
            }
        }
        // Preserve both the objection and a separate route to reviewed
        // limits when the page has room. Never displace a review or stream.
        if reads.len() < 5
            && let Some((first, rest)) = reports.split_first()
            && first.live_suggestion.is_none()
            && let Some(connected) = rest
                .iter()
                .find(|i| !i.exact.is_empty() && i.live_suggestion.is_some())
        {
            reads.push(Read::explain(connected, pin));
        }
        // Keep a proposal's own leads together ahead of tangential matches.
        reads.sort_by_key(|read| page.iter().position(|i| i.event == read.event));
        let other_reads = claims.len() + work.len() + reports.len() - reads.len();
        Self {
            reads,
            not_on_page,
            other_reads,
        }
    }
}
