//! Compare proposed coverage and attributed results for each use of an outcome.
//! The input is a plan, never a reviewed change or a scheduling instruction.
use super::navigation::{LinkKind, Search};
use super::review::{Account, Reading};
use super::{Project, Relation, Store, evidence};
use anyhow::{Context, Result, ensure};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};
use uuid::Uuid;

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Plan {
    basis: String,
    source: String,
    intent: String,
    outcomes: Vec<Outcome>,
    uses: Vec<Use>,
    proposals: Vec<Proposal>,
    #[serde(default)]
    results: Vec<Finding>,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Outcome {
    id: String,
    change: String,
    check: String,
    #[serde(default)]
    requires: Vec<String>,
    #[serde(default)]
    claims: Vec<String>,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Use {
    consumer: String,
    needs: Vec<String>,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Proposal {
    id: String,
    offers: Vec<String>,
}

#[derive(Deserialize, Serialize, PartialEq)]
#[serde(rename_all = "snake_case")]
enum State {
    Observed,
    Deferred,
    Contradicted,
    Unknown,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Finding {
    outcome: String,
    state: State,
    by: String,
    source: String,
    revision: String,
    reason: String,
    #[serde(default)]
    replaces: Option<usize>,
}

#[derive(Serialize)]
pub struct Reconciliation {
    pin: String,
    results_through: usize,
    prefix_sha256: String,
    plan: Plan,
    receipt: Option<Uuid>,
    thread: Vec<ThreadEntry>,
    suggested_checks: BTreeMap<String, Check>,
    records: BTreeMap<String, Reading>,
    original: BTreeMap<String, Reading>,
    other_source_claims: BTreeSet<String>,
    consumers: BTreeMap<String, Comparison>,
    scope: &'static str,
}

#[derive(Serialize)]
struct ThreadEntry {
    receipt: String,
    event: i64,
    relation: Option<Relation>,
    partial: bool,
}

// Offer a check once, with the reason and the consumers who may need it.
// The owner still decides whether it applies or is already covered.
#[derive(Serialize)]
struct Check {
    revision: i64,
    question: String,
    recorded_next: String,
    consumers: BTreeSet<String>,
}

#[derive(Serialize, Default)]
struct Comparison {
    // All needs are conjunctive. A shared prerequisite appears once per consumer.
    needs: BTreeSet<String>,
    missing_from: BTreeMap<String, BTreeSet<String>>,
    // One-based positions in the supplied result history, never project events.
    latest: BTreeMap<String, usize>,
    unproven: BTreeSet<String>,
    reconsider: BTreeSet<String>,
    unmapped_dependencies: BTreeSet<String>,
}

fn present(value: &str) -> Result<()> {
    ensure!(!value.trim().is_empty(), "blank plan field");
    Ok(())
}

fn unique<'a>(values: impl IntoIterator<Item = &'a String>) -> Result<BTreeSet<&'a str>> {
    let mut seen = BTreeSet::new();
    for value in values {
        present(value)?;
        ensure!(
            value.len() <= 256,
            "plan IDs and consumer names must fit in 256 bytes"
        );
        ensure!(seen.insert(value.as_str()), "duplicate plan entry: {value}");
    }
    Ok(seen)
}

impl Plan {
    fn validate(&self) -> Result<BTreeMap<&str, usize>> {
        present(&self.source)?;
        present(&self.intent)?;
        let ids = unique(self.outcomes.iter().map(|o| &o.id))?;
        let check = |values: &[String]| -> Result<()> {
            for id in unique(values)? {
                ensure!(ids.contains(id), "unknown outcome: {id}");
            }
            Ok(())
        };
        ensure!(
            !self.uses.is_empty() && !self.proposals.is_empty(),
            "supply uses and proposals"
        );
        unique(self.uses.iter().map(|u| &u.consumer))?;
        unique(self.proposals.iter().map(|p| &p.id))?;
        // A small retained file can expand to a large cross-product. Reject
        // oversized comparisons before copying outcome IDs for every option.
        let cells = ids
            .len()
            .saturating_mul(self.uses.len())
            .saturating_mul(self.proposals.len());
        ensure!(cells <= 100_000, "split this comparison into smaller plans");
        for u in &self.uses {
            ensure!(!u.needs.is_empty(), "empty consumer needs");
            check(&u.needs)?;
        }
        for p in &self.proposals {
            check(&p.offers)?;
        }
        for o in &self.outcomes {
            present(&o.change)?;
            present(&o.check)?;
            unique(&o.claims)?;
            check(&o.requires)?;
        }
        let mut latest = BTreeMap::new();
        for (index, result) in self.results.iter().enumerate() {
            ensure!(
                ids.contains(result.outcome.as_str()),
                "unknown result outcome"
            );
            for value in [&result.by, &result.source, &result.revision, &result.reason] {
                present(value)?;
            }
            let prior = latest.insert(result.outcome.as_str(), index + 1);
            ensure!(
                result.replaces == prior,
                "result {} must explicitly replace its own preceding result, if any",
                index + 1
            );
        }
        Ok(latest)
    }

    // Require an acyclic set of prerequisites, independent of declaration order.
    fn index(&self) -> Result<BTreeMap<&str, &Outcome>> {
        let mut remaining = BTreeMap::new();
        let mut successors = BTreeMap::<&str, Vec<&str>>::new();
        let mut roots = Vec::new();
        for o in &self.outcomes {
            remaining.insert(o.id.as_str(), o.requires.len());
            if o.requires.is_empty() {
                roots.push(o.id.as_str());
            }
            for dependency in &o.requires {
                successors.entry(dependency).or_default().push(&o.id);
            }
        }
        while let Some(id) = roots.pop() {
            remaining.remove(id);
            for next in successors.remove(id).unwrap_or_default() {
                let count = remaining.get_mut(next).context("invalid dependency")?;
                *count -= 1;
                if *count == 0 {
                    roots.push(next);
                }
            }
        }
        ensure!(remaining.is_empty(), "cyclic prerequisites");
        Ok(self.outcomes.iter().map(|o| (o.id.as_str(), o)).collect())
    }
}

impl Plan {
    fn compare(
        &self,
        original: &Account,
        current: &Account,
    ) -> Result<BTreeMap<String, Comparison>> {
        let latest = self.validate()?;
        let outcomes = self.index()?;
        let mut consumers = BTreeMap::new();
        // A single shared outcome can reach many claims, each with many
        // dependencies. Count visits before expanding the per-consumer sets.
        // Existing project IDs can be longer than the plan's bounded labels.
        let mut remaining = 100_000usize;
        let mut visit = |units| -> Result<()> {
            remaining = remaining
                .checked_sub(units)
                .context("split this comparison into fewer dependency references")?;
            Ok(())
        };
        let mut used = BTreeSet::new();
        for u in &self.uses {
            let mut comparison = Comparison::default();
            let mut mapped = BTreeSet::new();
            let mut pending = u.needs.iter().collect::<Vec<_>>();
            while let Some(id) = pending.pop() {
                if !comparison.needs.insert(id.clone()) {
                    continue;
                }
                used.insert(id);
                let outcome = outcomes[id.as_str()];
                visit(outcome.requires.len() + outcome.claims.len())?;
                pending.extend(&outcome.requires);
                mapped.extend(&outcome.claims);

                if let Some(&n) = latest.get(id.as_str()) {
                    comparison.latest.insert(id.clone(), n);
                    if self.results[n - 1].state == State::Observed {
                        continue;
                    }
                }
                comparison.unproven.insert(id.clone());
            }
            for p in &self.proposals {
                let mut missing = comparison.needs.clone();
                for offer in &p.offers {
                    missing.remove(offer);
                }
                comparison.missing_from.insert(p.id.clone(), missing);
            }
            for &claim in &mapped {
                let then = original
                    .claims
                    .get(claim)
                    .with_context(|| format!("unknown claim at proposal basis: {claim}"))?;
                let now = current
                    .claims
                    .get(claim)
                    .context("missing claim at return")?;
                if then.last_reviewed != now.last_reviewed || challenged(now) {
                    comparison.reconsider.insert(claim.clone());
                }
                // A reviewed dependency can reveal work missing from every option.
                // A mention is not a prerequisite. Never assign or discharge work here.
                for link in &now.change.claim.links {
                    visit(1 + link.target.len() / 256)?;
                    if link.kind != LinkKind::DependsOn {
                        continue;
                    }
                    let target = current
                        .claims
                        .get(&link.target)
                        .context("missing dependency")?;
                    if !mapped.contains(&link.target) {
                        comparison.unmapped_dependencies.insert(link.target.clone());
                    }
                    if target.last_reviewed != link.revision || challenged(target) {
                        comparison.reconsider.insert(link.target.clone());
                    }
                }
            }
            consumers.insert(u.consumer.clone(), comparison);
        }
        ensure!(
            used.len() == outcomes.len(),
            "outcome outside all declared uses"
        );
        Ok(consumers)
    }
}

fn challenged(reading: &Reading) -> bool {
    reading.challenges.as_ref().is_some_and(|v| !v.is_empty())
}

pub enum Input<'a> {
    File(&'a std::path::Path),
    Receipt(Uuid),
}

impl Store {
    pub async fn reconcile(
        &mut self,
        project: &Project,
        input: Input<'_>,
        through: i64,
        results_through: Option<usize>,
    ) -> Result<Reconciliation> {
        let (bytes, receipt) = match input {
            Input::File(path) => (evidence::read_bytes(path)?, None),
            Input::Receipt(id) => (self.evidence(project, id, through, None).await?.1, Some(id)),
        };
        let mut plan: Plan = serde_json::from_slice(&bytes).context("invalid outcome plan")?;
        let count = results_through.unwrap_or(plan.results.len());
        ensure!(
            count <= plan.results.len(),
            "result cutoff beyond supplied history"
        );
        plan.results.truncate(count);
        let basis = self.cutoff(project, &plan.basis, false).await?;
        ensure!(basis <= through, "proposal basis is later than return pin");

        // Retaining a proposal makes its exact bytes portable. Show replies,
        // including corrections or withdrawals, even after review.
        let mut thread = Vec::new();
        let mut current = if let Some(id) = receipt {
            let view = self.view(project, Some(id), 0, through, 1).await?;
            for group in view.threads {
                for r in std::iter::once(group.original).chain(group.replies) {
                    if r.receipt == id.to_string() {
                        ensure!(r.event > basis, "proposal basis must precede receipt");
                    }
                    thread.push(ThreadEntry {
                        receipt: r.receipt,
                        event: r.event,
                        relation: r.finding.relation,
                        partial: r.finding.part.is_some(),
                    });
                }
            }
            view.account
        } else {
            self.account(project, through, true).await?
        };
        // Read both dimensions at fixed cutoffs, even if another writer advances the project.
        let mut original = self.account(project, basis, true).await?;
        let consumers = plan.compare(&original, &current)?;
        let mut wanted: BTreeSet<_> = plan
            .outcomes
            .iter()
            .flat_map(|o| o.claims.iter().cloned())
            .collect();
        let mut other_source_claims = BTreeSet::new();
        for account in [&original, &current] {
            for id in account.find(Search::Source(&plan.source))? {
                if !wanted.contains(id) {
                    other_source_claims.insert(id.to_owned());
                }
            }
        }
        wanted.extend(other_source_claims.iter().cloned());
        let mut suggested_checks = BTreeMap::new();
        for (consumer, comparison) in &consumers {
            for id in &comparison.unmapped_dependencies {
                wanted.insert(id.clone());
                let target = &current.claims[id];
                let check = suggested_checks.entry(id.clone()).or_insert_with(|| Check {
                    revision: target.last_reviewed,
                    question: format!(
                        "Does this prerequisite apply here, and what covers it? {}",
                        target.change.claim.text
                    ),
                    recorded_next: target.change.next.clone(),
                    consumers: BTreeSet::new(),
                });
                check.consumers.insert(consumer.clone());
            }
        }
        current.claims.retain(|id, _| wanted.contains(id));
        original.claims.retain(|id, before| {
            wanted.contains(id)
                && current.claims.get(id).is_none_or(|now| {
                    now.last_reviewed != before.last_reviewed || challenged(before)
                })
        });
        Ok(Reconciliation {
            pin: current.pin,
            results_through: count,
            prefix_sha256: evidence::digest(&serde_json::to_vec(&plan)?),
            plan,
            receipt,
            thread,
            suggested_checks,
            consumers,
            records: current.claims,
            original: original.claims,
            other_source_claims,
            scope: "Declared prerequisites, direct reviewed dependencies and exact reviewed source matches. Results are attributed reports. Check sources, thread replies and pending work. Missing evidence leaves a gap. No selection, acceptance or readiness decision.",
        })
    }
}
