# Return to a workstream

A team adopted a comparison test. Its expected output came from a proposal the team never adopted. Someone reports that the expected and actual outputs used the same parser. Which check needs a second look? Who can change the test? Does an earlier “done” apply?

## Start from the work

On a verified [project and destination](cli.md), check [activity capture](activity.md) before looking up sensitive material. Start with the **exact** file or issue URL. Use the returned full `pin` to compare another route at the same cutoff. Substitute the event number or receipt UUID from your project.

```sh
commonbasis workstream --source consumer.rs
commonbasis workstream --receipt UUID --at PIN
commonbasis workstream --event N --at PIN
```

Even a hit can lead to an older plan. [Find related checks](impact.md#find-related-checks) with the separate `impact --checks` read in `guide.reads`. The exact matches stay the same. For a receipt or a matched entry’s event, the guide also offers a context read to check proposed uses.

1. Follow `matched` into `entries` or `replies`. An assessment names its proposal event and check. An answer points back to the request that names them. Use that exact proposal event for both `delegation` and `checks`. A check ID may recur in another version.
2. Read `delegation[proposal]` for the selections, adoptions and requests reported for that version. Follow `revises` to its parent and `stream` to the first proposal. Compare `streams[stream].adoptions` for the current summary across branches.
3. Check `streams[stream].objections` before relying on any entry. The keys are entry events, the values are reply events. Read the original thread. Someone can report a decision made elsewhere. The receipt's store actor and the reported `by` can differ. Verify authority at the source, especially on a shared login.
4. Read `checks[proposal][check]` for reports, reasons to `reconsider` and any `disputed_history`. For a borrowed check, follow the exact source proposal and check, even if there are later versions. Read the reason on the receiving check's `uses` edge. Inspect the test run and the origin of the reference.

In the [comparison example](../tests/workstream.py), the maintainer can ask for an independently derived reference and repeat just that comparison. The delivery check depends on it. The control used only the reporting format and has its own reference. A separate rollout delay does not affect either comparison. The original match remains a reported observation. Independence needs review. A redesign that drops the dependency also needs its own evidence.

To [compute which uses still have support](derivation.md), start with this exact proposal event, its receipt and the full pin. Compare the conditional follow-up against the recorded reports before asking the owner to change anything.

## Reconstruct a delegation

Suppose a director receives “proceed” for a prototype and later “done” after two competing revisions. **The factory coordinating the work decides who may act.** CommonBasis preserves reports of the instructions and their limits. Verify the original direction before using either reply.

- For “proceed”, find the adoption event in `delegation[proposal].adoptions`. Read its `discretion`, `escalate`, source revision and reason in `entries`. Follow its `acceptances` to each contributor's reported `scope`. An empty adoption map means no adoption was recorded here for this version. An empty acceptance list leaves responsibility unconfirmed. A selection alone establishes neither.
- For a change of scope, follow each adoption's `replaces` to the earlier adoption event, even across proposals. The index retains the earlier acceptances, including late arrivals. Neither branch inherits them. If both successors claim the same predecessor, check their sources with the decision owner before relying on either.
- For “done”, match the exact request event in `delegation[proposal].requests` to its answers in `streams[stream].requests`. Verify the check, revision and result against the request. A reply to the old prototype leaves a new request for live verification open. A request names a proposal and check only. If the same version has several adoptions, the link alone cannot tell which instruction applied.

To see what evidence was available at an adoption's recorded `basis`, use a proposal already present there. The adoption itself arrived later.

```sh
commonbasis workstream --event PROPOSAL --at ADOPTION_BASIS
commonbasis workstream --event PROPOSAL --at RETURN_PIN
```

Compare the reports, reviewed claims, objections and competing adoptions at both pins. The basis can predate the decision. Use the cited sources and rationale to establish which evidence actually mattered. Escalate a live trial if the direction covered only prototype design, even when the comparison passed.

## Contribute one change

Every entry is an ordinary, **unreviewed** note. Use an authorized project, its UUID and a previously verified destination. Get a full `at:` pin from `workstream` or `view` before drafting. Save a fresh request UUID and the original file for [retries](cli.md). Keep the same backend and project on every call.

```sh
commonbasis --project UUID --expect-destination FINGERPRINT workstream --record entry.json --request REQUEST_UUID
```

For example, replace `PIN` with that full pin and give the real source revision. The source can be a commit path, issue or discussion. The client records the locator without opening it.

```json
{
  "source": "consumer.rs",
  "revision": "design-v1",
  "basis": "PIN",
  "entry": {
    "by": "test team",
    "reason": "Choose a reference before spending time on a live trial.",
    "action": {
      "kind": "proposal",
      "intent": "Establish whether the new reader agrees with an independent reference.",
      "checks": [{
        "id": "comparison",
        "consumer": "release maintainer",
        "outcome": "The expected output was produced independently.",
        "verify": "Trace both outputs to their original parser and run."
      }]
    }
  }
}
```

Save the receipt and its project `event`. Refresh the pin before referring to that event. Each additional entry has its own source, revision, basis, reported author and reason. Replace just the action shape as needed. References below are project event numbers visible at the entry's basis.

| Action kind | Required information | What it records |
| --- | --- | --- |
| `proposal` | `intent`, `checks` | Start a stream or supply `revises` with a prior proposal event in that stream. Provide the complete revised design. Forks can coexist. |
| `select` | `proposal` | Choose a starting point. Explain alternatives and why the order matters in the reason. |
| `adopt` | `proposal`, `discretion`, `escalate` | Report adopting this version. Optionally name the adoption it `replaces` in this stream. |
| `accept` | `adoption`, `scope` | Record who accepted which responsibility. |
| `request` | `proposal`, `check`, `ask` | Identify the decision or check someone was asked to make. |
| `answer` | `request`, `reply` | Preserve the answer to that exact request. |
| `assess` | `proposal`, `check`, `state`, `next` | Report `observed`, `contradicted`, `unknown` or `deferred`. Give the actual evidence, limits and next owner. Optionally name the assessment it `replaces` for that same version and check. |

A check can also carry these lists.

- `requires` names earlier checks in this version by ID. Reserve it for real dependencies. To learn from a failed prototype, make answering the question a check of its own. A failure that reached the intended condition can answer it. A setup error leaves it open. Keep proof that the prototype works and authority to go live separate. Record staffing preferences in the rationale.
- `uses` names contributions. For example, `[{"proposal":8,"check":"oracle","reason":"Supplies the expected output","relies":true}]` borrows one promise from proposal 8. Use `false` for a reference that should aid discovery without propagating a concern.
- `claims` names reviewed claim IDs relied on at the proposal's basis. Read the current `records` and compare with the original view. Use [outcome reconciliation](outcomes.md) for a portable plan, alternative coverage and additional reviewed dependencies. Workstreams follow explicitly named claims.

## Interpret changes

- Keep three cutoffs straight. The read pin bounds all project arrivals. Each entry's basis says which arrivals its author could reference. Its source revision identifies the external evidence or decision. Neither pin proves an external change was observed.
- No assessment carries automatically to another proposal. Give a fresh assessment with a reason if an old observation still applies. Preserve the original result. Changing an adoption leaves earlier acceptances on the earlier adoption.
- A replacement suppresses only the named event from the summary. Competing replacements coexist. A challenge, correction or withdrawal anywhere in a replacement's reply thread keeps it from suppressing its predecessor. A corroboration alone raises no objection.
- Follow every current report's `replaces` chain in `entries`, including when nobody objected. Compare the store actor, reported `by`, source and evidence at each step. A passing replacement can displace another team's contradiction without establishing who could settle it.
- `disputed_history` lists disputed assessment events omitted from this check's current reports. The field is absent when empty. Follow those events through `objections` and compare the authors and evidence with the replacement. A new report can clear a dependent's prompt even when a different contributor made it. An earlier objection alone does not keep every dependent open. Check whether the replacement addressed it.
- `reported` is null for no current assessment or several. A single report retains its stated value alongside any prompt to revisit it. An objection on the proposal or a current report, competing reports, or a changed or challenged named claim prompts review. A prerequisite or relied-on check without one observed, unflagged report prompts its dependents. An empty `reconsider` list alone says nothing about success.
- A returning director can continue independent work and route the smallest outstanding question to the person who can decide. Check the source of “proceed” and its scope. A later “done” can answer a question without authorizing a new one. CommonBasis does not schedule work or publish reviewed claims from these entries.

## Coverage and cost

The reader verifies project history once and still scans receipts through the pin. The database returns replies and possible marked notes, including escaped spellings. The client decodes them and checks the exact marker and selector. For claims named by valid proposals it follows the selected inputs and their replies. Exact entry and reply matches, current reviewed evidence and current input selections, open claim objections and publication events can lead to a proposal. `matched` includes the referencing proposal for a reviewed route.

The reader follows declared borrowing in both directions across revisions and includes each connected entry once. The delegation index uses event numbers and keeps each proposal's history separate. A shared method can bring in several streams. The result has no pagination. With capture enabled, each lookup also stores entry identities and the full checks map in activity. Repeated reads of a large connected set can grow the store even when no work changes.

Activity records a workstream miss when the query returns no valid entries. Check `invalid` separately. It lists malformed marked entries across the whole project through the pin, including those later withdrawn. The same list can accompany a hit or a miss. An empty result cannot rule out work recorded another way. Try [ordinary context and history](cli.md) as well.

An earlier input can disappear from the current selection while a challenge to it still reaches the claim. For the old receipt, run `context --receipt UUID --explain --at PIN`. In `explanation.tracked_inputs`, find the claim's `selected_at` revision N. Inspect `history --after-revision N_MINUS_ONE --limit 1 --at PIN`. Use that publication's event with `workstream --event EVENT --at PIN`. Check which revision the proposal actually relied on.

The versioned note marker is `commonbasis:workstream:v1` followed by a newline and JSON. Older clients see a note. A proposal supports 1–256 checks with unique IDs up to 128 bytes. The encoded note is limited to 64 KiB and its source, revision and basis together to 8192 bytes. There is no store migration. [Activity](activity.md) can join a `workstream-record` attempt or a `workstream` return to its receipts. The lookup records the selector, returned identities and assessment references. Inspect the receipts for the rationale. A returned result cannot establish reliance.

## What a return costs

Choose the read for the question. In the [disposable example](../tests/workstream_cost.py), proposal 128 named a method. Decision 62 incorporated the proposal without citing its file. At the same `62:139` cutoff:

| Question | Calls from the file at the original pin | SQLite / PostgreSQL median ms | SQLite / PostgreSQL output bytes |
| --- | --- | ---: | ---: |
| What was proposed? | `workstream --source FILE --at PIN` returns the plan and method, not the downstream decision | 15.3 / 36.1 | 1,687 / 1,691 |
| What was decided? | `context --source FILE --explain --at PIN` returns the complete change through the input. `reviewed_ids` is empty. | 14.8 / 45.0 | 2,722 / 2,726 |
| Who published it? | The context call plus `history --after-revision 61 --limit 1 --at PIN` adds event, reviewer, request and digest | 30.4 / 75.7 | 3,639 / 3,647 |

These are independent starting routes. The first two take one call each. The last includes the context call, not a workstream lookup. A later objection to the method reached the check without changing either earlier result.

In a separate paired run, adding 1,000 unrelated receipts and 62 revisions to a five-entry stream made the earlier client decode 1,070 receipts and 124 publications per lookup, including repeats. The new client decoded 8 and 62. Separate untimed probes counted SQLite VM steps (32,139 to 12,793) and PostgreSQL rows returned by project queries (1,265 to 76). The database still inspects unrelated rows. When all 151 entries belonged to the same check, both clients decoded all 151 and the SQLite filter **added** work (2,689 to 3,432 VM steps).

| Workstream lookup | SQLite median ms, old to new | PostgreSQL median ms, old to new | New activity detail over 16, SQLite / PostgreSQL bytes | Physical growth over 16, SQLite / PostgreSQL bytes |
| --- | ---: | ---: | ---: | ---: |
| Small | 13.8 to 13.9 | 32.1 to 31.8 | 36,672 / 36,816 | 98,304 / 188,416 |
| Same stream with unrelated history | 48.6 to 23.1 | 42.4 to 33.5 | 36,849 / 36,992 | 98,304 / 188,416 |
| Method with 64 consumers | 17.3 to 15.8 | 36.4 to 34.9 | 367,088 / 367,168 | 663,552 / 598,016 |
| Four versions with 256 checks each | 24.2 to 20.8 | 47.1 to 43.9 | 994,673 / 994,752 | 1,015,808 / 212,992 |
| 151 entries on one check | 21.1 to 19.0 | 46.8 to 45.7 | 468,481 / 468,560 | 1,073,152 / 1,114,112 |

These local Linux release runs compared `fb8fef99` with `8171c775` on SQLite and local PostgreSQL 16 over TLS. Each timed call started a process. The clients alternated order on separate copies of the same project, with 16 repetitions each with capture enabled (shown) and paused. For the unrelated case, the middle half with capture took 47–54 versus 22–25 ms on SQLite and 40–44 versus 33–37 ms on PostgreSQL. Paused medians were 40.8 versus 11.3 and 37.6 versus 28.3 ms. Startup, connection and other running work affect timings. Small differences do not establish a speedup.

No activity was dropped or deduplicated. For four versions the first SQLite lookup returned 169,857 bytes, stored 62,167 detail bytes and grew the file by 61,440 bytes. Do not multiply that last number by the read count. Detail excludes the reference index. Physical growth measures the closed SQLite file or PostgreSQL activity relations including indexes and compressed storage, not transaction logs.

To repeat, build each trusted revision in a separate clean checkout and target directory with `cargo build --locked --release --bin commonbasis`. Pass absolute paths to the standalone binaries, not installed launchers. The second command requires Docker. The script uses fresh homes and synthetic projects, compares exact responses and captured results, and prints per-call timings and series sizes as JSON lines. Use revisions with matching output formats. The measurements above predate the delegation index. The script does not instrument the binaries.

```sh
python3 -B tests/workstream_cost.py BASELINE CANDIDATE
python3 -B tests/workstream_cost.py BASELINE CANDIDATE --postgres
```
