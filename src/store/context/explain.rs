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
    records: BTreeMap<&'a str, &'a Reading>,
    links: Vec<Route<'a>>,
    neighbors: BTreeSet<&'a str>,
    scope: &'static str,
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

        // A receipt may be selected by several current claims. Its latest
        // evaluation alone cannot tell us which of them still cite it.
        let claims = &self.account.claims;
        let mut inputs = HashMap::<String, BTreeSet<&str>>::new();
        let mut sources = HashMap::<&str, BTreeSet<&str>>::new();
        for (id, record) in claims {
            for input in &record.change.inputs {
                inputs
                    .entry(input.receipt.to_string())
                    .or_default()
                    .insert(id);
            }
            for evidence in &record.change.evidence {
                sources.entry(&evidence.source).or_default().insert(id);
            }
        }
        let mut roots: BTreeSet<_> = page.reviewed_ids.iter().map(String::as_str).collect();
        let mut routes = vec![Lookup::Source {
            source,
            evidence_ids: &page.reviewed_ids,
        }];
        for hit in &page.matches {
            let input_ids = inputs.get(&hit.receipt).cloned().unwrap_or_default();
            roots.extend(&input_ids);
            let suggestion = if let Some(via) = &hit.via {
                let original = notes
                    .get(hit.receipt.as_str())
                    .context("missing context finding")?;
                let source = original.source.as_deref();
                let evidence_ids = source
                    .and_then(|s| sources.get(s))
                    .cloned()
                    .unwrap_or_default();
                let via_input_ids = inputs.get(&via.receipt).cloned().unwrap_or_default();
                roots.extend(&evidence_ids);
                roots.extend(&via_input_ids);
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
                records,
                links,
                neighbors,
                scope: "Exact source and current input selections for live matches on this page. One suggestion and one adjacent claim link in either direction. No inferred aliases. Check next_after and withdrawn_matches.",
            },
        })
    }
}
