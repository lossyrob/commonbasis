# What can the next agent learn without the original investigator?

Simplex v0 engineering proposal for [issue #80](https://github.com/lossyrob/simplex/issues/80) and [Discussion #79](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20522693). The commands below specify the first build. They are not available yet.

> All three checks passed, but the command reused yesterday's executable.

An agent should be able to leave that sentence and go offline. It need not know which promise the result supports, whether someone else noticed, or even where to find the report again. Another agent should be able to find the lead, check it and narrow the conclusion. A third should be able to explain both readings without a transcript.

PostgreSQL holds the one reviewed head for a running project. Git identifies upstream code, fixtures and cited source revisions. Correcting an interpretation requires no Git change. An exported snapshot cannot advance the head.

**Give participating agents permission to contribute, not permission to rewrite the reviewed account.** Keep two histories in one PostgreSQL project: what arrived and what a maintainer has accepted. An inbox is a query over the first history. Reading a note never removes it. A busy inbox does not invalidate a reviewed result, and an empty one does not prove the plan is complete.

## Start with one project reference

Ship one Rust binary. `simplex skill` prints its embedded agent guide offline, including how to pin, inspect original evidence, contribute, retry and distinguish a proposal from a decision. As in [Telex](https://github.com/lossyrob/telex/blob/c5f65eafd62f15bd84dc158f77c10b42b6281514/README.md), users can replace the binary without distributing a separate set of instructions. No messaging service, checkout, Python installation or running investigator is required.

Give each already authorized participant the same non-secret reference, for example `simplex://db.example.org/lab/kafka` (PostgreSQL host, database, project key). The CLI accepts `--project` or `SIMPLEX_PROJECT`, verifies the server over TLS and uses the participant's own credentials. Resolve the key to a stable project UUID. Check that UUID on every pin, cursor and write. A reference does not grant access.

| Project permission | What it permits |
| --- | --- |
| Read | Inspect reviewed revisions, their grounds and retained evidence. See pending counts, not raw submissions. |
| Contribute | Also submit findings and proposals, inspect this principal's receipts and withdraw its pending proposals. |
| Contribute + `read_pending` | An explicit project grant to inspect other participants' pending and needs-source submissions. No disposition, withdrawal of others' proposals or publication. |
| Maintain | Inspect all incoming material, record dispositions and publish reviewed revisions. This does not delegate a product or risk decision. |

**Authority follows the authenticated database principal.** Two sessions using one login share all its powers, including access to each other's receipts and, for a maintainer login, publication. A run ID records claimed provenance, not isolation or independent corroboration. Use distinct principals when powers must differ. Grant only scoped operations, not table writes. Keep migration privileges separate. Entra is optional.

`read_pending` is off by default. It exposes the project's whole unresolved inbox to that peer, not just one topic. Leave it off if those notes cannot be shared together. Check current permission and receipt visibility on every operation, including links, event history and cursor reuse. An old cutoff cannot restore access after revocation or closure.

## Leave a finding before finding a target

These examples use the configured project. Short IDs stand for returned identifiers. The first command is enough. In this synthetic example the project tracks which binary ran but has **no record about concurrent runs**.

```sh
simplex note "Two demo jobs wrote to the same output file."
simplex note "The comparison used the cached binary." --source run.log --revision build-8
simplex note "The comparison used the cached binary." --source trace.log --revision build-8
simplex note "The cache was warm only on the reuse branch." --corrects F2
simplex note "One run also lost its report."
simplex propose --base R0 --target execution --because F2 "Limit this result to the executable actually run."
```

Follow the [one-sentence protocol](agent-protocol.md#leave-a-note) and [sample receipts](../../experiments/alignment/contributions.ndjson). Only the text is required for a note. Source, revision, target and the pin the contributor used are optional. A location is a lead, not an upload. Never fetch a supplied URL, execute text or read a local file implicitly. A missing source or unknown target stays visible as unresolved. A formal proposal needs a known base, target, proposed wording and grounds. A stale base is useful context, not permission to apply the edit.

```json
{"format":1,"project":"J1","receipt":"F1","event":41,"actor":"agent-a","request":"K1","state":"pending","target":null,"source":null}
```

The CLI generates a request UUID before sending, exposes it on stderr before the first attempt and reuses it on retry. Automation can supply `--request`. Return a receipt only after commit. After an uncertain response use `receipt --request K1` or repeat the identical command with that key. Same principal, project, operation, key and canonical input return the original result, even after review. Exclude transport details, generated times and run IDs from the input digest. Reusing the key with changed input fails with `request_conflict`. A new key means a new report, even for identical text. Do not deduplicate by sentence or discard a second source.

A correction gets its own receipt with a `corrects` link, even after the original was reviewed. It does not silently replace the earlier evidence. Keep conflicting accounts. As with c02 and c03, one investigation can cite both reports; the maintainer explains whether they corroborate one another or repeat the same source.

## Start without a search term

The embedded guide starts with `simplex pin`. After the five notes and proposal above, it returns the reviewed head and a separate inbox event cutoff in one read:

```json
{"format":1,"project":"J1","revision":"R0","parent":null,"through":46,"pending":6,"needs_source":0}
```

Use the returned revision for both lists. Neither requires a project word or record ID.

```sh
simplex browse --at R0
simplex gaps --at R0
```

`browse` enumerates all reviewed records by kind and stable ID, including disconnected entries. Show intent, conditions, decisions and work first. Each row carries the recorded label, scope, last review and evidence cutoff. `gaps` lists open questions, missing evidence or work links and checks due again, with affected IDs and recorded reasons. For example, one row from each list:

```jsonl
{"id":"demo","kind":"work","label":"Compare topic changes","scope":"Offline demo only","reviewed":"R0","evidence_through":"build-8"}
{"id":"demo","reason":"open_check","question":"Which executable ran?","via":"execution"}
```

Follow `links execution --direction both --at R0` to the consumer `demo` and report `E7`, then `passage E7 --at R0` to the captured text, revision, selector and digest. Compare reviewed inputs only with observations available at R0. Flag changed inputs for [recheck](probes.md); report unknown coverage explicitly. A cutoff is not a live freshness check. An empty list says nothing about unrecorded obligations.

Return versioned JSON with project, pin, ordered rows and next cursor or null. Bind pagination to the revision and filters. Errors are structured and exit nonzero. `search` matches text and locators. `links` returns typed edges and grounds, not inferred consequences. Keep mentions separate from dependencies. **Delivery is not evaluation.** Return observations separately from passages. Only an attributed check naming the question, inputs, outcome and limits records what was evaluated.

## Check a lead while the maintainer is offline

An authorized peer lists unresolved notes oldest first, sees F1 with no target and checks a different source. No reviewer needs to assign the work.

```sh
simplex inbox --state pending,needs-source --through 46
simplex note "Both jobs name out.txt; I cannot tell if they overlapped." --source jobs.conf --revision build-8 --corroborates F1
```

The second command returns F6 at event 47. `corroborates` is the peer's claim, not a verdict. Validate access to F1, keep both receipts pending and leave R0 alone. A maintainer can find F6 by scanning again or via `events --after 46`. `receipt F1` shows permitted related receipts and disposition. Bind inbox pages to filters, cutoff and last sort key; never advance another agent's cursor.

## Reconcile without losing the disagreement

The maintainer follows the source, looks beyond known links and checks the affected decision. A maintainer can create a new condition from an unlinked finding, attach it to existing work or leave it unresolved. The database checks structure and authority, not relevance.

```sh
simplex review F5 --event 45 --base R0 --outcome needs-source --reason "Which run lost the report?"
simplex review F1 F2 F3 F4 P1 F6 --base R0 --change change.json --preview
simplex publish --expect R0 --change change.json --digest D1
simplex changes R0 R1
simplex history execution --at R1
```

The change file carries one transaction, not a maintained project file. Preview checks the selected receipts and their last event IDs, shows the before and after records, removed links and affected consumers, and returns a digest of the exact candidate. Supply that candidate to publish, by file or stdin. This shortened example uses a synthetic version of the [Kafka failure](../iterations/77-instance.md#a-real-failure-in-the-simulated-change):

```json
{
  "base":"R0",
  "receipts":[["F1",41],["F2",42],["F3",43],["F4",44],["P1",46],["F6",47]],
  "grounds":["E7","E8","E9"],
  "reason":"The warm run used the old binary. Rebuilding exposed an extra removal. Two jobs also name the same output.",
  "holds":"Three comparisons ran against the old executable.",
  "unknown":"Whether the jobs overlapped or overwrote a result.",
  "next":"Rebuild before relying on the demo. Compare overlapping runs with isolated outputs.",
  "put":[
    {"id":"execution","kind":"assessment","text":"The warm run did not verify this source."},
    {"id":"isolation","kind":"condition","text":"Each demo reads its own output.","status":"open"}
  ],
  "add":[["execution","qualified-by","E8"],["isolation","motivated-by","E9"],["demo","requires","isolation"]],
  "remove":[]
}
```

E7 is the passing report. E8 checks the executable independently. F4 limits F2 to the reuse branch; do not carry the warning to the rebuild control. P1 narrows the R0 assessment that the run verified this source. The maintainer follows F6 to the configuration passage E9. It supports a shared path, **not** F1's claim that both jobs wrote there. Open `isolation` and leave F5 unresolved. A candidate can add sources with explicit bytes and locators; a reference alone cannot close a missing-evidence check. Separate APPEND work continues.

`put` replaces a record body or creates a new ID. `add` and `remove` change only named edges. Unmentioned records and links carry forward. Store the reviewed explanation with the change, including which receipts each conclusion relies on and reasons for excluding competing evidence. The reviewer selects what enters the readable account; do not copy raw notes into it automatically.

On a third device, `pin` now gives R1, parent R0 and one lead needing a source. `changes R0 R1` returns the old and new records and links, reviewer, receipt references and reviewed grounds, including the contrary reading and the reason for limiting it. A reader can inspect E7, E8 and E9 without access to the raw inbox. `get execution --at R0` still returns the original assessment. The inbox counts describe the event cutoff, not the historical revision.

`needs-source` keeps a lead in the inbox. `no-change` closes the investigation with grounds and a reopening condition. Both record events without changing the reviewed head. A contributor can `withdraw P2 --reason ...` before adoption. These actions check the last receipt event; the CLI can read it first. `incorporated`, `no-change` and `withdrawn` are terminal. A later challenge requires a new receipt and review. No disposition clears an unrelated wait, grants approval, schedules work or notifies an operator.

## What to store

Start with immutable full snapshots of **small records and links**, sharing evidence bytes by digest. This buys simple historical reads at the cost of copying unchanged metadata. Keep the [file model](project.md#what-changes-a-recommendation) as a semantic reference, not a second implementation or a required import format.

| PostgreSQL relation | Key and invariant |
| --- | --- |
| `project`, `member` | Project UUID, unique project key, reviewed head and last event number; base role and optional `read_pending` per project and principal. |
| `request` | Unique `(project, principal, request_id)` with operation, input digest and committed response. Check before any stale-state test on a retry. |
| `receipt`, `event` | Immutable receipt ID, original payload, actor, run, server time and optional references. Append numbered events per project for submission, disposition, withdrawal and publication. Index by receipt and event number. Derive pending state from the last applicable event. |
| `revision` | `(project, revision)` with one parent except at initialization, reviewer, change digest, publication event, receipt IDs, grounds, rationale, preserved scope, uncertainty and next check. |
| `record`, `link` | `(project, revision, stable_id)` with kind, label, scope, last reviewed revision, evidence cutoff (null if unknown) and versioned JSON body. Carrying a record forward does not refresh it. Links have source, role, destination and grounds; both endpoints must exist in the same snapshot. Index both directions and text. Never reuse an ID for another subject. |
| `evidence` | Project-scoped immutable bytes keyed by SHA-256. Source records bind locator, revision, selector, digest and availability. Pin the exact passage bytes used. Missing or ambiguous input has no invented digest. |

Use separate record kinds for source, observation, intent, condition, assessment, evaluation, work and decision. Keep a decision's owner, scope and authorization source. Work records carry finish conditions and waits. Link evaluations to the exact versions of their basis; bind the reviewed check to the question, condition, inputs and verdict. If those inputs change, retain the historical evaluation and show `recheck` until reviewed again. Version the payload format and keep old readers' meanings reproducible. Do not depend on live tracker state for a historical read.

For v0 serialize short write transactions on the project row. Allocate event numbers under that lock so a late commit cannot fall behind an inbox cutoff. Check authorization, idempotency, expected receipt events, base and candidate digest inside the operation. Validate references, allowed link roles and evidence hashes. Insert the new snapshot, review record, dispositions, head and retry response in one transaction. A failure exposes none of them. Notes require no head match and never get swept into a review by arrival time.

If two maintainers publish from R0, only one advances it. Return `stale_base` with the current head or `receipt_changed` for intervening withdrawal or disposition. Preserve the losing proposal. Compare revisions, reconsider the grounds and preview again, or explicitly close it with reasons. Never auto-rebase. A new conflicting note arriving during review stays pending; publishing does not certify that no dispute exists.

## First build and handback

1. **Read one project.** Build the Rust command, embedded guide, versioned JSON and migrations. With the originator offline, give two devices only the project reference. Without search hints, recover `demo`, its scope, cutoff, open check and E7 digest. Save a first-page cursor for R0.
2. **Collect in parallel.** Submit F2 and F3 concurrently. Lose an acknowledgement, retry and reuse its key with altered text. With the maintainer offline, a peer finds F1 and adds F6 but cannot dispose or publish. Expect six notes, one proposal and unchanged R0. Another contributor cannot read F1 by listing or ID. Revoke peer access in the fixture and deny cursor replay. Two runs sharing a login see the same rights and principal, distinct run labels and no automatic corroboration.
3. **Review and return.** Add `isolation`. Retry publication: one R1, six incorporated receipts, F5 needing a source. Resume the R0 cursor: find a disconnected condition, not R1's `isolation`. A fresh third client starts with the project reference alone, explains the change from the cited grounds, identifies what still holds and what remains open, and reproduces R0.

In separate runs race two reviews from R0 and withdraw a competing proposal between preview and publication. Require one winner in the first case and no publication of the withdrawn proposal in the second. Inject a failure before advancing the head; expect no snapshot, disposition or success receipt from that transaction.

Include the [Kafka history control](../iterations/77-instance.md#when-the-record-grew). Pin tracker status, each open tip and its own unique merge base. A file absent at both base and tip was never removed by that proposal. Present at base and absent at tip is a deletion. Unavailable history or ambiguous ancestry is unknown, not absence. Compare current evidence separately. A withdrawn branch stays out of open work. Neither comparison predicts a merged run.

**Hand back** the seed, reproducible commands, redacted CLI outputs from the three clients and a check of the old and new digests, receipt counts, conflicts and unaffected case. The [existing fixture](../../experiments/replay/test_kafka_instance.py) can check historical meaning. It cannot establish shared transaction behavior, permissions or independent access. This demonstrates continuity, not better discovery.

**Upgrades.** Publish a versioned binary with its matching guide. `simplex version` reports client, output format and supported schema range. Check compatibility before use and fail explicitly outside it. A separate authorized `simplex migrate` takes a database lock, verifies migration checksums and applies pending embedded migrations transactionally. Never migrate on read. Test a repeat upgrade, interrupted migration and replay of an old pin before release.

**What can proceed.** Engineering can build the isolated crate, schema and synthetic contract tests without changing the Python checkpoint, operator view, live records or Kafka seed. Keep [offline lookup](https://github.com/lossyrob/simplex/issues/19) and [tracker handoff](https://github.com/lossyrob/simplex/issues/6) independent. Before first real use the project owner must decide who may see raw submissions, who can publish and which evidence may be retained. Start with synthetic projects only. If a project cannot retain a source, report the replay limit rather than promise full reconstruction. Revisit full snapshots or project-wide write serialization only when measured size or contention warrants it.
