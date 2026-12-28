//! Reconstruct source routes across a review interval, including routes
//! lost from the latest wording. Do not infer that a reader relied on them.
use super::{Project, ProjectEvent, Publication, Receipt, Store, claim_inputs, position};
use crate::store::Relation;
use crate::store::context::{Target, connection};
use crate::store::navigation::Link;
use anyhow::{Context, Result, ensure};
use serde_json::{Value, json};
use std::cmp::Reverse;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use uuid::Uuid;

fn preview(s: &str) -> String {
    let mut chars = s.chars();
    let mut text: String = chars.by_ref().take(160).collect();
    if chars.next().is_some() {
        text.push('…');
    }
    text
}

struct Report {
    event: i64,
    root: Uuid,
    excerpt: String,
    relation: Option<Relation>,
    partial: bool,
    source_match: bool,
    locator: Option<String>,
    suggested: Option<Uuid>,
    withdrawn: Option<i64>,
    whole: bool,
    last_selection: Option<(usize, usize)>,
    selections: usize,
}

#[derive(Default)]
struct Index {
    reports: HashMap<Uuid, Report>,
    history: Vec<Publication>,
}

impl Index {
    fn receipt(&mut self, row: Receipt, source: &str) -> Result<()> {
        let id = Uuid::parse_str(&row.receipt)?;
        let f = row.finding;
        let mut root = id;
        if let Some(rel) = &f.relation {
            let parent = self
                .reports
                .get_mut(&rel.target())
                .context("missing reply target")?;
            root = parent.root;
            if matches!(rel, Relation::Withdraws(_)) && f.part.is_none() {
                // A repeat cannot move the withdrawal past a saved view.
                parent.withdrawn.get_or_insert(row.event);
            }
        }
        let source_match = f.source.as_deref() == Some(source);
        let suggested = match connection(&f) {
            Some((target, Target::Source(name)))
                if name == source && self.reports.contains_key(&target) =>
            {
                Some(target)
            }
            _ => None,
        };
        self.reports.insert(
            id,
            Report {
                event: row.event,
                root,
                excerpt: preview(&f.note),
                relation: f.relation,
                partial: f.part.is_some(),
                source_match,
                locator: f.source,
                suggested,
                withdrawn: None,
                whole: false,
                last_selection: None,
                selections: 0,
            },
        );
        Ok(())
    }

    fn publication(&mut self, row: Publication) -> Result<()> {
        for (i, input) in row.change.inputs.iter().enumerate() {
            let r = self
                .reports
                .get_mut(&input.receipt)
                .context("missing selected receipt")?;
            r.whole |= input.part.is_none();
            r.last_selection = Some((self.history.len(), i));
            r.selections += 1;
        }
        self.history.push(row);
        Ok(())
    }
}

#[derive(Clone, Copy)]
enum Route {
    Citation,
    Input(Uuid, Uuid),
    SuggestedCitation(Uuid, Uuid),
}

impl Route {
    fn describe(self, idx: &Index, revision: i64, through: i64) -> Value {
        match self {
            Self::Citation => json!({"via": "citation", "revision": revision}),
            Self::Input(receipt, hit) => {
                let matched = &idx.reports[&hit];
                json!({
                    "via": if matched.suggested.is_some() {"suggestion"} else {"source_thread"},
                    "revision": revision, "receipt": receipt, "source_receipt": hit,
                    "source_event": matched.event, "withdrawn": idx.withdrawn(hit, through)
                })
            }
            Self::SuggestedCitation(original, hit) => json!({
                "via": "suggested_citation", "revision": revision, "original_receipt": original,
                "source_receipt": hit, "source_event": idx.reports[&hit].event,
                "withdrawn": idx.withdrawn(hit, through)
            }),
        }
    }
}

struct Claim<'a> {
    before: Option<&'a Publication>,
    current: &'a Publication,
    updates: usize,
    prior: Option<(&'a Publication, Route)>,
    // Most recent matching review, possibly no longer current.
    anchor: Option<(&'a Publication, Route)>,
}

type Claims<'a> = BTreeMap<&'a str, Claim<'a>>;

#[derive(Default)]
struct Routes<'a> {
    roots: HashMap<Uuid, Uuid>,
    citations: HashMap<&'a str, (Uuid, Uuid)>,
}

impl Index {
    fn withdrawn(&self, hit: Uuid, through: i64) -> bool {
        let r = &self.reports[&hit];
        let withdrawn = |r: &Report| r.withdrawn.is_some_and(|e| e <= through);
        withdrawn(r) || r.suggested.is_some_and(|id| withdrawn(&self.reports[&id]))
    }

    fn routes(&self, through: i64) -> Routes<'_> {
        // Preserve historical routes, but prefer an available route, then
        // a direct hit, then the latest event when displaying one example.
        let mut hits: Vec<_> = self
            .reports
            .iter()
            .filter(|(_, r)| r.event <= through && (r.source_match || r.suggested.is_some()))
            .collect();
        hits.sort_unstable_by_key(|&(&id, r)| {
            (!self.withdrawn(id, through), r.source_match, r.event)
        });
        let mut routes = Routes::default();
        for (&id, r) in hits {
            routes.roots.insert(r.root, id);
            if let Some(target) = r.suggested {
                let original = &self.reports[&target];
                routes.roots.insert(original.root, id);
                // context --explain also follows evidence citing the
                // original locator, even without a selected receipt.
                if let Some(source) = original.locator.as_deref() {
                    routes.citations.insert(source, (target, id));
                }
            }
        }
        routes
    }

    fn claims(&self, source: &str, since: i64, routes: &Routes<'_>) -> Claims<'_> {
        let prior = self.routes(since);
        let mut claims = BTreeMap::new();
        for row in &self.history {
            let change = &row.change;
            let entry = claims.entry(change.claim.id.as_str()).or_insert(Claim {
                before: None,
                current: row,
                updates: 0,
                anchor: None,
                prior: None,
            });
            entry.current = row;
            if row.event <= since {
                entry.before = Some(row);
            } else {
                entry.updates += 1;
            }
            // A later receipt can make an earlier selection discoverable.
            // Do not present that route as available at the saved view.
            let route = |routes: &Routes<'_>| {
                if change.evidence.iter().any(|e| e.source == source) {
                    return Some(Route::Citation);
                }
                change
                    .inputs
                    .iter()
                    .find_map(|i| {
                        let r = &self.reports[&i.receipt];
                        routes
                            .roots
                            .get(&r.root)
                            .map(|&hit| Route::Input(i.receipt, hit))
                    })
                    .or_else(|| {
                        change.evidence.iter().find_map(|e| {
                            routes
                                .citations
                                .get(e.source.as_str())
                                .map(|&(original, hit)| Route::SuggestedCitation(original, hit))
                        })
                    })
            };
            if row.event <= since
                && let Some(via) = route(&prior)
            {
                entry.prior = Some((row, via));
            }
            if let Some(via) = route(routes) {
                entry.anchor = Some((row, via));
            }
        }
        claims
    }
}

// Page individual facts. Never copy whole plans or expand a shared
// objection into every consuming plan. A plan read can follow each ID.
enum Item<'a> {
    Claim(&'a Claim<'a>),
    Link(&'a Publication, &'a Link),
    Report(Uuid, &'a Report),
    Objection(&'a str, Uuid, bool, bool),
}

impl Item<'_> {
    fn render(&self, idx: &Index, claims: &Claims<'_>, since: i64) -> Value {
        match self {
            Self::Claim(c) => {
                let p = c.current;
                let anchor = c.anchor.map(|(p, r)| r.describe(idx, p.revision, i64::MAX));
                let prior = c.prior.map(|(p, r)| r.describe(idx, p.revision, since));
                json!({"kind":"claim","claim":p.change.claim.id,"event":p.event,
                    "revision":p.revision, "before":c.before.map(|r|r.revision),
                    "updates":c.updates, "anchor":anchor, "anchor_at_start":prior, "claim_kind":p.change.claim.kind,
                    "excerpt":preview(&p.change.claim.text), "next":preview(&p.change.next)})
            }
            Self::Link(p, link) => {
                let from = &p.change.claim.id;
                let author = &claims[from.as_str()];
                let target = &claims[link.target.as_str()];
                json!({"kind":"link","claim":from,"revision":p.revision,"event":p.event,
                    "at_start":author.before.is_some_and(|r| r.revision==p.revision),
                    "at_end":author.current.revision==p.revision,
                    "relation":link.kind,"target":link.target, "cited":link.revision,
                    "target_before":target.before.map(|r|r.revision),
                    "target_current":target.current.revision,"reason":preview(&link.reason)})
            }
            Self::Report(id, r) => {
                let review = r.last_selection.map(|(n, i)| {
                    let p = &idx.history[n];
                    (p, &p.change.inputs[i])
                });
                json!({"kind":"report","receipt":id,"event":r.event,
                "arrived":r.event>since,"root":r.root,"relation":r.relation,
                "part":r.partial, "source_match":r.source_match,"suggested":r.suggested,
                "withdrawn":r.withdrawn.is_some(), "selections":r.selections,
                "last_selection":review.map(|(p,_)|p.revision),
                "selected_by":review.map(|(p,_)|&p.change.claim.id),
                "disposition":review.map(|(_,i)|&i.disposition),
                "selection_part":review.map(|(_,i)|i.part.is_some()),
                "whole_selected":r.whole,"excerpt":r.excerpt})
            }
            Self::Objection(claim, id, was, open) => {
                let r = &idx.reports[id];
                json!({"kind":"objection","claim":claim,"receipt":id,"event":r.event,
                    "open_at_start":was,"open_at_end":open,"relation":r.relation,
                    "part":r.partial,"excerpt":r.excerpt})
            }
        }
    }
}

impl Store {
    // Use the same excerpt and disposition semantics as trace, including
    // challenges to earlier selections. Keep only affected claim IDs.
    async fn open_at<'a>(
        &mut self,
        project: &Project,
        revision: i64,
        through: i64,
        relevant: &BTreeSet<&'a str>,
    ) -> Result<BTreeSet<(&'a str, Uuid)>> {
        let mut watched = claim_inputs(&mut self.db, &project.id, revision, None).await?;
        watched.retain(|id, _| relevant.contains(id.as_str()));
        let (rows, _) = self.challenges_for(project, through, watched).await?;
        let mut result = BTreeSet::new();
        for (claim, receipts) in rows {
            let &id = relevant
                .get(claim.as_str())
                .context("unexpected challenge owner")?;
            for r in receipts {
                result.insert((id, Uuid::parse_str(&r.receipt)?));
            }
        }
        Ok(result)
    }

    pub async fn revisit(
        &mut self,
        project: &Project,
        source: &str,
        since: &str,
        at: Option<&str>,
        after: Option<usize>,
        limit: u32,
    ) -> Result<Value> {
        ensure!(!source.trim().is_empty(), "blank source");
        ensure!((1..=50).contains(&limit), "expected 1 to 50 results");
        ensure!(
            after.is_none() || at.is_some(),
            "continuation requires the end pin"
        );
        let (before, start) = position(&mut self.db, project, since, false).await?;
        let mut page = self.changes_page(project, None, at, None, 500).await?;
        ensure!(
            start <= page.through && before <= page.revision,
            "inconsistent revisit range"
        );
        let mut idx = Index::default();
        loop {
            for event in page.events {
                match event {
                    ProjectEvent::Receipt(r) => idx.receipt(*r, source)?,
                    ProjectEvent::Publication(p) => idx.publication(*p)?,
                }
            }
            let Some(cursor) = page.next_cursor else {
                break;
            };
            page = self
                .changes_page(project, None, None, Some(&cursor), 500)
                .await?;
        }

        let routes = idx.routes(page.through);
        let claims = idx.claims(source, start, &routes);
        let mut relevant: BTreeSet<_> = claims
            .iter()
            .filter_map(|(&id, c)| c.anchor.map(|_| id))
            .collect();
        let matched = !relevant.is_empty() || !routes.roots.is_empty();
        let mut items = vec![];
        // One hop in either direction, from a source match only. Do not
        // turn this into a transitive closure as the set grows.
        for p in &idx.history {
            let id = p.change.claim.id.as_str();
            let author = &claims[id];
            if p.event <= start && author.before.is_none_or(|r| r.revision != p.revision) {
                continue;
            }
            for link in &p.change.claim.links {
                let target = claims
                    .get(link.target.as_str())
                    .context("missing link target")?;
                if author.anchor.is_none() && target.anchor.is_none() {
                    continue;
                }
                relevant.insert(id);
                relevant.insert(link.target.as_str());
                let priority = if author.current.revision == p.revision
                    && target.current.revision != link.revision
                {
                    2
                } else {
                    4
                };
                items.push((priority, Reverse(p.event), Item::Link(p, link)));
            }
        }
        let mut threads: BTreeSet<_> = routes.roots.keys().copied().collect();
        for p in &idx.history {
            if relevant.contains(p.change.claim.id.as_str()) {
                for i in &p.change.inputs {
                    threads.insert(idx.reports[&i.receipt].root);
                }
            }
        }
        if !relevant.is_empty() {
            let earlier = self.open_at(project, before, start, &relevant).await?;
            let now = self
                .open_at(project, page.revision, page.through, &relevant)
                .await?;
            for pair @ &(claim, receipt) in earlier.union(&now) {
                let r = idx.reports.get(&receipt).context("missing objection")?;
                let open = now.contains(pair);
                items.push((
                    if open { 0 } else { 1 },
                    Reverse(r.event),
                    Item::Objection(claim, receipt, earlier.contains(pair), open),
                ));
            }
        }
        for id in relevant {
            let c = &claims[id];
            items.push((
                if c.updates > 0 { 2 } else { 5 },
                Reverse(c.current.event),
                Item::Claim(c),
            ));
        }
        for (&id, r) in &idx.reports {
            if threads.contains(&r.root)
                && (r.event > start
                    || !r.whole
                    || r.last_selection
                        .is_some_and(|(n, _)| idx.history[n].revision > before))
            {
                items.push((
                    if r.event > start && !r.whole { 1 } else { 3 },
                    Reverse(r.event),
                    Item::Report(id, r),
                ));
            }
        }
        // Stable for links in one publication and claims sharing an objection.
        // Distinct reports always have distinct project events.
        items.sort_by_key(|(rank, event, _)| (*rank, *event));
        let total = items.len();
        let after = after.unwrap_or(0);
        ensure!(after <= total, "invalid revisit offset");
        let rows: Vec<_> = items
            .into_iter()
            .skip(after)
            .take(limit as usize)
            .map(|(_, _, i)| i.render(&idx, &claims, start))
            .collect();
        let next = after + rows.len();
        Ok(
            json!({"source":source,"since":since,"pin":page.pin,"through":page.through,
            "matched":matched,"total":total,"after":after,
            "next_after":(next<total).then_some(next),"items":rows,
            "scope":"Historical citations and matching input threads, including suggestions. One reviewed link either way from the starting view through the end. Check trace --plan, reports and unlinked work. Shared context, silence and a newer review alone cannot establish reliance or clearance."}),
        )
    }
}
