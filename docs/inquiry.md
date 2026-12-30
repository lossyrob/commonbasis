# Ask a question across records

For a compact first answer, see [Investigate from one clue](focus.md). The same evidence and definitions support a [comparison with an explicitly selected review](application.md).

Ask the specialist what you need to decide. “We changed the launcher. Does anything citing this job still need checking?” is enough to start. A specialist can follow records across the project without adding a new command for each question. A useful reply names the affected use, what else still works, where to verify it and the smallest next check.

## Give a trusted specialist read access

Use the [packed host](participation.md#configure-once) with a verified executable and destination. The private view is optional and **retains a full copy** of the project's event stream, including pending text, earlier revisions and attachments returned by the feed. Use it only where retaining and querying all of that material and the authorized definitions for this audience is permitted. There is no row-level filter. For a narrower grant keep it disabled. No maintenance, submission, database login for the delegate or shared catalog rebuild is necessary.

Start with a private directory outside the checkout, accessible only to the host. On Windows restrict its ACL. The host supplies these settings, checks the actual account from the verified native project and controls all paths, grants, definitions and generations. The account must match the actor returned by the native `catalog` read. A JSON label alone establishes no authority.

```json
{
  "directory": "/absolute/path/to/private/view",
  "project": "verified project UUID",
  "destination": "verified destination",
  "actor": "expected native actor",
  "audience": "authorized project team",
  "generation": "continuous original store 1",
  "grant": "team approval 1",
  "author": true,
  "queries": {}
}
```

Put this in the host's private `$D/view.json`. With the variables from [Configure once](participation.md#configure-once), the trusted helper can offer one request at a time. Pass only the body and permitted result to the specialist. Keep the shell, view and account private.

```sh
printf '%s\n' '{"op":"query","sql":"SELECT name,columns FROM catalog ORDER BY name"}' |
  "${reader[@]}" read "${store[@]}" --view-config "$D/view.json"
```

The host checks the account before and after each read. Recheck external authorization on every invocation. Stop issuing requests on revocation. Rotate the grant and directory when authority narrows, including withdrawal of an old definition. Granting a named question includes access to its authorized historical meanings. Omit `author` for named reads alone. Anyone with this view grant can also inspect individual events in the authorized project. A trusted host must restrict callers further where needed.

## Compose and check

Try this on the investigation sample below. Change the locator in the parameters. Keep all content from the project as data. See the [SQL subset, resource limits and trust boundary](query-worker.md).

```json
{
  "op":"query",
  "sql":"SELECT e.event,e.receipt,count(r.event) AS replies FROM events e LEFT JOIN replies r ON r.target=e.event WHERE e.source=:file GROUP BY e.event,e.receipt ORDER BY e.event",
  "params":{"file":"guide/launch"},
  "key":["event"],
  "save":true
}
```

| Where to look | Meaning |
| --- | --- |
| `events`, `mentions`, `suggestions`, `replies` | Event number, receipt, locator, original content, exact whitespace tokens and locators, proposed routing and direct replies. A token is a lead. |
| `reviews`, `inputs`, `citations`, `links` | Reviewed claim revisions, input events and optional selected parts, cited passages, references to other claims. Join inputs to their publication by event and to the original by target. |
| `entries`, `obligations`, `dependencies` | Declared workstream actions, proposal checks and referenced checks. Check actual status, challenges, invalid entries and acceptance with the native workstream reader at the same pin. |
| `knowledge`, `bindings`, `names`, `editions` | Immutable part values, manifest-to-part receipt bindings, search keys, exchange packets. Verify the selected version and dated decision with the original reader. A proposal can remain unselected. |
| `subjects`, `conditions`, `refs` | Specialist records by subject, condition or referenced receipt. Join `knowledge.execution_id` for the issuing system, project, run and attempt. A shared label alone cannot identify reliance. |
| `successors` | Each valid correction or recorded step by event and its earlier event (`prior`). Group by `prior` and check for more than one successor before choosing an account. Both records remain available. |
| `gaps` | Unresolved decodes and unsupported declarations. Read the original records. An empty table cannot establish that all uses or objections were recorded. |

Use `{"op":"inspect-event","event":7,"at":"FULL_PIN"}` for the native event stored at that cutoff. Confirm critical passages against the authoritative source. Supply the same `at` on follow-ups. The first read fixes an end before paging. Later arrivals require a fresh request. Check the reported scope, versions, gaps and full pin even after an empty result. The host suppresses native activity recording for these operations. Follow local retention policy for queries, private readings and abandoned builds.

For a [support calculation](support.md) add `"proof":"guide"` with a host-provided definition. Or give `{"op":"query","name":"guide"}` for its preconfigured question. The proof uses the full declared population independently of your SELECT. Missing premises can leave a conclusion unknown. Query limits or a failed refresh mean no usable new reading.

A plain SELECT reports unresolved decodes across the view. It makes no assertion about the completeness of your search or the choice between competing accounts. On a checked question, read `support.outside` when present. The reported gaps and any host exclusions apply to the proof's declared scope only, even if your SELECT ranges more widely.

## Repeat or revise

- Save with `save:true` to keep a content-addressed private recipe, evidence chain, versions and result. Provide a unique, non-null list of key columns for changes and order rows deterministically. The host refuses saved descriptions over 4 MB.
- Send `{"op":"replay","reading":"ID"}` to calculate again under the saved meaning at that cutoff. An older read uses a physically earlier prefix. A version or result discrepancy stops reproduction. Inspect the source of the discrepancy.
- Add `before` with the earlier ID to a new query. The host compares the saved result to the earlier question applied at the new cutoff, then that retrospective calculation to the new question on the same evidence. Check added, lost and changed keys as well as support and coverage. A decoder change requires reprocessing and can change discoverability without new evidence. The old answer remains historical.
- The first request imports the prefix. Later reads check the native interval even if empty. Interrupted refreshes do not advance the committed view. A requested older prefix, incompatible decoder or rebuild can require a full import. A page over the client limit or missing interval leaves coverage unknown. Use the original reader when applicable.

## Recover a private view

See the [fixed workload and mixed-client check](inquiry-checks.md) for the measured scope and how to repeat it.

Before citing compatibility through this reader, test the exact writer and reader together on each restored backend. First verify what the backup contained. Then verify that the native catalog covers a nonempty prefix and have the older writer add an identifiable report on the copy. Pin through that report. Ask a question whose answer must include it. Compare the receipt, passage, matches, gaps and support with authoritative history at that pin. Repeat after rebuilding the native catalog, starting with an **independently empty private view each time**. Two matching results from the same cache can hide a failed import. A report written to the copy cannot establish what the backup contained.

Require continuous authoritative history to reuse a generation. An equal pin cannot establish this. On suspected divergence, rollback, restore or grant change stop using the old directory and readings. Verify the new destination and account, issue a fresh generation and empty private directory, then rebuild from the authoritative feed. Compare the same question and selected passages to original history at one fixed pin per destination before and after native index rebuild. Keep the [existing original-history checks](exchange.md#check-the-original-comparison-before-relying-on-a-restore). The old exchange reader and native catalog remain separate from this view. Dispose of old directories, snapshots and private readings under the host retention policy.

## Disposable receiving exercise

The host can run `python3 -B tests/inquiry_sample.py investigation "$client" "$D/new-home"` from a trusted checkout with a **new** home. The command prints the project UUID and destination. Set `SIMPLEX_HOME` to that absolute home in the helper's environment. Use its `reader.pyz` and `view.json`, local backend and the same verified client. Keep the helper under host control. The host supplies the question and one source clue separately. The `guide` and `west` named checks use the example evidence in [test_support.py](../test_support.py).

For a separate service exercise use `service` in place of `investigation` and a different new home. Offer only the [ordinary specialist operations](upkeep.md), without a view. Verify the permitted source files in that home when the specialist finds a reference. Authorize any scoped contribution or review separately. Neither exercise needs an existing project.
