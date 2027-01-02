//! From an exact change to possible consumers. Paths explain relevance, never
//! the truth of a report, the meaning of a diff or a decision to interrupt.
use super::guide::Guide;
use super::{Action, Event, Records, StreamIndex, SummaryIndex};
use crate::store::context::{Target, prior_connection};
use crate::store::navigation::{Kind, LinkKind};
use crate::store::review::{ProjectEvent, Publication};
use crate::store::{Project, Receipt, Relation, Store};
use anyhow::{Context, Result, ensure};
use serde::Serialize;
use serde_json::{Value, json};
use std::cmp::Reverse;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use uuid::Uuid;

#[derive(Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Start {
    Source(String),
    Event(Event),
    Receipt(Uuid),
    Claim(String),
}

fn short(s: &str) -> String {
    let mut chars = s.chars();
    let prefix: String = chars.by_ref().take(160).collect();
    if chars.next().is_some() {
        prefix + "…"
    } else {
        prefix
    }
}

#[derive(Clone, Copy, Eq, Ord, PartialOrd, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
enum Node {
    Report(Event),
    Claim(Event),
    Check(Event, usize),
}

// Keep stale and suggested paths separate from current recorded routes.
// A reference is a useful counterexample but cannot carry impact further.
#[derive(Clone, Copy, Eq, Ord, PartialOrd, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
enum Route {
    Recorded,
    Suggested,
    Historical,
    Reference,
}

struct Edge {
    to: Node,
    route: Route,
    detail: Value,
}

#[derive(Default)]
struct Graph {
    starts: Vec<Edge>,
    out: BTreeMap<Node, Vec<Edge>>,
}

struct Visit<'a> {
    route: Route,
    distance: usize,
    prior: Option<Node>,
    edge: &'a Edge,
}

impl Graph {
    fn add(&mut self, from: Node, to: Node, route: Route, detail: Value) {
        self.out
            .entry(from)
            .or_default()
            .push(Edge { to, route, detail });
    }

    fn start(&mut self, to: Node, route: Route, detail: Value) {
        self.starts.push(Edge { to, route, detail });
    }

    // Settle each vertex once. Prefer stronger evidence before shorter
    // paths. The predecessor chain avoids copying paths through diamonds.
    fn walk(&self) -> BTreeMap<Node, Visit<'_>> {
        let mut seen = BTreeMap::new();
        let mut queue = BTreeSet::new();
        for (i, edge) in self.starts.iter().enumerate() {
            queue.insert((edge.route, 0, edge.to, None, i));
        }
        while let Some((route, distance, node, prior, index)) = queue.pop_first() {
            if seen.contains_key(&node) {
                continue;
            }
            let edge = match prior {
                None => &self.starts[index],
                Some(from) => &self.out[&from][index],
            };
            seen.insert(
                node,
                Visit {
                    route,
                    distance,
                    prior,
                    edge,
                },
            );
            if route != Route::Reference
                && let Some(edges) = self.out.get(&node)
            {
                for (i, e) in edges.iter().enumerate() {
                    queue.insert((route.max(e.route), distance + 1, e.to, Some(node), i));
                }
            }
        }
        seen
    }
}

#[derive(Default)]
struct Scan {
    graph: Graph,
    work: StreamIndex,
    by_id: HashMap<String, Event>,
    reports: BTreeMap<Event, Receipt>,
    withdrawn: BTreeSet<Event>,
    roots: HashMap<Event, Event>,
    suggestions: BTreeMap<Event, Event>,
    uses: Uses,
    objections: BTreeMap<Event, Event>,
    revisions: BTreeMap<Event, i64>,
    latest: BTreeMap<String, Event>,
    history: Vec<Publication>,
}

// Inspect saved uses separately. A reverse graph edge would make an
// objection to one suggestion reach other consumers through the report.
#[derive(Default)]
struct Uses {
    reads: BTreeSet<Event>,
    suggestions: usize,
    retired: usize,
}

impl Scan {
    fn receipt(&mut self, r: Receipt, query: &Start) -> Result<()> {
        let event = r.event;
        let f = &r.finding;
        let node = Node::Report(event);
        let mut seed = match query {
            Start::Receipt(id) => id.to_string() == r.receipt,
            Start::Event(n) => event == *n,
            Start::Source(s) => f.source.as_ref() == Some(s),
            _ => false,
        };
        if let Some(rel) = &f.relation {
            let parent = *self
                .by_id
                .get(&rel.target().to_string())
                .context("missing report target")?;
            if matches!(rel, Relation::Withdraws(_)) && f.part.is_none() {
                self.withdrawn.insert(parent);
            }
            let root = self.roots[&parent];
            self.roots.insert(event, root);
            if !matches!(rel, Relation::Corroborates(_)) {
                self.objections.insert(root, event);
            }
            if self.work.0.entries.contains_key(&root) {
                self.work.0.replies.push((root, r.clone()));
            }
            self.graph.add(
                node,
                Node::Report(parent),
                Route::Recorded,
                json!({"reply":rel,"partial":f.part.is_some()}),
            );
            self.graph.add(
                Node::Report(parent),
                node,
                Route::Recorded,
                json!({"response":event}),
            );
        } else {
            self.roots.insert(event, event);
            self.work.record(&r);
            if let Some((id, target)) = prior_connection(f, &self.by_id) {
                if let (Start::Source(s), Target::Source(name)) = (query, target) {
                    seed |= *s == name;
                }
                let original = self.by_id[&id.to_string()];
                self.suggestions.insert(event, original);
            }
        }
        if seed {
            self.graph.start(
                node,
                Route::Recorded,
                json!({"report":event,"revision":f.source_revision.as_deref().map(short)}),
            );
        }
        self.by_id.insert(r.receipt.clone(), event);
        self.reports.insert(event, r);
        Ok(())
    }

    fn reviews(&mut self, query: &Start, revision: i64) -> Result<Records> {
        // A suggestion can lead to a citation of the original locator
        // even when nobody selected that receipt. Keep one representative
        // per locator, preferring a live suggestion, without joining every
        // report at that locator to every publication.
        let roots: BTreeSet<_> = self
            .graph
            .starts
            .iter()
            .filter_map(|s| match s.to {
                Node::Report(n) => Some(self.roots[&n]),
                _ => None,
            })
            .collect();
        let mut aliases = BTreeMap::new();
        for (&event, &original) in &self.suggestions {
            let tier = if self.withdrawn.contains(&event) || self.withdrawn.contains(&original) {
                Route::Historical
            } else {
                Route::Suggested
            };
            // The actual change may be a nested reply, and the suggestion
            // can name any receipt in that thread, including another reply.
            let read = if roots.contains(&self.roots[&original]) {
                Some(original)
            } else if roots.contains(&event) {
                // For a change confined to the use, open just that use.
                Some(event)
            } else {
                None
            };
            if let Some(receipt) = read {
                self.uses.reads.insert(receipt);
                self.uses.suggestions += 1;
                self.uses.retired += usize::from(tier == Route::Historical);
            }
            self.graph.add(
                Node::Report(event),
                Node::Report(original),
                tier,
                json!({"suggestion":event,"reason":short(&self.reports[&event].finding.note)}),
            );
            if roots.contains(&event)
                && let Some(name) = &self.reports[&original].finding.source
            {
                let candidate = (tier, Reverse(event), original);
                let best = aliases.entry(name).or_insert(candidate);
                *best = (*best).min(candidate);
            }
        }
        let mut records = Records::new();
        for p in self.history.drain(..) {
            let c = &p.change;
            let event = self.latest[&c.claim.id];
            let here = Node::Claim(event);
            let current = event == p.event;
            let route = if current {
                Route::Recorded
            } else {
                Route::Historical
            };
            if matches!(query,Start::Claim(id) if *id==c.claim.id && current)
                || matches!(query, Start::Event(n) if *n==p.event)
            {
                self.graph.start(
                    here,
                    route,
                    json!({"publication":p.event,"revision":p.revision}),
                );
            }
            if let Start::Source(source) = query {
                for evidence in c.evidence.iter().filter(|e| e.source == *source) {
                    self.graph.start(here,route,json!({"citation":p.event,"revision":p.revision,
                        "source_revision":short(&evidence.revision),"passage":short(&evidence.passage)}));
                }
            }
            for i in &c.inputs {
                let n = *self
                    .by_id
                    .get(&i.receipt.to_string())
                    .context("unknown review input")?;
                self.graph.add(
                    Node::Report(n),
                    here,
                    route,
                    json!({"input":n,"revision":p.revision,"disposition":i.disposition,
                        "partial":i.part.is_some(),"reason":short(&i.reason)}),
                );
            }
            for evidence in &c.evidence {
                if let Some(&(tier, _, n)) = aliases.get(&evidence.source) {
                    self.graph.add(Node::Report(n),here,tier.max(route),
                        json!({"suggested_citation":p.event,"revision":p.revision,
                         "locator":short(&evidence.source),"source_revision":short(&evidence.revision)}));
                }
            }
            for link in &c.claim.links {
                let other = Node::Claim(self.latest[&link.target]);
                let (from, to) = match link.kind {
                    LinkKind::Supports | LinkKind::Checks => (here, other),
                    _ => (other, here),
                };
                let tier = if link.kind == LinkKind::Mentions {
                    Route::Reference
                } else {
                    route
                };
                self.graph.add(
                    from,
                    to,
                    tier,
                    json!({"link":link.kind,"revision":p.revision,
                    "cited":link.revision,"target_current":self.revisions[&self.latest[&link.target]],"reason":short(&link.reason)}),
                );
            }
            if current {
                records.insert(c.claim.id.clone(), p.into_reading(revision));
            }
        }
        Ok(records)
    }

    fn connect_checks(&mut self, summary: &SummaryIndex) {
        let work = &self.work.0.entries;
        let mut ids = BTreeMap::new();
        for e in work.values() {
            for (i, c) in e.checks().iter().enumerate() {
                let key = Node::Check(e.event, i);
                ids.insert((e.event, c.id.as_str()), key);
                self.graph.add(
                    Node::Report(e.event),
                    key,
                    Route::Recorded,
                    json!({"proposal":e.event}),
                );
                for claim in &c.claims {
                    self.graph.add(
                        Node::Claim(self.latest[claim]),
                        key,
                        Route::Recorded,
                        json!({"named_by":e.event}),
                    );
                }
                for prior in &c.requires {
                    self.graph.add(
                        ids[&(e.event, prior.as_str())],
                        key,
                        Route::Recorded,
                        json!({"requires":prior}),
                    );
                }
                for u in &c.uses {
                    self.graph.add(
                        ids[&(u.proposal, u.check.as_str())],
                        key,
                        if u.relies {
                            Route::Recorded
                        } else {
                            Route::Reference
                        },
                        json!({"borrowed":u.check,"relies":u.relies,"reason":short(&u.reason)}),
                    );
                }
            }
            let node = Node::Report(e.event);
            match &e.entry.action {
                Action::Assess {
                    proposal, check, ..
                } => {
                    let current = summary.checks[proposal][check].reports.contains(&e.event);
                    self.graph.add(
                        node,
                        ids[&(*proposal, check.as_str())],
                        if current {
                            Route::Recorded
                        } else {
                            Route::Historical
                        },
                        json!({"assessment":e.event}),
                    );
                }
                Action::Request {
                    proposal, check, ..
                } => self.graph.add(
                    node,
                    ids[&(*proposal, check.as_str())],
                    Route::Recorded,
                    json!({"request":e.event}),
                ),
                Action::Answer { request, .. } => self.graph.add(
                    node,
                    Node::Report(*request),
                    Route::Recorded,
                    json!({"answer":e.event}),
                ),
                Action::Accept { adoption, .. } => self.graph.add(
                    node,
                    Node::Report(*adoption),
                    Route::Recorded,
                    json!({"acceptance":e.event}),
                ),
                Action::Adopt { proposal, .. } | Action::Select { proposal } => self.graph.add(
                    node,
                    Node::Report(*proposal),
                    Route::Recorded,
                    json!({"about":proposal}),
                ),
                _ => {}
            }
        }
    }
}

struct View<'a> {
    scan: &'a Scan,
    summary: SummaryIndex,
    records: BTreeMap<Event, &'a crate::store::review::Reading>,
}

const OBSERVED_CHECK: u8 = 4;

impl View<'_> {
    fn rank(&self, node: Node) -> u8 {
        match node {
            Node::Claim(n) => {
                let r = self.records[&n];
                let c = &r.change.claim;
                if c.owner.is_some()
                    || c.wait.is_some()
                    || matches!(c.kind, Some(Kind::Decision | Kind::Proposal | Kind::Work))
                {
                    0
                } else {
                    2
                }
            }
            Node::Check(n, i) => {
                let e = &self.scan.work.0.entries[&n];
                let s = &self.summary.checks[&n][&e.checks()[i].id];
                if s.reported == Some(super::State::Observed) && s.reconsider.is_empty() {
                    OBSERVED_CHECK
                } else if self.summary.streams[&e.stream]
                    .adoptions
                    .keys()
                    .any(|a| self.summary.delegation[&n].adoptions.contains_key(a))
                {
                    1
                } else {
                    3
                }
            }
            Node::Report(_) => 5,
        }
    }

    fn describe(&self, node: Node) -> Value {
        match node {
            Node::Report(event) => {
                let r = &self.scan.reports[&event];
                let f = &r.finding;
                let note = self
                    .scan
                    .work
                    .0
                    .entries
                    .get(&event)
                    .map_or(f.note.as_str(), |e| &e.entry.reason);
                json!({"kind":"report","event":event,"receipt":r.receipt,
                    "source":f.source.as_deref().map(short),"revision_label":f.source_revision.as_deref().map(short),
                    "relation":f.relation,"partial":f.part.is_some(),"excerpt":short(note),
                    "withdrawn":self.scan.withdrawn.contains(&event)})
            }
            Node::Claim(event) => {
                let r = self.records[&event];
                let c = &r.change;
                let claim = &c.claim;
                let disputes = r.challenges.as_deref().unwrap_or_default();
                json!({"kind":"reviewed","event":event,"claim":claim.id,"revision":r.last_reviewed,
                    "role":claim.kind,"excerpt":short(&claim.text),"scope":short(&claim.scope),
                    "owner":claim.owner.as_deref().map(short),"wait":claim.wait.as_deref().map(short),
                    "holds":short(&c.holds),"unknown":short(&c.unknown),"next":short(&c.next),
                    "open_challenges":disputes.len(),"example_challenge":disputes.first().map(|r|r.event)})
            }
            Node::Check(proposal, i) => {
                let e = &self.scan.work.0.entries[&proposal];
                let c = &e.checks()[i];
                let s = &self.summary.checks[&proposal][&c.id];
                let stream = &self.summary.streams[&e.stream];
                let adopted = self.summary.delegation[&proposal]
                    .adoptions
                    .keys()
                    .filter(|n| stream.adoptions.contains_key(n))
                    .copied()
                    .collect::<Vec<_>>();
                let follow_up: Vec<_> = s
                    .reports
                    .iter()
                    .take(3)
                    .filter_map(|event| {
                        if let Action::Assess { next, .. } =
                            &self.scan.work.0.entries[event].entry.action
                        {
                            Some(json!({"assessment":event,"next":short(next)}))
                        } else {
                            None
                        }
                    })
                    .collect();
                let prompts: Vec<_> = s
                    .reconsider
                    .iter()
                    .take(3)
                    .map(|cause| match cause {
                        super::Cause::Claim(id) => json!({"claim_event":self.scan.latest[id]}),
                        _ => json!(cause),
                    })
                    .collect();
                json!({"kind":"check","event":proposal,"check":c.id,"consumer":short(&c.consumer),
                    "source":short(&e.source),"revision_label":short(&e.revision),
                    "outcome":short(&c.outcome),"verify":short(&c.verify),
                    "adoptions":adopted.iter().take(3).collect::<Vec<_>>(),"adoption_count":adopted.len(),
                    "reported":s.reported,"follow_up":follow_up,"reports":s.reports.iter().take(3).collect::<Vec<_>>(),
                    "report_count":s.reports.len(),"reconsider_count":s.reconsider.len(),
                    "disputed_count":s.disputed_history.len(),
                    "disputed_history":s.disputed_history.iter().take(3).collect::<Vec<_>>(),
                    "reconsider":prompts})
            }
        }
    }

    fn item<'a>(
        &'a self,
        node: Node,
        seen: &BTreeMap<Node, Visit<'_>>,
        path_claims: &mut BTreeMap<Event, &'a str>,
    ) -> Value {
        let mut item = self.describe(node);
        let v = &seen[&node];
        item["route"] = json!(v.route);
        let mut path = Vec::new();
        let mut cursor = Some(node);
        // Bound the preview even for a very deep chain. Every step can
        // be inspected independently at this pin.
        while let Some(n) = cursor
            && path.len() < 8
        {
            let step = &seen[&n];
            let mut detail = step.edge.detail.clone();
            detail["to"] = json!(n);
            detail["via"] = json!(step.edge.route);
            if let Node::Report(e) = n {
                detail["receipt"] = json!(self.scan.reports[&e].receipt);
                if let Some(objection) = self.scan.objections.get(&self.scan.roots[&e]) {
                    detail["thread_objection"] = json!(objection);
                    // The marker is thread-wide. Its reply can target a
                    // suggested use or another reply, even off this path.
                    let finding = &self.scan.reports[objection].finding;
                    if let Some(relation) = &finding.relation {
                        let target = self.scan.by_id[&relation.target().to_string()];
                        detail["objection_target"] = json!({
                            "event": target, "relation": relation,
                            "suggested_use": self.scan.suggestions.contains_key(&target),
                            "partial": finding.part.is_some(),
                        });
                    }
                }
                if self.scan.withdrawn.contains(&e) {
                    detail["withdrawn"] = json!(true);
                }
            }
            if let Node::Check(p, i) = n {
                detail["check"] = json!(self.scan.work.0.entries[&p].checks()[i].id);
            }
            if let Node::Claim(e) = n {
                let record = self.records[&e];
                path_claims.insert(e, &record.change.claim.id);
                if let Some(first) = record.challenges.as_ref().and_then(|l| l.first()) {
                    detail["open_challenge"] = json!(first.event);
                }
            }
            path.push(detail);
            cursor = step.prior;
        }
        path.reverse();
        // Omitted hops may include the very objection that motivated the
        // lookup. An unassessed prerequisite is a different follow-up.
        let mut omitted = cursor;
        let mut reconsider = None;
        while let Some(n) = omitted {
            let objection = match n {
                Node::Report(e) => self.scan.objections.get(&self.scan.roots[&e]).copied(),
                Node::Claim(e) => self.records[&e]
                    .challenges
                    .as_ref()
                    .and_then(|r| r.first())
                    .map(|r| r.event),
                Node::Check(p, i) => {
                    let c = &self.scan.work.0.entries[&p].checks()[i];
                    if reconsider.is_none() && !self.summary.checks[&p][&c.id].reconsider.is_empty()
                    {
                        reconsider = Some(json!({"proposal":p,"check":c.id}));
                    }
                    None
                }
            };
            if let Some(n) = objection {
                item["omitted_attention"] = json!(n);
                break;
            }
            omitted = seen[&n].prior;
        }
        if let Some(follow_up) = reconsider {
            item["omitted_reconsider"] = follow_up;
        }
        item["omitted_steps"] = json!(v.distance + 1 - path.len());
        item["prior"] = json!(cursor);
        item["path"] = Value::Array(path);
        item
    }
}

impl Store {
    pub async fn impact(
        &mut self,
        project: &Project,
        start: Start,
        at: Option<&str>,
        after: usize,
        limit: u32,
    ) -> Result<Value> {
        self.impact_page(project, start, at, after, limit, false)
            .await
    }

    pub async fn impact_page(
        &mut self,
        project: &Project,
        start: Start,
        at: Option<&str>,
        after: usize,
        limit: u32,
        checks: bool,
    ) -> Result<Value> {
        ensure!((1..=25).contains(&limit), "expected 1 to 25 results");
        match &start {
            Start::Source(text) | Start::Claim(text) => super::present(text)?,
            Start::Event(n) => ensure!(*n > 0, "expected a positive event"),
            _ => {}
        }
        let mut scan = Scan::default();
        let mut page = self.changes_page(project, None, at, None, 500).await?;
        loop {
            for row in page.events {
                match row {
                    ProjectEvent::Receipt(r) => scan.receipt(*r, &start)?,
                    ProjectEvent::Publication(p) => {
                        scan.work.published(&p);
                        scan.revisions.insert(p.event, p.revision);
                        scan.latest.insert(p.change.claim.id.clone(), p.event);
                        scan.history.push(*p);
                    }
                }
            }
            let Some(cursor) = page.next_cursor else {
                break;
            };
            page = self
                .changes_page(project, None, None, Some(&cursor), 500)
                .await?;
        }
        let mut records = scan.reviews(&start, page.revision)?;
        self.attach_challenges(project, page.revision, page.through, &mut records)
            .await?;
        let summary = scan.work.0.summarize(&records)?;
        scan.connect_checks(&summary);
        let view = View {
            scan: &scan,
            summary,
            records: records.iter().map(|(id, r)| (scan.latest[id], r)).collect(),
        };
        let seen = scan.graph.walk();
        // Traverse all intermediates first. Offsets and totals belong to
        // the requested result set, including when no check was reached.
        let mut order: Vec<_> = seen
            .keys()
            .copied()
            .filter(|k| !checks || matches!(k, Node::Check(..)))
            .collect();
        let total = order.len();
        ensure!(after <= total, "invalid impact offset");
        order.sort_by_cached_key(|k| {
            let route = seen[k].route;
            let rank = view.rank(*k);
            // In the focused view, put unresolved live checks ahead of
            // settled ones, even if the former use a suggested link.
            let lower_priority = checks && (route >= Route::Historical || rank == OBSERVED_CHECK);
            (lower_priority, route, rank, seen[k].distance, Reverse(*k))
        });
        let mut path_claims = BTreeMap::new();
        let nodes = &order[after..total.min(after + limit as usize)];
        let items: Vec<_> = nodes
            .iter()
            .map(|&n| view.item(n, &seen, &mut path_claims))
            .collect();
        // A page carries each full path identifier once. Claim items
        // already provide their event to ID mapping.
        for item in &items {
            if item["kind"] == "reviewed"
                && let Some(n) = item["event"].as_i64()
            {
                path_claims.remove(&n);
            }
        }
        let end = after + items.len();
        let mut result = json!({"pin":page.pin,"selector":start,"total":total,"after":after,"items":items,"path_claims":path_claims,
            "next_after":(end<total).then_some(end),"invalid_workstream_entries":scan.work.invalid_count(),
            "scope":"Candidate consumers, one recorded path each. Verify the diff, scope, owner and timing. Check receipts for attribution, earlier views and other evidence for alternatives. No match cannot establish safety."});
        let mut guide = Guide::default();
        if !scan.uses.reads.is_empty() {
            // The counts cover the exact starting threads at the pin.
            // Offer one read per relevant report on its own ordinary page.
            result["margin_uses"] = json!({
                "suggestions": scan.uses.suggestions,
                "retired": scan.uses.retired,
                "receipts": scan.uses.reads.len(),
                "scope": "Suggested uses in the starting threads, including whole withdrawals. Page impact without --checks at this pin. Follow guide.reads and verify current work and outside review before acting."
            });
            for node in nodes {
                if let Node::Report(event) = node
                    && scan.uses.reads.contains(event)
                {
                    guide.connected(*event, &scan.reports[event].receipt, &page.pin);
                }
            }
        }
        if checks {
            let mut proposals = BTreeSet::new();
            for &node in nodes {
                if let Node::Check(event, _) = node
                    && proposals.insert(event)
                {
                    guide.proposal(event, &page.pin);
                }
            }
            match &start {
                Start::Source(s) => guide.source(s, &page.pin),
                Start::Receipt(id) => guide.uses(&id.to_string(), &page.pin),
                Start::Event(n) => {
                    if let Some(r) = scan.reports.get(n) {
                        guide.uses(&r.receipt, &page.pin);
                    }
                }
                _ => (),
            }
            result["checks_only"] = json!(true);
            result["all_items"] = json!(seen.len());
        }
        if checks || !scan.uses.reads.is_empty() {
            result["guide"] = json!(guide);
        }
        Ok(result)
    }
}
