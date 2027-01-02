//! A ranked directory of routes into the existing readers. The event sequence
//! fixes both evidence and review cutoffs. No inference of adoption or authority.
use super::context::{Target, prior_connection};
use super::margins::{Index, Link, Margins, excerpt};
use super::navigation::LinkKind;
use super::review::{ProjectEvent, Publication};
use super::terms::Terms;
use super::workstream::StreamIndex;
use super::{Project, Receipt, Relation, Store};
use anyhow::{Context, Result, ensure};
use serde::Serialize;
use std::cmp::Reverse;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use uuid::Uuid;

mod guide;

type Event = i64;

#[derive(Serialize)]
pub struct Query {
    pub text: Option<String>,
    pub source: Option<String>,
    pub topic: Option<String>,
    pub receipt: Option<Uuid>,
    pub claim: Option<String>,
    pub event: Option<Event>,
}

#[derive(Serialize)]
pub struct Page {
    pin: String,
    selector: Query,
    after: usize,
    total: usize,
    next_after: Option<usize>,
    term_count: usize,
    unmatched: Vec<&'static str>,
    invalid_workstream_entries: usize,
    #[serde(skip_serializing_if = "Option::is_none")]
    margin_notes: Option<Margins>,
    items: Vec<Item>,
    guide: guide::Guide,
    scope: &'static str,
}

#[derive(Serialize, Default)]
struct Item {
    event: Event,
    #[serde(skip_serializing_if = "Option::is_none")]
    claim: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    revision: Option<i64>,
    #[serde(skip_serializing_if = "Option::is_none")]
    receipt: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    stream: Option<Event>,
    kind: &'static str,
    #[serde(skip_serializing_if = "Option::is_none")]
    topic: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    target_event: Option<Event>,
    #[serde(skip)]
    live_suggestion: Option<Event>,
    #[serde(skip_serializing_if = "Option::is_none")]
    latest_reply: Option<Event>,
    actor: String,
    excerpt: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    claim_scope: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    qualification: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    next: Option<String>,
    exact: Vec<&'static str>,
    matched_terms: Vec<String>,
    via: Vec<Route>,
    more_routes: usize,
    withdrawn: bool,
    thread_disputed: bool,
}

#[derive(Serialize)]
struct Route {
    from_event: Event,
    route: &'static str,
    #[serde(skip_serializing_if = "Option::is_none")]
    input_event: Option<Event>,
    #[serde(skip_serializing_if = "Option::is_none")]
    revision: Option<i64>,
    #[serde(skip_serializing_if = "Option::is_none")]
    changed: Option<bool>,
    #[serde(skip_serializing_if = "Option::is_none")]
    link: Option<LinkKind>,
}

impl Route {
    fn priority(&self, starts: &BTreeSet<Event>) -> u8 {
        match self.route {
            "selected_input" if starts.contains(&self.from_event) => 4,
            "suggested_here" | "selected_input" => 2,
            _ => 1,
        }
    }

    fn new(from_event: Event, route: &'static str) -> Self {
        Self {
            from_event,
            route,
            input_event: None,
            revision: None,
            changed: None,
            link: None,
        }
    }
}

impl Item {
    fn seed(&self) -> bool {
        !self.exact.is_empty() || !self.matched_terms.is_empty()
    }

    // Rank on every route. Only shorten the response after selecting the
    // page, retaining the strongest explanation even on a popular subject.
    fn preview(mut self, starts: &BTreeSet<Event>) -> Self {
        const LIMIT: usize = 6;
        if self.via.len() > LIMIT {
            self.more_routes = self.via.len() - LIMIT;
            self.via.sort_by_key(|r| Reverse(r.priority(starts)));
            self.via.truncate(LIMIT);
        }
        self
    }

    fn rank(
        &self,
        terms: usize,
        starts: &BTreeSet<Event>,
    ) -> (bool, u8, usize, usize, bool, Event) {
        let direct = if !self.exact.is_empty()
            && (self.claim.is_some()
                || self.exact.contains(&"receipt")
                || self.exact.contains(&"event"))
        {
            5
        } else if !self.exact.is_empty() || (terms > 0 && self.matched_terms.len() == terms) {
            3
        } else {
            0
        };
        let tier = self
            .via
            .iter()
            .map(|r| r.priority(starts))
            .fold(direct, u8::max);
        (
            !self.withdrawn,
            tier,
            self.exact.len(),
            self.matched_terms.len(),
            self.claim.is_some(),
            self.event,
        )
    }
}

#[derive(Default)]
struct Directory {
    margins: Index,
    items: BTreeMap<Event, Item>,
    receipts: HashMap<String, Event>,
    roots: HashMap<Event, Event>,
    disputed: BTreeSet<Event>,
    latest_replies: HashMap<Event, Event>,
    suggestions: Vec<(Event, Event)>,
    topics: Vec<(Event, String)>,
    // A starting event may be an earlier publication of a current record.
    publication_at_event: Option<(String, i64)>,
    work: StreamIndex,
    named: Vec<(Event, String)>,
    latest: BTreeMap<String, Publication>,
    // Last selection of each input by each claim, including earlier versions.
    selections: BTreeMap<(Event, String), i64>,
}

impl Directory {
    fn receipt(&mut self, row: Receipt, q: &Query, terms: &Terms) -> Result<()> {
        let f = &row.finding;
        let event = row.event;
        let mut item = Item {
            event,
            kind: "report",
            ..Default::default()
        };
        if q.receipt.is_some_and(|id| id.to_string() == row.receipt) {
            item.exact.push("receipt");
        }
        if q.event == Some(event) {
            item.exact.push("event");
        }
        let mut root = event;
        if let Some(rel) = &f.relation {
            let parent = *self
                .receipts
                .get(&rel.target().to_string())
                .context("missing reply target")?;
            root = self.roots[&parent];
            self.margins.reply(root, &row, rel);
            self.latest_replies.insert(root, event);
            if !matches!(rel, Relation::Corroborates(_)) {
                self.disputed.insert(root);
            }
            if matches!(rel, Relation::Withdraws(_)) && f.part.is_none() {
                self.items
                    .get_mut(&parent)
                    .context("missing withdrawn receipt")?
                    .withdrawn = true;
            }
            item.kind = "reply";
        }
        self.roots.insert(event, root);
        let target = prior_connection(f, &self.receipts);
        let raw_source = q.source.is_some() && q.source == f.source;
        if raw_source {
            item.exact.push("source");
        }
        let locator = if let Some((id, target)) = &target {
            item.kind = "suggestion";
            let locator = match target {
                Target::Topic(topic) => {
                    item.topic = Some(topic.clone());
                    if topic.starts_with("subject-") {
                        self.topics.push((event, topic.clone()));
                    }
                    if q.topic.as_ref() == Some(topic) {
                        item.exact.push("topic");
                    }
                    topic
                }
                Target::Source(source) => {
                    if !raw_source && q.source.as_ref() == Some(source) {
                        item.exact.push("source");
                    }
                    source
                }
            };
            let original = self.receipts[&id.to_string()];
            item.target_event = Some(original);
            self.suggestions.push((event, original));
            locator.as_str()
        } else {
            f.source.as_deref().unwrap_or("")
        };
        item.excerpt = if let Some((stream, kind, reason, claims)) = self.work.record(&row) {
            item.stream = Some(stream);
            item.kind = kind;
            self.named
                .extend(claims.into_iter().map(|id| (event, id.to_owned())));
            excerpt(reason)
        } else {
            excerpt(&f.note)
        };
        if terms.len() > 0 {
            item.matched_terms = if item.stream.is_some() {
                terms.matches(self.work.words(event).into_iter().chain([locator]))
            } else {
                terms.matches([f.note.as_str(), locator])
            };
        }
        self.receipts.insert(row.receipt.clone(), event);
        item.receipt = Some(row.receipt);
        item.actor = excerpt(&row.actor);
        self.items.insert(event, item);
        Ok(())
    }

    fn publication(&mut self, p: Publication, q: &Query) -> Result<()> {
        if q.event == Some(p.event) {
            self.publication_at_event = Some((p.change.claim.id.clone(), p.revision));
        }
        self.work.published(&p);
        for input in &p.change.inputs {
            let id = *self
                .receipts
                .get(&input.receipt.to_string())
                .context("missing selected receipt")?;
            self.margins.reviewed(id, input.part.is_none());
            self.selections
                .insert((id, p.change.claim.id.clone()), p.revision);
        }
        self.latest.insert(p.change.claim.id.clone(), p);
        Ok(())
    }

    fn reviewed(&mut self, q: &Query, terms: &Terms) {
        for (id, p) in &self.latest {
            let c = &p.change;
            let claim = &c.claim;
            let mut item = Item {
                event: p.event,
                kind: "reviewed",
                claim: Some(id.clone()),
                revision: Some(p.revision),
                actor: excerpt(&p.reviewer),
                excerpt: excerpt(&claim.text),
                claim_scope: Some(excerpt(&claim.scope)),
                qualification: Some(excerpt(&c.unknown)),
                next: Some(excerpt(&c.next)),
                ..Default::default()
            };
            if q.claim.as_ref() == Some(id) {
                item.exact.push("claim");
            }
            if id.starts_with("subject-") && q.topic.as_ref() == Some(id) {
                item.exact.push("topic");
            }
            if let Some((name, rev)) = &self.publication_at_event
                && id == name
            {
                if *rev == p.revision {
                    item.exact.push("event");
                } else {
                    item.via.push(Route {
                        revision: Some(*rev),
                        changed: Some(true),
                        ..Route::new(q.event.unwrap(), "earlier_publication")
                    });
                }
            }
            if c.evidence
                .iter()
                .any(|e| q.source.as_ref() == Some(&e.source))
            {
                item.exact.push("source");
            }
            let fields = [
                id,
                &claim.text,
                &claim.scope,
                &c.reason,
                &c.holds,
                &c.unknown,
                &c.next,
            ]
            .into_iter()
            .chain(claim.owner.iter())
            .chain(claim.wait.iter())
            .chain(&claim.alternatives)
            .chain(claim.links.iter().map(|l| &l.reason))
            .chain(c.inputs.iter().map(|i| &i.reason))
            .chain(c.evidence.iter().flat_map(|e| [&e.source, &e.passage]));
            item.matched_terms = terms.matches(fields);
            self.items.insert(p.event, item);
        }
    }

    fn expand(&mut self, terms: usize) {
        // A partial word match is useful on its own. Expanding every common
        // word into its neighborhood can bury a much better match.
        let strong = |i: &Item| !i.exact.is_empty() || terms > 0 && i.matched_terms.len() == terms;
        let mut anchors: BTreeSet<_> = self
            .items
            .values()
            .filter(|i| strong(i))
            .map(|i| i.event)
            .collect();
        // A topic and a reviewed subject can share a name. Show that lead
        // without turning it into a reviewed link or reviving a withdrawal.
        for (event, id) in &self.topics {
            if let Some(p) = self.latest.get(id) {
                if anchors.contains(&p.event) {
                    self.items
                        .get_mut(event)
                        .unwrap()
                        .via
                        .push(Route::new(p.event, "same_topic"));
                    anchors.insert(*event);
                } else if anchors.contains(event) && !self.items[event].withdrawn {
                    self.items
                        .get_mut(&p.event)
                        .unwrap()
                        .via
                        .push(Route::new(*event, "same_topic"));
                }
            }
        }
        for &(via, target) in &self.suggestions {
            if !self.items[&via].withdrawn && !self.items[&target].withdrawn {
                self.items.get_mut(&target).unwrap().live_suggestion = Some(via);
            }
            if anchors.contains(&via) && !self.items[&via].withdrawn {
                self.items
                    .get_mut(&target)
                    .unwrap()
                    .via
                    .push(Route::new(via, "suggested_here"));
                anchors.insert(target);
            } else if anchors.contains(&target) {
                self.items
                    .get_mut(&via)
                    .unwrap()
                    .via
                    .push(Route::new(target, "suggestion_for"));
            }
        }

        // Index seeds once, even when many reports name one stream or thread.
        let mut threads = BTreeMap::new();
        let mut streams = BTreeMap::new();
        for &e in &anchors {
            if let Some(&root) = self.roots.get(&e) {
                threads.entry(root).or_insert(e);
                if let Some(stream) = self.items[&root].stream {
                    streams.entry(stream).or_insert(e);
                }
            }
        }
        for (&e, &root) in &self.roots {
            let item = self.items.get_mut(&e).unwrap();
            item.thread_disputed = self.disputed.contains(&root);
            item.latest_reply = self.latest_replies.get(&root).copied();
            if let Some(&from) = threads.get(&root)
                && from != e
            {
                item.via.push(Route::new(from, "same_thread"));
            }
            if let Some(&from) = item.stream.as_ref().and_then(|s| streams.get(s))
                && from != e
            {
                item.via.push(Route::new(from, "same_stream"));
            }
        }

        for (&(input, ref id), &revision) in &self.selections {
            let current = &self.latest[id];
            let root = self.roots[&input];
            let changed = revision != current.revision;
            let claim = self.items.get_mut(&current.event).unwrap();
            claim.thread_disputed |= self.disputed.contains(&root);
            claim.latest_reply = claim
                .latest_reply
                .max(self.latest_replies.get(&root).copied());
            if anchors.contains(&input) {
                claim.via.push(Route {
                    revision: Some(revision),
                    changed: Some(changed),
                    ..Route::new(input, "selected_input")
                });
            } else if let Some(&from) = threads.get(&root) {
                claim.via.push(Route {
                    revision: Some(revision),
                    changed: Some(changed),
                    input_event: Some(input),
                    ..Route::new(from, "input_thread")
                });
            }
            if anchors.contains(&current.event) {
                self.items.get_mut(&input).unwrap().via.push(Route {
                    revision: Some(revision),
                    changed: Some(changed),
                    ..Route::new(current.event, "reviewed_in")
                });
            }
        }

        for (entry, id) in &self.named {
            if let Some(p) = self.latest.get(id) {
                if anchors.contains(entry) {
                    self.items
                        .get_mut(&p.event)
                        .unwrap()
                        .via
                        .push(Route::new(*entry, "named_in_check"));
                }
                if anchors.contains(&p.event) {
                    self.items
                        .get_mut(entry)
                        .unwrap()
                        .via
                        .push(Route::new(p.event, "check_names"));
                }
            }
        }
        for p in self.latest.values() {
            for link in &p.change.claim.links {
                if let Some(target) = self.latest.get(&link.target) {
                    for (from, to, route) in [
                        (p.event, target.event, "links_to"),
                        (target.event, p.event, "linked_from"),
                    ] {
                        if anchors.contains(&from) {
                            self.items.get_mut(&to).unwrap().via.push(Route {
                                from_event: from,
                                route,
                                input_event: None,
                                link: Some(link.kind.clone()),
                                revision: Some(link.revision),
                                changed: Some(link.revision != target.revision),
                            });
                        }
                    }
                }
            }
        }
    }

    fn page(
        mut self,
        selector: Query,
        terms: usize,
        pin: String,
        after: usize,
        limit: usize,
    ) -> Result<Page> {
        self.expand(terms);
        let mut hits: Vec<_> = self
            .items
            .into_values()
            .filter(|i| i.seed() || !i.via.is_empty())
            .collect();
        let total = hits.len();
        ensure!(after <= total, "invalid discover offset");
        // A selector can be satisfied elsewhere even on a full page.
        let starts = hits
            .iter()
            .filter(|i| !i.exact.is_empty())
            .map(|i| i.event)
            .collect();
        hits.sort_by_cached_key(|i| Reverse(i.rank(terms, &starts)));
        let page = &hits[after..(after + limit).min(total)];
        let mut unmatched = Vec::new();
        let mut not_on_page = Vec::new();
        for (key, set) in [
            ("source", selector.source.is_some()),
            ("claim", selector.claim.is_some()),
            ("topic", selector.topic.is_some()),
            ("receipt", selector.receipt.is_some()),
            ("event", selector.event.is_some()),
        ] {
            if !set {
                continue;
            }
            let matches = |item: &Item| {
                item.exact.contains(&key)
                    || (key == "event" && item.via.iter().any(|r| r.route == "earlier_publication"))
            };
            if !hits.iter().any(matches) {
                unmatched.push(key);
            } else if !page.iter().any(matches) {
                not_on_page.push(key);
            }
        }
        if selector.text.is_some() && terms == 0 {
            unmatched.push("no_search_terms");
        }
        if terms > 0 {
            let complete = |i: &Item| i.matched_terms.len() == terms;
            if !hits.iter().any(complete) {
                unmatched.push("all_terms_in_one_record");
            } else if !page.iter().any(complete) {
                not_on_page.push("all_terms_in_one_record");
            }
        }
        let guide = guide::Guide::for_page(page, &pin, not_on_page);
        Ok(Page {
            margin_notes: None,
            selector,
            pin,
            guide,
            after,
            total,
            term_count: terms,
            unmatched,
            invalid_workstream_entries: self.work.invalid_count(),
            next_after: (total - after > limit).then_some(after + limit),
            items: hits
                .into_iter()
                .skip(after)
                .take(limit)
                .map(|i| i.preview(&starts))
                .collect(),
            scope: "Union of exact routes, whole words and nearby records at this pin. Reports and suggestions are attributed, even when selected. Check thread disputes and historical links. Use trace ID, context --receipt UUID --explain or workstream --event N at this pin. Missing routes do not establish absence or permission.",
        })
    }
}

impl Page {
    // A review or reply may outrank a matching suggestion. A partial
    // word match starts no route, but its own reply still names a thread.
    fn margin_links(&self, matched: &HashMap<Event, Event>, index: &Index) -> Vec<Link> {
        let mut links = Vec::new();
        let mut seen = BTreeSet::new();
        let mut add = |suggestion, original| {
            if seen.insert(suggestion) {
                links.push(Link {
                    original,
                    suggestion,
                    matched: matched.contains_key(&suggestion),
                });
            }
        };
        for item in &self.items {
            if let Some(original) = item.target_event {
                add(item.event, original);
            }
            let root = index.root(item.event);
            if root != item.event
                && let Some(&original) = matched.get(&root)
            {
                add(root, original);
            }
            for route in &item.via {
                if let Some(&original) = matched.get(&route.from_event) {
                    add(route.from_event, original);
                }
            }
        }
        links
    }
}

impl Store {
    pub async fn discover(
        &mut self,
        project: &Project,
        selector: Query,
        at: Option<&str>,
        after: usize,
        limit: u32,
    ) -> Result<Page> {
        ensure!((1..=50).contains(&limit), "expected 1 to 50 results");
        for value in [&selector.source, &selector.topic, &selector.claim]
            .into_iter()
            .flatten()
        {
            ensure!(!value.trim().is_empty(), "blank discover selector");
        }
        let text = selector.text.as_deref().unwrap_or("");
        ensure!(text.len() <= 512, "question exceeds 512 bytes");
        let terms = Terms::new(text);
        ensure!(
            terms.len() > 0
                || selector.claim.is_some()
                || selector.source.is_some()
                || selector.topic.is_some()
                || selector.receipt.is_some()
                || selector.event.is_some(),
            "supply search terms or an exact selector"
        );
        let mut scan = Directory::default();
        let mut page = self.changes_page(project, None, at, None, 500).await?;
        loop {
            for event in page.events {
                match event {
                    ProjectEvent::Receipt(r) => scan.receipt(*r, &selector, &terms)?,
                    ProjectEvent::Publication(p) => scan.publication(*p, &selector)?,
                }
            }
            let Some(cursor) = page.next_cursor else {
                break;
            };
            page = self
                .changes_page(project, None, None, Some(&cursor), 500)
                .await?;
        }
        scan.reviewed(&selector, &terms);
        let index = std::mem::take(&mut scan.margins);
        let matched = scan
            .suggestions
            .iter()
            .copied()
            .filter(|(event, _)| scan.items[event].seed())
            .collect();
        let mut result = scan.page(selector, terms.len(), page.pin, after, limit as usize)?;
        let links = result.margin_links(&matched, &index);
        let arrivals = self.receipts_at(project, &index.required(&links)).await?;
        result.margin_notes = index.render(&links, |event| arrivals.get(&event))?;
        Ok(result)
    }
}
