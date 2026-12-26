//! Explain why a reviewed record surfaced at a source, at the page's cutoff.
use super::{ContextPage, ContextRead, Query};
use crate::store::{navigation::Route, review::Reading};
use anyhow::{Context, Result, bail};
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet, HashMap};

#[derive(Serialize)]
pub struct ExplainedContext<'a> {
    #[serde(flatten)]
    page: &'a ContextPage,
    explanation: Explanation<'a>,
}

#[derive(Serialize)]
struct Explanation<'a> {
    routes: Vec<Lookup<'a>>,
    tracked_inputs: BTreeMap<&'a str, Tracked<'a>>,
    records: BTreeMap<&'a str, &'a Reading>,
    links: Vec<Route<'a>>,
    neighbors: BTreeSet<&'a str>,
    scope: &'static str,
}

#[derive(Serialize)]
struct Tracked<'a> {
    withdrawn: bool,
    selected_at: &'a BTreeMap<String, i64>,
}

#[derive(Serialize)]
#[serde(untagged)]
enum Lookup<'a> {
    Source {
        source: &'a str,
        evidence_ids: &'a [String],
    },
    Receipt {
        receipt: &'a str,
        input_ids: BTreeSet<&'a str>,
        #[serde(flatten)]
        suggestion: Option<Suggested<'a>>,
    },
}

#[derive(Serialize)]
struct Suggested<'a> {
    via: &'a str,
    via_input_ids: BTreeSet<&'a str>,
    source: Option<&'a str>,
    evidence_ids: BTreeSet<&'a str>,
}

impl ContextRead {
    pub fn explain_source(&self) -> Result<ExplainedContext<'_>> {
        let page = &self.page;
        let Query::Source(source) = &page.selector else {
            bail!("explanation requires a source");
        };
        let notes: HashMap<_, _> = page
            .notes
            .iter()
            .map(|n| (n.arrival.receipt.as_str(), &n.arrival.finding))
            .collect();

        // A withdrawn suggestion stops the path to the original. A
        // withdrawn report can still put a claim in question. Include
        // those claims through their selections, never as live hits.
        let claims = &self.account.claims;
        let mut tracked_inputs = BTreeMap::new();
        let mut roots: BTreeSet<_> = page.reviewed_ids.iter().map(String::as_str).collect();
        let mut track = |receipt: &str, withdrawn| {
            if let Some((id, selected_at)) = self
                .selections
                .get_key_value(receipt)
                .filter(|(_, s)| !s.is_empty())
            {
                roots.extend(selected_at.keys().map(String::as_str));
                tracked_inputs.insert(
                    id.as_str(),
                    Tracked {
                        withdrawn,
                        selected_at,
                    },
                );
            }
        };
        for hit in page.matches.iter().chain(&page.withdrawn_matches) {
            if let Some(via) = &hit.via {
                track(&via.receipt, via.withdrawn);
                if via.withdrawn {
                    continue;
                }
            }
            track(&hit.receipt, hit.withdrawn);
        }
        let current = |receipt: &str| {
            self.selections[receipt]
                .iter()
                .filter(|(id, rev)| claims[*id].last_reviewed == **rev)
                .map(|(id, _)| id.as_str())
                .collect()
        };
        let mut sources = HashMap::<&str, BTreeSet<&str>>::new();
        for (id, record) in claims {
            for evidence in &record.change.evidence {
                sources.entry(&evidence.source).or_default().insert(id);
            }
        }
        let mut routes = vec![Lookup::Source {
            source,
            evidence_ids: &page.reviewed_ids,
        }];
        for hit in &page.matches {
            let input_ids = current(&hit.receipt);
            let suggestion = if let Some(via) = &hit.via {
                let original = notes
                    .get(hit.receipt.as_str())
                    .context("missing context finding")?;
                let source = original.source.as_deref();
                let evidence_ids = source
                    .and_then(|s| sources.get(s))
                    .cloned()
                    .unwrap_or_default();
                let via_input_ids = current(&via.receipt);
                roots.extend(&evidence_ids);
                Some(Suggested {
                    via: &via.receipt,
                    via_input_ids,
                    source,
                    evidence_ids,
                })
            } else {
                None
            };
            routes.push(Lookup::Receipt {
                receipt: &hit.receipt,
                input_ids,
                suggestion,
            });
        }

        // Freeze the starting set. A neighbor never starts another hop.
        let mut links = Vec::new();
        let mut neighbors = BTreeSet::new();
        for (id, record) in claims {
            for link in &record.change.claim.links {
                let from = id.as_str();
                let to = link.target.as_str();
                if !roots.contains(from) && !roots.contains(to) {
                    continue;
                }
                let target = claims.get(to).context("missing link target at this pin")?;
                links.push(Route::new(from, link, target));
                neighbors.extend([from, to].into_iter().filter(|id| !roots.contains(id)));
            }
        }
        let records = roots
            .union(&neighbors)
            .map(|&id| (id, &claims[id]))
            .collect();
        Ok(ExplainedContext {
            page,
            explanation: Explanation {
                routes,
                tracked_inputs,
                records,
                links,
                neighbors,
                scope: "Exact source, one live suggestion and one adjacent claim link in either direction. Check tracked_inputs for earlier selections and withdrawn reports on this page. No inferred aliases. Check next_after and withdrawn_matches.",
            },
        })
    }
}
