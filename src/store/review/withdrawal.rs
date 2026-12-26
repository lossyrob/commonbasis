//! Start at the new event, even if the reader knows no claim IDs.
use super::{Account, EarlierInputs, Project, Reading, Receipt, Relation, Selections, Store};
use crate::store::Finding;
use crate::store::navigation::Route;
use anyhow::{Context, Result, bail, ensure};
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use uuid::Uuid;

pub struct WithdrawalRead {
    withdrawal: Receipt,
    report: Receipt,
    selected_at: BTreeMap<String, i64>,
    account: Account,
    earlier: BTreeMap<String, Vec<EarlierInputs>>,
    receipts: HashMap<Uuid, Receipt>,
}

#[derive(Serialize)]
pub struct WithdrawalTrace<'a> {
    pin: &'a str,
    withdrawal: &'a Receipt,
    report: &'a Receipt,
    open_challenges: BTreeSet<&'a str>,
    selected_at: &'a BTreeMap<String, i64>,
    distance: BTreeMap<&'a str, u8>,
    records: BTreeMap<&'a str, &'a Reading>,
    links: Vec<Route<'a>>,
    #[serde(skip_serializing_if = "BTreeMap::is_empty")]
    earlier_inputs: BTreeMap<&'a str, &'a [EarlierInputs]>,
    input_receipts: BTreeMap<Uuid, Origin<'a>>,
    boundary: BTreeSet<&'a str>,
    scope: &'static str,
}

// The map key identifies the receipt at this pin. Leave build and retry
// details in reports, while keeping the finding and its attribution here.
#[derive(Serialize)]
struct Origin<'a> {
    event: i64,
    actor: &'a str,
    run: &'a str,
    finding: &'a Finding,
}

impl Store {
    pub async fn withdrawal_read(
        &mut self,
        project: &Project,
        id: Uuid,
        through: i64,
    ) -> Result<WithdrawalRead> {
        let withdrawal = self.receipt(project, id).await?;
        ensure!(
            withdrawal.event <= through && through <= project.last_event,
            "withdrawal not available at this pin"
        );
        let Some(Relation::Withdraws(target)) = withdrawal.finding.relation else {
            bail!("expected the receipt of a withdrawal");
        };
        let report = self.receipt(project, target).await?;
        ensure!(report.event < withdrawal.event, "invalid withdrawal target");
        let mut selections = Selections::from([(withdrawal.receipt.clone(), BTreeMap::new())]);
        let mut earlier = BTreeMap::new();
        let (account, receipts) = self
            .account_tracking(project, through, true, &mut selections, Some(&mut earlier))
            .await?;
        Ok(WithdrawalRead {
            selected_at: selections
                .remove(&withdrawal.receipt)
                .context("missing withdrawal selection history")?,
            withdrawal,
            report,
            account,
            earlier,
            receipts,
        })
    }
}

impl WithdrawalRead {
    pub fn trace(&self) -> Result<WithdrawalTrace<'_>> {
        // Use the same claim-specific excerpt and reply rules as reports.
        // A claim that evaluated the withdrawal may no longer show it as open.
        let claims = &self.account.claims;
        let open_challenges: BTreeSet<_> = claims
            .iter()
            .filter_map(|(id, record)| {
                record
                    .challenges
                    .as_ref()?
                    .iter()
                    .any(|r| r.receipt == self.withdrawal.receipt)
                    .then_some(id.as_str())
            })
            .collect();
        let mut distance: BTreeMap<_, _> = open_challenges
            .iter()
            .copied()
            .chain(self.selected_at.keys().map(String::as_str))
            .map(|id| (id, 0))
            .collect();

        // One step to the requirement, another to its other proofs and users.
        // Follow both directions, retaining the recorded direction on output.
        for depth in 0..2 {
            for (from, claim) in claims {
                for link in &claim.change.claim.links {
                    let (a, b) = (from.as_str(), link.target.as_str());
                    if distance.get(a) == Some(&depth) {
                        distance.entry(b).or_insert(depth + 1);
                    }
                    if distance.get(b) == Some(&depth) {
                        distance.entry(a).or_insert(depth + 1);
                    }
                }
            }
        }

        let mut links = Vec::new();
        let mut boundary = BTreeSet::new();
        for (from, claim) in claims {
            for link in &claim.change.claim.links {
                let (a, b) = (from.as_str(), link.target.as_str());
                match (distance.contains_key(a), distance.contains_key(b)) {
                    (true, true) => {
                        let target = claims.get(b).context("missing link target at this pin")?;
                        links.push(Route::new(a, link, target));
                    }
                    (true, false) => {
                        boundary.insert(a);
                    }
                    (false, true) => {
                        boundary.insert(b);
                    }
                    (false, false) => {}
                }
            }
        }
        let mut input_receipts = BTreeMap::new();
        let mut earlier_inputs = BTreeMap::new();
        let mut records = BTreeMap::new();
        for &id in distance.keys() {
            let record = claims.get(id).context("missing claim at this pin")?;
            let past = self.earlier.get(id).map(Vec::as_slice).unwrap_or_default();
            if !past.is_empty() {
                earlier_inputs.insert(id, past);
            }
            for input in record
                .change
                .inputs
                .iter()
                .chain(past.iter().flat_map(|r| &r.inputs))
            {
                let receipt = self
                    .receipts
                    .get(&input.receipt)
                    .context("missing input at this pin")?;
                input_receipts.insert(
                    input.receipt,
                    Origin {
                        event: receipt.event,
                        actor: &receipt.actor,
                        run: &receipt.run,
                        finding: &receipt.finding,
                    },
                );
            }
            records.insert(id, record);
        }
        Ok(WithdrawalTrace {
            pin: &self.account.pin,
            withdrawal: &self.withdrawal,
            report: &self.report,
            open_challenges,
            selected_at: &self.selected_at,
            distance,
            records,
            links,
            earlier_inputs,
            input_receipts,
            boundary,
            scope: "Two current links in either direction from claims challenged by or selecting this withdrawal. Trace boundary claims at this pin for more. Check cited revisions and original runs. Missing links can hide work. Distinct receipts do not establish independent proof.",
        })
    }
}
