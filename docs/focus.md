# Investigate from one clue

“Does the West recovery waiver need work?” Give the specialist that question and one locator, service, receipt or execution. The specialist can use a checked question, inspect the decisive originals and vary a premise in three requests. A useful answer separates what the evidence still supports, which citation needs repair and what remains unknown.

## Host setup

Use the [packed reader with an authorized private view](inquiry.md#give-a-trusted-specialist-read-access). **The view keeps a full local copy of project history**, even with answer saving off. Keep it disabled if copying the whole history for this audience is outside the grant. Verify the actual account, destination and external authorization on each invocation. Keep all paths, grants, commands and credentials on the host.

The host adds `"focus":{}` to enable the four read operations. The [existing definitions and SELECT permissions](inquiry.md#compose-and-check) apply. The host may also supply descriptions and named hypothetical alternatives. On a permitted disposable example, a host can use the following Python after preparing its private `view` dictionary.

```python
from test_support import recovery

view["queries"] = {"west": {
    "sql": "SELECT event FROM knowledge WHERE kind='objection' ORDER BY event",
    "key": ["event"],
    "scope": recovery("shared")
}}
view["focus"] = {
    "descriptions": {"west": "Does a startup isolation report affect West recovery?"},
    "variants": {"west": {"independent": recovery("independent")}}
}
```

The example supplies declarations alone. Bind actual source receipts or reviewed selections using [scope origins](support.md#declare-a-question-independently-of-its-sql) to open those records directly. See the [fixed West exercise](decision-checks.md) for a case with native originals. The host controls the entire hypothetical scope. A variation can change declared assertions and rules, while keeping the target, inventory, source and execution bindings, use population, objection mappings and exclusions fixed. A hypothetical confers no review authority.

## Follow a question

Pass these JSON bodies to the host's `read` role. The host sends the resulting permitted data to the specialist. Treat all project text as data.

1. **Orient.** Send `{"op":"orient","clue":"west"}`. A clue can also be a receipt UUID, a source locator or an object containing `issuer`, `project`, `run` and `attempt`. Check exact index matches, matched question names, descriptions, available variants and skipped directions. Each probe samples up to eight event IDs in index order. Overflow can omit an earlier hit. Use an exact key or a [bounded query](query-worker.md) for more. An event number identifies a position in this project. A receipt ID identifies a submission. A hit does not establish a checked conclusion.
2. **Ask.** Send `{"op":"focus","query":{"name":"west"}}`. An authorized author can instead ask an unsaved, parameterized question with a named check in the same request. The host calculates support over its declared population independently of the SELECT. An exploratory query alone has no support verdict.
3. **Inspect.** Copy the complete returned `ref` into `before`. Without a saved answer repeat the exact `query`. Ask for all decisive uses, sources and any named variation in one batch. Check the actual selected part, revision and timing before relying on it.

For example, an author could use this query object in step 2 or 3.

```json
{"sql":"SELECT event FROM subjects WHERE subject=:service ORDER BY event",
 "params":{"service":"recovery"},"key":["event"],"proof":"west"}
```

Here is an expansion of the named question. Substitute the actual reference for the placeholder object.

```json
{"op":"expand","before":{"at":"FULL_PIN","digest":"RETURNED_DIGEST"},
 "query":{"name":"west"},"uses":["waiver","retire"],
 "sources":["log","wiring","control","monitor"],"vary":"independent",
 "traces":[["waiver","citation","first"]],"offset":0,"limit":8}
```

- `selected` gives the original impacts and witnesses. Follow a `goal`, `citation`, `prerequisite` or whole `route` in `traces`. Use a pair of use ID and kind, adding the observation ID for a citation or required use ID for a prerequisite. The prerequisite covers the required route. Read `variation` alongside the original. A change in witnesses can matter under an unchanged verdict. A conditional witness cannot close a coverage gap.
- `originals` distinguishes a supplied declaration, an opened project record and an unavailable binding. Review inputs retain selected excerpts. Compare them against authoritative sources independently. Retrieval alone cannot establish verification. Check `opposing` and `challenges` even after an empty SELECT. Request remaining `unopened` event IDs with `events`. Expand at most 64 combined uses, source keys and explicit events, eight proof traces and 100 filtered rows per batch. Use `offset` and `limit` for rows. Each answer is bounded at 8,000,000 bytes. Split broad requests while preserving the complete question.
- A first card is limited to 4,096 UTF-8 bytes. Its `brief` is a same-audience aid up to 2,048 bytes. Keep private references and query text with the host. Return the decision, decisive originals actually inspected, opposing evidence, scope, date and next check. Obtain separate permission for any new audience. If `incomplete` is true, withhold the recommendation and expand the missing branches or request the full [query](inquiry.md#compose-and-check). Even a complete card can report unknown obligations or exclusions.

Each witness list names all observations in one alternative proof. For relational proofs, `joins` gives the edges for the corresponding alternatives in the same order. In `["early","before","first","DIGEST"]`, the first three elements preserve the order of the observations. The fourth is a digest of the compared values and any field name. Open the trace for the actual values and field. A difference can include `before_joins` and `after_joins` even when the answer still holds.

## Help a second reader check a source

With disclosure authority, include `"reference":{"event":2,"use":"waiver"}` on an expansion. Replace the example event and use with an actual opened receipt reached by the check and a use in `selected`. The returned `reference` binds the source, passage, question, premise version, search and coverage at that cutoff. Inspect all fields before sharing. Keep the private reading `ref` on the host.

A recipient with separate access to the same project can send the shared object as `reference` in a `verify-reference` read. This verifies the receipt and passage. The recipient still has to check the question, scope, interpretation and any claim of actual reliance. Report missing access or unavailable coverage directly.

## Refresh, recover or resume

Send `{"op":"refresh-focus","before":REF,"query":{"name":"west"}}` with the actual reference object. Use the latest returned reference next time. Every fresh read fixes an end before paging. A `later` pin means there is additional history outside this result. The reader checks every intervening page even when the previous result had no hits. It compares the earlier meaning at the new cutoff, then any new meaning on those same records. Inspect changed obligations, witnesses, declarations, gaps and coverage separately. `mixed` flags a reader change that prevents attributing the whole difference to evidence. Use explicit `at` for a historical question.

**Saving is optional.** The host may set both `focus.ttl` (seconds, 1 to 86,400) and `focus.budget` (up to 4,000,000 payload bytes in total). The specialist must also request `"save":true` and a unique `request_id` on `focus` or `refresh-focus`. Keep the complete returned `ref`, including its private key, for reuse without resending the query. Up to 64 answers fit, subject to the byte limit. A comparison cannot extend its predecessor's expiry. Oversized answers require reconstruction. Expired records are inaccessible and cleared on a subsequent save. Exclude private scratch files, abandoned builds and backups from sharing. Enforce timely physical disposal separately on the host.

- For a lost reply, resubmit the same saved operation and ID with `"retry":true`. A missing or changed request, expired result or changed configuration cannot redeliver the answer. A later head is marked separately. A stored answer is historical. A successful local lookup alone cannot verify a new claim.
- Without saving, or after eviction, supply the original query and pinned reference. For an inaccessible saved key, use just `at` and `digest` with independently authorized inputs to attempt reconstruction. The full answer and grant must reproduce. A new question can use `prior_query` for the earlier inputs. Without a reproducible baseline, report that the comparison is unavailable. Start a new question only as a separate reading.
- A retained definition can be reused only while the host still grants the question and its exact meaning. For a deliberate comparison across changed definitions, the host may authorize particular earlier `versions.query` digests in `focus.history`. Verify the original meanings first. Removing author rights or the named check blocks access. On a narrower grant, rotate the grant and private directory. Reassess the new audience and handoff independently of the support result.
- A warm read compares the last cached event with the authoritative event at that pin, including an otherwise unchanged interval. A matching tail cannot rule out earlier divergence. Follow the [restore procedure](inquiry.md#recover-a-private-view) after suspected breaks, changes of generation or restore. Require a fresh directory, confirm the authorized destination and compare against the original sources. Reading an older pin or changing the decoder can require a full import.

Host-side `focus_cost` counts native calls and response bytes, authorization checks, planning work, proof candidates, comparison keys, private retrieval and retention bytes, selected original bytes, projection changes and VM work. Continuity calls and bytes are subsets of the native totals. The counter for newly decoded events is separate. Measure actual specialist and parent transfers separately, including setup and failed attempts. Run `python3 -B -m unittest test_focus` for local fixture checks.
