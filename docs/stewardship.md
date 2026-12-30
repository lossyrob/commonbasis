# Review one disputed premise for one use

Two teams cite the same recovery drill. One log places a policy read before the first recorded isolation check. Was the wall late, or was its monitor slow to report? A specialist can leave that distinction during investigation. A reviewer can choose a treatment for one team's citation. The other team still has an open question. Only a [checked comparison](application.md) can establish what follows under that treatment.

Keep using the [sentence path](participation.md) for quick feedback. Go further if the distinction could change who owes work, which source qualifies, or what to check next. Stop when more detail changes none of these. Leave the competing reading and a useful check when the source runs out. An investigation may end without a write.

## Recover the original and add one difference

Use the [packed host](participation.md#configure-once) and the same project, destination and disclosure checks as [ordinary upkeep](upkeep.md). The host fixes the role and grants. All paths, commands, credentials, authorizations and private journals stay with the host. The caller supplies one JSON object. The catalog can work without a private view, a saved reading or any SQL permission.

1. With `read`, send `{"op":"trace","clue":"startup"}`. You can also use an exact subject, execution tuple, source, receipt, condition or registered use. Inspect the reasons in `matched`, exact passage and revision, replies and earlier reviews. A second team can follow a proposed alias or an execution under a different subject after the review queue empties. Check that it is the right execution. A matching name alone establishes no equivalence.
2. Open the original independently. With its interpretation receipt and the full returned pin, draft a refinement. The example uses placeholders for both.

```json
{"op":"extend","at":"PIN","receipt":"INTERPRETATION_UUID","changes":{"proposition":"The wall activated after startup."},"aliases":["wall"]}
```

3. Read the draft's inherited fields. Supply a new check, grounds, scope or rival only where needed. To state a competing interpretation without a successor edge, include `"kind":"interpretation"` in `changes`. To start from authorized material outside the catalog, supply `original` instead of `receipt` with source, revision, passage, subjects and optionally execution and conditions, and use `changes: {"kind":"observation"}`. Link an interpretation to the resulting original separately. Keep restricted material at its source.
4. With separate instruction and the `contribute` grant, send the same request and the draft's `confirm` token. The host requires confirmation of changed source, revision, passage or execution. A changed pin requires a fresh check. Exact repeats already visible at the pin return `already_present`. Concurrent distinct submissions remain separate. On interruption, reconcile the original [contribution request](upkeep.md) before submitting again.

No verification, approval or reliance travels with inherited fields. The standard version 1 records keep each receipt available for later review. Use `trace` with `at` to reopen the historical catalog or `before` to check an interval. The `causes` list distinguishes a particular evidence fork from a split assignment, structured objection, adverse native reply, missing reference and incomplete search. The original `discover` and `consider` still preserve the disagreement.

An execution search includes its exact digest as a whitespace-delimited word in an ordinary note, or as its whole source or source revision. Treat a plain match as a lead for review. A prior client or its nonempty catalog index cannot establish coverage for this search. Use the current client and have an authorized maintainer run `rebuild-catalog` for that project if needed. A later rebuild by the older client requires this check again. Ordinary word searches remain available.

## Set the host policy

The standing check compares the release head with the cutoff before returning an effective ruling. A changed head makes an explicit earlier reading historical and blocks an implicit current reading. Logging a delivery checks the grant and account again and binds that actor to the journal and native submission.

The trusted host supplies `--stewardship-config FILE` for standing, review, priority and return. For a write or recovery, add `--journal PRIVATE_DIRECTORY --reporter LABEL`. A separate private outbox per grant prevents unrelated recovery. An example policy follows. The host replaces every placeholder from independently verified settings, registrations and mandates. A project record or a matching account name cannot supply that authority.

```json
{
  "project": "PROJECT_UUID", "destination": "VERIFIED_DESTINATION", "generation": "original",
  "actor": "AUTHORIZED_CALLING_ACCOUNT", "audience": "team",
  "uses": {
    "waiver": {
      "registration": "OPPORTUNITY_UUID", "audience": "team",
      "binding": {
        "source": "checklist/waiver", "revision": "v1", "owner": "owner-waiver",
        "authority": "waiver owners", "route": "queue/waiver"
      },
      "executions": [{"issuer":"ci","project":"recovery","run":"west","attempt":"1"}],
      "mandates": [{
        "id": "owners@r1", "reviewer": "AUTHORIZED_REVIEWER",
        "obligation": "first", "premise": "isolation", "anchor": "INTERPRETATION_UUID",
        "until": "2027-01-07T12:00:00Z"
      }]
    }
  }
}
```

Register the [opportunity](upkeep.md) first. Use its exact UUID, current artifact and routing details. Verify the owner, deadline and audience independently. For scoped review include the interpretation receipt in the registration's `refs` and the premise in `conditions`. The optional trusted `executions` list extends the search even after zero matches. Without an applicable review mandate use an empty list. Use a new generation after a restore or history break. A new grant must name a replacement registration, even for a deadline-only amendment. Competing owner histories block the handoff. Keep both accounts and verify a fresh assignment under a distinct use if that conflict cannot be resolved.

The mandate's optional `definition` is the approved [calculation and treatment digest](application.md) for a checked application. Omitting it permits catalog review alone. Review authority, access to the original, ability to apply a premise and the right to contact the owner are separate. Ensure permission to disclose the reviewed scope, references, names, digests, accounts, grounds and original passages to everyone who can read this project.

## Preview, approve and recover

Use `maintain` for a single registered use. In this example two refinements have the same prior interpretation. The preview must enumerate every direct successor and accept exactly the proposed one.

```json
{
  "op":"rule","use":"waiver","obligation":"first","premise":"isolation",
  "anchor":"INTERPRETATION_UUID","proposal":"LATE_UUID",
  "branches":{"LATE_UUID":"accept","EARLY_UUID":"reject"},
  "grounds":"Clock audit places activation after the first read.",
  "unknown":"The other waiver is still open.",
  "next":"Reopen on contrary timing evidence.",
  "until":"2027-01-06T12:00:00Z"
}
```

Inspect `records`, `causes`, `prior` and `change` against the independent source. The reviewer must verify the grounds, coverage and exclusions. Follow the original observation links, execution, conditions, references in both directions and all native replies. Another fork, a changed assignment, missing mandate, unresolved objection, later branch refinement or incomplete coverage prevents publication. The dedicated claim incorporates the proposal only. Other accounts retain their review status. It stores versioned terms in `holds` and cites the original passages.

To approve a current preview, send `{"op":"rule", ...preview.request, "approve":preview.digest}`, substituting all fields from the returned request exactly. The host checks again, journals a unique request, then requires the expected actor and full preapproval pin inside the native publication path. The event and revision comparison occurs in the write transaction. Even an unrelated new event requires a fresh preview and explicit approval. One invocation attempts one publication. An earlier client rejects the new flags. There is no unguarded retry.

If the outcome is unknown, send `{"op":"recover-rule","request":"REQUEST_UUID"}` through the same maintainer grant and journal. This read checks the original actor, request, destination, candidate, digest, event and revision against native history even after further arrivals. A pinned absence while dispatch may still be in flight remains unknown. Once the cutoff has advanced, `not_published` means that exact approval can no longer land at its required event. Review any conflict and preserve the outbox. Never guess from matching words.

For withdrawal preview the same treatment with `"action":"withdraw"`, give grounds for withdrawal and approve separately. A contrary arrival can already disable application. Where the current fork can no longer be reviewed cleanly, keep the use blocked, remove the mandate and resolve the outstanding evidence before attempting further review.

## Recheck and return

- With `read`, `maintain` or the matching `use` grant, send `standing` with the four selector fields `use`, `obligation`, `premise`, `anchor`. Optionally require a particular native revision with `review`. A supplied `at` checks the latest claim at that cutoff against the current external grant and clock. Historical effectiveness cannot authorize an action now. Inspect `reasons` for suspension. Unrecognized replacement, changed binding, contrary evidence, withdrawal, expiry or failed validation can never revive an older approval.
- With `maintain`, send `{"op":"agenda","subjects":["waiver"]}` or a list of `uses` instead. The default ordering prioritizes contested obligations, reported reliance, due returns, distinct blocked dependencies and recurrence. Expired uses sort last. The host can reorder these with a top-level `order` permutation of `contested`, `reliance`, `due`, `blocked`, `recurrence`. Optional per-use `blocked` and `recurrence` maps link each distinct volunteered signal to its source. Inspect gaps, missing signals, prior deliveries and actual owner reports before choosing work.
- With `use --use-id waiver`, send `{"op":"return-use","use":"waiver","current":BINDING}` using the actual binding object above. To select a disposition add `selection` containing the four selector fields and `review`. To request both checked readings also supply the authorized application `name` and view configuration. No supplied proof is accepted. Without that calculation the catalog reports leads and standing only. A return reports changed evidence, meaning, access, coverage, recipient and disposition separately. Check the new audience and handoff after an owner move even if the evidence stayed fixed.
- Inspect the original sources and current owner artifact, then verify the deadline, approval and destination again before any separately authorized action. No automatic contact occurs. Honor `hold` and reconcile any late or failed attempt. Preserve failed attempts separately as pending notes. After actual delivery only, repeat the same selection and binding with `op: log-return`, the returned `previous` and `draft`, a `message` giving `survives`, `uncertainty`, `check`, and a `report` with `date`, `authority`, `source`, `revision`, `passage`. Record [response, observed effect and closure](upkeep.md) separately. A quiet reread suppresses the same handoff even if the wording changes.

## Limits and checks

Search covers declared keys and reachable records. A hidden malformed declaration without usable keys, an undeclared use, another term or evidence outside the project may be absent. Check the originals. The native catalog requires at most 512 unindexed events. Traversal allows eight rounds, 512 receipts and 512 keys per round. Split a large agenda into groups of at most 16 uses or subjects. Standing and handoff checks allow up to 4,096 intervening events. A larger interval needs explicit source review and a renewed basis for comparison. The private proof reader independently checks its own evidence and gaps. Never conclude that no work is due from an empty search or incomplete comparison.

The [controlled driver](../tests/stewardship_run.py) uses disposable stores and two trusted executables. Supply the earlier reader from the same revision as the old client. It compares equivalent discovery and drafting, checks stale approvals, lost replies and old writers, and exercises a moved decision. The [combined exercise](../tests/application_case.py) checks application, withdrawal and restore. The owner reports are simulated.

```sh
python3 -B -m unittest test_stewardship test_upkeep
python3 -B tests/stewardship_run.py "$older" "$client" --older-reader "$previous/basis.py" --scale
python3 -B tests/stewardship_run.py "$older" "$client" --older-reader "$previous/basis.py" --scale --postgres
```
