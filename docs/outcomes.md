# What can the receiving team count on?

Two ways of upgrading clients A and B could both pass the final check in both directions. During the switch a lookup will run. In one proposal it runs on an upgraded client. In the other it runs on an older client that [does not record activity](activity.md#prepare-the-store). A local maintainer, a team that needs reciprocal visibility and an auditor checking the intervening lookup have different requirements.

Use `commonbasis reconcile` to compare those requirements with each proposal and with separate reports of what actually happened. A person, maintainer or planning tool can supply an outcome plan. The command reads a project and a plan. It makes no assignments or project events. [Activity capture](activity.md) can record the read.

## Compare proposals

[Verify the destination](cli.md#verify-a-project-destination) and select the project. Start with `commonbasis context --source src/return.rs --explain` or the receiving team's own file. Check pending findings and follow all pages at one full pin. Replace `PIN` in this example with that `at:PROJECT:REVISION:EVENT` value and save as `cutover.json`. The sources and judgments below are fictional.

```json
{
  "basis": "PIN",
  "source": "src/return.rs",
  "intent": "Keep shared lookups accountable during the upgrade.",
  "outcomes": [
    {"id":"store","change":"Local reads are recorded.","check":"Match one local read."},
    {"id":"forward","change":"A sees B's lookup.","requires":["store"],"check":"Compare B's digest on A."},
    {"id":"reverse","change":"B sees A's lookup.","requires":["store"],"check":"Compare A's digest on B."},
    {"id":"interval","change":"The intervening lookup is recorded.","check":"Match the caller log and captured attempt."}
  ],
  "uses": [
    {"consumer":"local","needs":["store"]},
    {"consumer":"both","needs":["forward","reverse"]},
    {"consumer":"audit","needs":["forward","reverse","interval"]}
  ],
  "proposals": [
    {"id":"upgraded","offers":["store","forward","reverse","interval"]},
    {"id":"rolling","offers":["store","forward","reverse"]}
  ],
  "results": [
    {"outcome":"store","state":"observed","by":"B","source":"logs/b","revision":"run-1","reason":"Local digest matched."},
    {"outcome":"forward","state":"observed","by":"A","source":"logs/a","revision":"run-2","reason":"B's digest matched."},
    {"outcome":"reverse","state":"deferred","by":"B","source":"issue/8","revision":"reply-3","reason":"Waiting for A's log."},
    {"outcome":"reverse","state":"observed","by":"B","source":"logs/b","revision":"run-4","reason":"A's digest matched.","replaces":3}
  ]
}
```

```sh
commonbasis reconcile cutover.json --results-through 0
```

Under `consumers.audit.missing_from`, only `rolling` omits `interval`. Neither proposal omits anything for `both`. Even so, at zero results **all outcomes are unproven**. An offer states what a proposal promises. It supplies no evidence of delivery.

- Each outcome describes a change under its own constraints and the check that would establish it. Use different IDs for different versions, scopes or transition conditions. Keep a later outcome broad while its design is open. You need not specify execution steps.
- A consumer needs all listed outcomes and their transitive `requires`. Shared prerequisites count once. An offer must name each outcome it covers, including any prerequisites. A promise to deliver the end state does not imply transition coverage.
- Supply at least one use and one proposal. Every outcome must serve some use. Use distinct IDs and acyclic prerequisites. Split large plans above 100,000 combinations of uses, proposals and outcomes. Each ID and consumer name in the plan is limited to 256 UTF-8 bytes. Across consumers, split a comparison above 100,000 prerequisite, claim mapping and reviewed link visits. Each full 256 bytes of an existing link target costs an extra visit. File and retained inputs have the [evidence size limit](cli.md#hand-off-evidence-before-review).

Already have a workstream? [Project the checks into a comparison](derivation.md) from the original proposal, its prerequisites and evidence for alternative ways of meeting the requirement.

## Check the plan against project knowledge

The plan's `basis` pins its assumptions. By default the return uses the latest project view. Use `--at PIN` to reproduce a specific return at or after the basis. Both must be full pins from the selected project. Keep the exact file version and destination too.

1. Inspect `other_source_claims`. These reviewed claims cite the exact `source` in their evidence at either pin and have no explicit mapping in the plan. Look at the passages under `records`. For new proposals add e.g. `"claims":["two-way"]` to the affected outcome if that claim existed at the basis. A path match alone does not establish a dependency.
2. Look for `suggested_checks`. For example, a mapped two-way commitment may have a reviewed `depends_on` link requiring the old store to stay available for rollback. If the receiving use omits it, the command suggests checking that prerequisite, names the affected consumers and carries the target's recorded next step. Read the link reason in the mapped record and check the cited revision. A mention alone generates no such suggestion.
3. Check each consumer's `reconsider` separately from `unproven`. The first flags a changed mapped claim, a direct dependency whose review differs from the cited revision, or an outstanding challenge to either. `records` gives the return readings. `original` preserves earlier readings where reviews differ or earlier challenges existed. Use [plan history](cli.md#return-to-one-plan) for intermediate decisions. Decide what still holds and whether a proposed outcome or check must change.

Only direct reviewed prerequisites of mapped claims are examined. Repeat the review for newly relevant work as needed. Stop when the next distinction cannot change the decision. An empty list cannot rule out an unlinked report, a missing assumption or work outside the supplied plan. The [two-store exercise](../tests/reconcile.py) includes an omitted rollback dependency and a historical mention.

## Return after execution

```sh
commonbasis reconcile cutover.json --at PIN --results-through 2
commonbasis reconcile cutover.json --at PIN --results-through 3
commonbasis reconcile cutover.json --at PIN
```

The result cutoff counts entries in the supplied order independently of the project event cutoff. At two entries there's no report for `reverse`. At three, B explicitly deferred it. At four, both directions have matching reports. The local result holds throughout. The auditor still needs evidence of the intervening call.

`latest` maps each reported outcome to its **one-based** position in `plan.results`. Append a replacement by naming the previous position for that outcome in `replaces`. Keep the actor, source, version and reason for each judgment. Use `observed` for a report that the scoped check succeeded, `contradicted` for contrary evidence, `deferred` for an explicit decision to wait and `unknown` for unresolved evidence. Only a latest `observed` report removes an ID from `unproven`. Check the originals before relying on the report. CommonBasis cannot authenticate these attributions or fetch those sources.

**Can both reports be true at once?** Suppose two clients each made a lookup during the switch. They returned identical bytes. Only one client recorded its call. Give the calls separate outcome IDs and name the one each consumer needs. Results belong to outcomes across the plan, regardless of which proposal offered them. Reserve `replaces` for revising a judgment about the same occurrence. Keep independent evidence and disagreements visible when explaining that revision.

Keep the returned `pin`, `results_through` and `prefix_sha256` together. The digest identifies the parsed plan including just that prefix. Compare it on replay. The count alone cannot detect edits. If the design or constraints change, preserve the old plan and reassess whether earlier results apply. A prefix of today's file cannot reconstruct yesterday's design.

## Share a plan through the existing inbox

With authorization, keep the ordinary [note and retry procedure](cli.md) and retain a versioned plan on the receiving file. Replace the example arguments with the trusted destination, original project UUID, a fresh request UUID and the plan's full basis.

```sh
commonbasis --project UUID --expect-destination FINGERPRINT note "Cutover proposal and return" --source src/return.rs --revision v1 --basis PIN --retain cutover.json --request REQUEST_UUID
```

A reader with only the file name can use the following commands on that project. Select the retained note from the context pages. Use the full pin returned **after** the note arrived.

```sh
commonbasis context --source src/return.rs
commonbasis reconcile --receipt RECEIPT --at RETURN_PIN
commonbasis view RECEIPT --at RETURN_PIN
```

Read the `thread` for challenges, corrections or withdrawals, including those about only part of a note. The command replays the exact retained plan even when withdrawn. Check the thread and other versions before adopting any conclusion. A new note can describe a revised proposal. Neither submitting nor replaying a plan accepts it. The receiving team decides what to rely on and when to proceed.
