//! Workstream entries are attributed, unreviewed findings. References use project
//! events at the writer's full view pin. No implicit last-writer-wins decisions.
use super::{Finding, Project, Receipt, Relation, Store, review::Account};
use anyhow::{Context, Result, ensure};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use uuid::Uuid;

const PREFIX: &str = "commonbasis:workstream:v1\n";
const ENTRY_LIMIT: usize = 64 * 1024;
type Event = i64;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Draft {
    source: String,
    revision: String,
    basis: String,
    entry: Entry,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Entry {
    by: String,
    reason: String,
    action: Action,
}

#[derive(Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
enum Action {
    Proposal {
        intent: String,
        revises: Option<Event>,
        checks: Vec<Check>,
    },
    Select {
        proposal: Event,
    },
    Adopt {
        proposal: Event,
        discretion: String,
        escalate: String,
        replaces: Option<Event>,
    },
    Accept {
        adoption: Event,
        scope: String,
    },
    Request {
        proposal: Event,
        check: String,
        ask: String,
    },
    Answer {
        request: Event,
        reply: String,
    },
    Assess {
        proposal: Event,
        check: String,
        state: State,
        next: String,
        replaces: Option<Event>,
    },
}

#[derive(Serialize, Deserialize, PartialEq, Copy, Clone)]
#[serde(rename_all = "snake_case")]
enum State {
    Observed,
    Contradicted,
    Unknown,
    Deferred,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Check {
    id: String,
    consumer: String,
    outcome: String,
    verify: String,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    requires: Vec<String>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    uses: Vec<Borrow>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    claims: Vec<String>,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Borrow {
    proposal: Event,
    check: String,
    reason: String,
    relies: bool,
}

#[derive(Serialize)]
struct Report {
    stream: Event,
    event: Event,
    receipt: String,
    actor: String,
    source: String,
    revision: String,
    basis: String,
    entry: Entry,
}

#[derive(Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Query {
    Source(String),
    Event(Event),
    Receipt(Uuid),
}

#[derive(Serialize, Default)]
struct Summary {
    proposals: Vec<Event>,
    selections: Vec<Event>,
    // Reported, not authenticated. Competing replacements stay visible.
    adoptions: BTreeMap<Event, Vec<Event>>,
    requests: BTreeMap<Event, Vec<Event>>,
    // Root entry -> challenges, corrections and withdrawals anywhere in its thread.
    objections: BTreeMap<Event, Vec<Event>>,
}

#[derive(Serialize, Default)]
struct Status {
    reports: Vec<Event>,
    reported: Option<State>,
    reconsider: Vec<Cause>,
}

#[derive(Serialize)]
#[serde(rename_all = "snake_case")]
enum Cause {
    Claim(String),
    Borrowed { proposal: Event, check: String },
    Requires(String),
    Disputed(Event),
    MultipleReports,
}

#[derive(Serialize)]
pub struct Return {
    pin: String,
    selector: Query,
    matched: Vec<Event>,
    streams: BTreeMap<Event, Summary>,
    entries: Vec<Report>,
    checks: BTreeMap<Event, BTreeMap<String, Status>>,
    replies: Vec<Receipt>,
    records: BTreeMap<String, super::review::Reading>,
    invalid: Vec<Event>,
    scope: &'static str,
}

fn present(value: &str) -> Result<()> {
    ensure!(!value.trim().is_empty(), "blank workstream field");
    Ok(())
}

#[derive(Default)]
struct Index {
    entries: BTreeMap<Event, Report>,
    replies: Vec<(Event, Receipt)>,
    invalid: Vec<Event>,
    // The publication event when a claim first became available.
    first: HashMap<String, Event>,
    matched_inputs: BTreeSet<String>,
    matched_claims: BTreeSet<String>,
}

impl Index {
    fn lookup(&self, event: Event, through: Event) -> Result<&Report> {
        ensure!(event <= through, "workstream reference after basis");
        self.entries.get(&event).context("unknown workstream event")
    }

    fn proposal(&self, event: Event, through: Event, key: Option<&str>) -> Result<Event> {
        let report = self.lookup(event, through)?;
        let Action::Proposal { checks, .. } = &report.entry.action else {
            anyhow::bail!("expected a proposal event");
        };
        if let Some(k) = key {
            ensure!(
                checks.iter().any(|c| c.id == k),
                "unknown check in that proposal"
            );
        }
        Ok(report.stream)
    }

    // The first proposal starts a stream. All other entries have to refer
    // to earlier typed events, including when an older client wrote a note.
    fn validate(&self, entry: &Entry, event: Event, through: Event) -> Result<Event> {
        present(&entry.by)?;
        present(&entry.reason)?;
        ensure!(through < event, "basis must precede workstream event");
        match &entry.action {
            Action::Proposal {
                intent,
                revises,
                checks,
            } => {
                present(intent)?;
                ensure!(
                    !checks.is_empty() && checks.len() <= 256,
                    "expected 1 to 256 checks"
                );
                let mut seen = BTreeSet::new();
                for c in checks {
                    for s in [&c.id, &c.consumer, &c.outcome, &c.verify] {
                        present(s)?;
                    }
                    ensure!(c.id.len() <= 128, "check ID too long");
                    for required in &c.requires {
                        ensure!(
                            seen.contains(required),
                            "requires must point to an earlier check"
                        );
                    }
                    ensure!(seen.insert(&c.id), "duplicate check ID");
                    for link in &c.uses {
                        present(&link.reason)?;
                        self.proposal(link.proposal, through, Some(&link.check))?;
                    }
                    for id in &c.claims {
                        ensure!(
                            self.first.get(id).is_some_and(|e| *e <= through),
                            "unknown claim at basis"
                        );
                    }
                }
                match revises {
                    Some(id) => self.proposal(*id, through, None),
                    None => Ok(event),
                }
            }
            Action::Select { proposal } => self.proposal(*proposal, through, None),
            Action::Adopt {
                proposal,
                discretion,
                escalate,
                replaces,
            } => {
                present(discretion)?;
                present(escalate)?;
                let stream = self.proposal(*proposal, through, None)?;
                if let Some(id) = replaces {
                    let prior = self.lookup(*id, through)?;
                    ensure!(
                        prior.stream == stream
                            && matches!(prior.entry.action, Action::Adopt { .. }),
                        "replace an adoption in the same workstream"
                    );
                }
                Ok(stream)
            }
            Action::Accept { adoption, scope } => {
                present(scope)?;
                let adopted = self.lookup(*adoption, through)?;
                ensure!(
                    matches!(adopted.entry.action, Action::Adopt { .. }),
                    "expected an adoption event"
                );
                Ok(adopted.stream)
            }
            Action::Request {
                proposal,
                check,
                ask,
            } => {
                present(ask)?;
                self.proposal(*proposal, through, Some(check))
            }
            Action::Answer { request, reply } => {
                present(reply)?;
                let asked = self.lookup(*request, through)?;
                ensure!(
                    matches!(asked.entry.action, Action::Request { .. }),
                    "expected a request event"
                );
                Ok(asked.stream)
            }
            Action::Assess {
                proposal,
                check,
                next,
                replaces,
                ..
            } => {
                present(next)?;
                if let Some(id) = replaces {
                    let prior = self.lookup(*id, through)?;
                    ensure!(
                        matches!(&prior.entry.action,
                            Action::Assess { proposal: p, check: c, .. } if p == proposal && c == check
                        ),
                        "replace only an assessment of this proposal and check"
                    );
                }
                self.proposal(*proposal, through, Some(check))
            }
        }
    }
}

// Read only project events at the return cutoff. A malformed ordinary note
// with the marker cannot impersonate a missing reference or hide valid work.
impl Store {
    async fn work_index(
        &mut self,
        project: &Project,
        through: Event,
        selector: Option<&Query>,
    ) -> Result<Index> {
        let mut index = Index::default();
        for published in self.history(project, through).await? {
            if matches!(selector, Some(Query::Event(n)) if *n == published.event) {
                index
                    .matched_claims
                    .insert(published.change.claim.id.clone());
            }
            index
                .first
                .entry(published.change.claim.id)
                .or_insert(published.event);
        }
        let mut after = 0;
        let mut roots = HashMap::new();
        loop {
            let (page, next) = self.inbox_page(project, after, through, 256).await?;
            for row in page {
                after = row.event;
                if selector.is_some_and(|q| {
                    q.matches(row.event, &row.receipt, row.finding.source.as_deref())
                }) {
                    index.matched_inputs.insert(row.receipt.clone());
                }
                if let Some(rel) = &row.finding.relation {
                    if let Some(&target) = roots.get(&rel.target().to_string()) {
                        roots.insert(row.receipt.clone(), target);
                        index.replies.push((target, row));
                    }
                    continue;
                }
                if !row.finding.note.starts_with(PREFIX) {
                    continue;
                }
                match index.parse(row) {
                    Ok(report) => {
                        roots.insert(report.receipt.clone(), report.event);
                        index.entries.insert(report.event, report);
                    }
                    Err(_) => index.invalid.push(after),
                }
            }
            if next.is_none() {
                break;
            }
        }
        Ok(index)
    }

    pub async fn work_finding(&mut self, project: &Project, draft: Draft) -> Result<Finding> {
        let Draft {
            source,
            revision,
            basis,
            entry,
        } = draft;
        present(&source)?;
        present(&revision)?;
        let through = self.cutoff(project, &basis, false).await?;
        ensure!(
            source.len() + revision.len() + basis.len() <= 8192,
            "workstream locator too long"
        );
        let index = self.work_index(project, through, None).await?;
        index.validate(&entry, through + 1, through)?;
        let note = format!("{PREFIX}{}", serde_json::to_string(&entry)?);
        ensure!(note.len() <= ENTRY_LIMIT, "workstream entry exceeds 64 KiB");
        Ok(Finding {
            note,
            source: Some(source),
            source_revision: Some(revision),
            basis: Some(basis),
            relation: None,
            part: None,
            evidence: None,
        })
    }

    pub async fn workstream(
        &mut self,
        project: &Project,
        selector: Query,
        through: Event,
    ) -> Result<Return> {
        if let Query::Source(s) = &selector {
            present(s)?;
        }
        let index = self.work_index(project, through, Some(&selector)).await?;
        let account = self.account(project, through, true).await?;
        index.read(selector, account)
    }
}

impl Index {
    fn parse(&self, row: Receipt) -> Result<Report> {
        let event = row.event;
        let f = row.finding;
        ensure!(f.note.len() <= ENTRY_LIMIT, "oversized entry");
        let entry = serde_json::from_str(f.note.strip_prefix(PREFIX).context("missing marker")?)?;
        let source = f.source.context("missing source")?;
        let revision = f.source_revision.context("missing source revision")?;
        present(&source)?;
        present(&revision)?;
        let basis = f.basis.context("missing basis")?;
        ensure!(
            source.len() + revision.len() + basis.len() <= 8192,
            "workstream locator too long"
        );
        // Store::submit_with_content already validated the basis in the receipt transaction.
        let through = basis
            .strip_prefix("at:")
            .and_then(|s| s.rsplit_once(':'))
            .context("missing view pin")?
            .1
            .parse()?;
        let stream = self.validate(&entry, event, through)?;
        Ok(Report {
            stream,
            event,
            receipt: row.receipt,
            actor: row.actor,
            source,
            revision,
            basis,
            entry,
        })
    }
}

impl Query {
    fn matches(&self, event: Event, receipt: &str, source: Option<&str>) -> bool {
        match self {
            Query::Source(path) => Some(path.as_str()) == source,
            Query::Event(id) => *id == event,
            Query::Receipt(id) => id.to_string() == receipt,
        }
    }
}

impl Report {
    fn checks(&self) -> &[Check] {
        match &self.entry.action {
            Action::Proposal { checks, .. } => checks,
            _ => &[],
        }
    }
}

type Checks = BTreeMap<Event, BTreeMap<String, Status>>;

impl Index {
    // Find a stream from either end. Follow declared contributions in both
    // directions, with one copy of each entry even in a diamond or cycle.
    fn discover(&self, selector: &Query, account: &Account) -> (Vec<Event>, BTreeSet<Event>) {
        let mut hits = BTreeSet::new();
        let mut edges = BTreeMap::<Event, Vec<Event>>::new();
        let mut claims = BTreeSet::new();
        let mut roots = BTreeSet::new();
        for (id, record) in &account.claims {
            let by_file = matches!(selector,Query::Source(source) if record.change.evidence.iter().any(|e|e.source==*source));
            if by_file
                || self.matched_claims.contains(id)
                || record
                    .change
                    .inputs
                    .iter()
                    .any(|i| self.matched_inputs.contains(&i.receipt.to_string()))
                || record
                    .challenges
                    .iter()
                    .flatten()
                    .any(|r| selector.matches(r.event, &r.receipt, r.finding.source.as_deref()))
            {
                claims.insert(id);
            }
        }
        for (event, r) in &self.replies {
            if selector.matches(r.event, &r.receipt, r.finding.source.as_deref()) {
                hits.insert(r.event);
                roots.insert(self.entries[event].stream);
            }
        }
        for e in self.entries.values() {
            if selector.matches(e.event, &e.receipt, Some(&e.source))
                || e.checks()
                    .iter()
                    .any(|c| c.claims.iter().any(|id| claims.contains(id)))
            {
                hits.insert(e.event);
                roots.insert(e.stream);
            }
            for b in e.checks().iter().flat_map(|c| &c.uses) {
                let other = self.entries[&b.proposal].stream;
                edges.entry(e.stream).or_default().push(other);
                edges.entry(other).or_default().push(e.stream);
            }
        }
        let mut stack = Vec::from_iter(roots.iter().copied());
        while let Some(root) = stack.pop() {
            for &other in edges.get(&root).into_iter().flatten() {
                if roots.insert(other) {
                    stack.push(other);
                }
            }
        }
        (hits.into_iter().collect(), roots)
    }

    fn read(mut self, selector: Query, mut account: Account) -> Result<Return> {
        let (matched, roots) = self.discover(&selector, &account);
        self.entries.retain(|_, e| roots.contains(&e.stream));
        self.replies
            .retain(|(target, _)| self.entries.contains_key(target));
        let mut streams = BTreeMap::<Event, Summary>::new();
        let mut checks = Checks::new();
        let mut wanted = BTreeSet::new();
        let mut disputed = BTreeSet::new();
        for (root, reply) in &self.replies {
            if !matches!(reply.finding.relation, Some(Relation::Corroborates(_))) {
                disputed.insert(*root);
                streams
                    .entry(self.entries[root].stream)
                    .or_default()
                    .objections
                    .entry(*root)
                    .or_default()
                    .push(reply.event);
            }
        }
        let mut replaced = BTreeSet::new();
        for e in self.entries.values() {
            match &e.entry.action {
                Action::Adopt {
                    replaces: Some(old),
                    ..
                }
                | Action::Assess {
                    replaces: Some(old),
                    ..
                } if !disputed.contains(&e.event) => {
                    replaced.insert(*old);
                }
                _ => (),
            }
        }
        for (&n, e) in &self.entries {
            let s = streams.entry(e.stream).or_default();
            match &e.entry.action {
                Action::Proposal { checks: cs, .. } => {
                    s.proposals.push(n);
                    let list = checks.entry(n).or_default();
                    for c in cs {
                        list.insert(c.id.clone(), Status::default());
                        wanted.extend(c.claims.iter().cloned());
                    }
                }
                Action::Select { .. } => s.selections.push(n),
                Action::Adopt { .. } if !replaced.contains(&n) => {
                    s.adoptions.entry(n).or_default();
                }
                Action::Accept { adoption, .. } => {
                    if let Some(accepted) = s.adoptions.get_mut(adoption) {
                        accepted.push(n);
                    }
                }
                Action::Request { .. } => {
                    s.requests.entry(n).or_default();
                }
                Action::Answer { request, .. } => s.requests.entry(*request).or_default().push(n),
                Action::Assess {
                    proposal, check, ..
                } if !replaced.contains(&n) => {
                    checks
                        .get_mut(proposal)
                        .unwrap()
                        .get_mut(check)
                        .unwrap()
                        .reports
                        .push(n);
                }
                _ => (),
            }
        }
        account.claims.retain(|id, _| wanted.contains(id));
        self.assess(&mut checks, &account, &disputed)?;
        Ok(Return {
            pin: account.pin,
            selector,
            matched,
            streams,
            entries: self.entries.into_values().collect(),
            checks,
            replies: self.replies.into_iter().map(|(_, r)| r).collect(),
            records: account.claims,
            invalid: self.invalid,
            scope: "Attributed reports. A disputed replacement leaves both accounts in view. Check objections, scope and evidence. Verify the effect separately from the reply. No inferred adoption, authority or readiness. Empty results cover declared routes only.",
        })
    }

    fn assess(
        &self,
        checks: &mut Checks,
        account: &Account,
        disputed: &BTreeSet<Event>,
    ) -> Result<()> {
        // Proposal references run backwards in event order, prerequisites
        // backwards within a proposal. Propagate review prompts, never outcomes.
        let mut flagged = BTreeSet::new();
        for e in self.entries.values().filter(|e| !e.checks().is_empty()) {
            let rev: i64 = e
                .basis
                .split(':')
                .nth(2)
                .context("missing revision")?
                .parse()?;
            for c in e.checks() {
                let status = checks.get_mut(&e.event).unwrap().get_mut(&c.id).unwrap();
                for id in &c.claims {
                    let record = &account.claims[id];
                    if record.last_reviewed > rev
                        || record.challenges.as_ref().is_some_and(|v| !v.is_empty())
                    {
                        status.reconsider.push(Cause::Claim(id.clone()));
                    }
                }
                for required in &c.requires {
                    if flagged.contains(&(e.event, required.as_str())) {
                        status.reconsider.push(Cause::Requires(required.clone()));
                    }
                }
                for b in &c.uses {
                    if b.relies && flagged.contains(&(b.proposal, b.check.as_str())) {
                        status.reconsider.push(Cause::Borrowed {
                            proposal: b.proposal,
                            check: b.check.clone(),
                        });
                    }
                }
                for target in std::iter::once(&e.event).chain(&status.reports) {
                    if disputed.contains(target) {
                        status.reconsider.push(Cause::Disputed(*target));
                    }
                }
                if let [only] = status.reports.as_slice() {
                    if let Action::Assess { state, .. } = self.entries[only].entry.action {
                        status.reported = Some(state);
                    }
                } else if status.reports.len() > 1 {
                    status.reconsider.push(Cause::MultipleReports);
                }
                if !status.reconsider.is_empty() || status.reported != Some(State::Observed) {
                    flagged.insert((e.event, c.id.as_str()));
                }
            }
        }
        Ok(())
    }
}
