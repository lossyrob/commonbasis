# Follow work across sessions

An engineer needs to know why a maintainer asked to repeat a rollback test. The reviewed decision names a correction. Which lookup led to the correction? Did the engineer see every result? Was the repeat already planned?

`commonbasis activity` brings together what participating clients did in one project, including calls from other machines using the same PostgreSQL database. The project account still says what was reviewed. Activity can help explain how someone got there.

## Before you search

**Exact queries and misses can be shared with everyone who has access to this store.** Use a verified [destination](cli.md) and a project UUID. Check the selected store from each machine before using sensitive selectors.

```sh
commonbasis --backend NAME --project UUID --expect-destination FINGERPRINT activity status
```

- `tables_visible` checks the activity schema marker at this destination. It cannot guarantee the next insert will succeed. If false, check setup and permissions. An incompatible marker raises an error.
- `client_capture` says whether this client attempts capture. Set `COMMONBASIS_ACTIVITY=off` in the calling environment for work that must avoid activity writes. Use the exact value `off` and confirm `client_capture` is false. The CLI also recognizes `0`, `false`, `no` and an empty value, ignoring case and surrounding spaces. Unset or other values enable capture. Other clients keep their own settings. Older clients can leave gaps.
- Backups of the database can include activity. Exports can contain exact selectors, actors, source references and result identities. Treat both like the original store. Keep credentials out of selectors, labels and sources.

## Prepare the store

New stores include activity automatically. An existing store keeps its setting on plain `migrate`. To enable capture on an existing database, first agree on the scope. **One upgrade covers all current and future projects in the database.** If this would unintentionally include another project, leave this store unchanged. There is no project-level migration.

The maintainer should stop clients, back up the whole store and check the [project schema upgrade instructions](cli.md). Run `commonbasis --backend NAME migrate --activity` once with schema permissions. Check `activity status` from another client and verify a harmless lookup appears. The activity tables have a separate version and checksum. They leave project schema 4 in place. Compatible older binaries ignore them. Reverting the client leaves stored activity in place. To restore a backup, use a separate destination and account for later work and diverging history.

Use PostgreSQL for shared sessions. A project in SQLite keeps its activity in that same SQLite database. Clients never fall back to a private log or synchronize stores. An upgraded client attempts capture by default **even on an existing store without activity tables**. Each such project call emits an `activity unavailable` warning on stderr. A failed capture on an upgraded store gives the same warning. This keeps coverage gaps visible. Leave the store unchanged and set `COMMONBASIS_ACTIVITY=off` for clients that should skip capture and its warning.

The warning leaves project stdout and success or failure intact. For `note` it follows the request line on stderr. Parse that line separately. A warning alone gives no reason to resubmit. If the response was lost, check the original store and account before retrying.

## Follow one decision

The [two-session example](../tests/participation.py) uses synthetic material. For brevity all calls below assume the same verified destination, backend and project. Start with the decision or receipt if you know it. This avoids loading unrelated calls. Use the IDs from your own results.

```sh
commonbasis activity --claim repeat
commonbasis activity --receipt CORRECTION_UUID
commonbasis activity --attempt LOOKUP_UUID
commonbasis activity --operation-filter inspect
commonbasis activity --html review.html
```

1. Find the **publish** attempt for `repeat`. A preview alone cannot show publication. Match the revision and event with reviewed history. Follow the selected receipt in `result.change.inputs`.
2. The receipt finds the correction and the review that incorporated it. Its `statements` contain a reader's account pointing from a lookup to this submission. Follow `from` to that lookup.
3. The reader searched for `src/archive.rs`. A suggestion led to an older report and the reviewed compatibility condition. The returned page has a continuation. The second attempt repeated the same page. It cannot establish that the reader finished the search. A completed miss on another file and a failed trace tell different stories.
4. Go forward from the lookup via the statement's `to`, then the correction's receipt. Compare the claimed use with the cited source and publication. Without that statement, shared IDs would still suggest a connection. The decision could have preceded the lookup.

The offline HTML file shows one exported page. Select a call and follow an input, statement or shared reference. Filters in the browser apply to this file only. Choose a new filename for each export. The JSON response tells you whether there are more attempts.

## Identify calls and explain their use

```sh
commonbasis --session reader --operation-id inspect context --source src/archive.rs --explain --limit 1
commonbasis activity --session-filter reader
commonbasis --session reader --expect-destination FINGERPRINT activity record LOOKUP_UUID \
  --to SUBMISSION_UUID --kind relied --receipt REPORT_UUID --source review/42
```

Give a session a recognizable `--session` or `SIMPLEX_SESSION`. The fallback is `SIMPLEX_RUN`, then a project-specific digest of a valid Codex thread UUID if available, otherwise unknown. For pages or retries, reuse `--operation-id` or `SIMPLEX_OPERATION`. Labels and actor names are leads. Independent clients can use identical labels. Each captured attempt gets its own UUID.

**Retry from the original account.** An identical note submitted under the same request key, project and account returns the original receipt and run, even from a second session. Reusing that key from a different account files a separate report. A direct receipt read can show another contributor in `result.actor` while `actor` identifies the caller. Compare the account, project, key, receipt and original event before crediting a submission.

Ordinary notes and reviews need no extra input. When there is evidence, use `activity record` to attribute a statement about a successful attempt. Cite the source. Optionally identify one returned receipt or claim and a related attempt in this project. Report `received`, `clipped`, `consulted`, `relied`, `rejected` or `independent`. A statement appears on both linked attempts. Count it once by project and statement sequence. Statements can disagree. A reference can be indirect. Check the route and original evidence. The CLI verifies membership and records the speaker's account. It cannot verify what they saw, why they acted or whether their source supports the account.

## Read the limits

[Compare the same activity log before and after a failed capture](comparison.md#check-a-different-claim). One missing call can change the reconstruction without changing the project response.

- Project operations after resolution and the destination check can be captured, including reads, notes, previews and publications. Identity checks, administration, activity inspection, early failures and direct library or database access are outside capture. An interrupted client may leave no trace. Silence cannot establish absence.
- `observed_head` is the event seen at project selection. Inspect requested controls, resolved `pin` or `through` where available, returned revisions and events separately. Preserve the original store and build for replay. A copied or restored store can diverge. A captured response is a projection of identities, versions and routes. It omits bodies and raw errors. Compare `json_sha256` against the original successful response JSON without its final newline.
- A successful output means the CLI wrote to its stream. Check `status`, `error`, `result.miss` on searches, `result.more` and continuation fields. A miss is scoped to that selector and snapshot. Caller truncation or reliance requires separate evidence.
- For [a return from a source](revisit.md), compare `request.selector.source`, `request.since`, the resolved end pin and page offsets. Returned claim, receipt, route and objection details describe that page. `miss` means there was no historical source match through that end. A recorded hit cannot show whether the reader verified or relied on it.
- Activity sequence orders captures within one project. Clocks can differ, and concurrent attempts can finish out of order. Statements share the sequence. Resume with the same filter, `--after NEXT_AFTER --through END`, using the initial inclusive activity end. The default page has up to 100 attempts, maximum 500. Later statements can appear on earlier attempts when you start a fresh traversal. Use a fresh traversal to check for additions. Check `cleared_through` for loss before declaring coverage. A continuation across a cleared range fails even if the original end equals the clear position. A project event number or view pin cannot resume an activity page.
- Elapsed milliseconds cover client work through output, excluding capture. Output bytes include the newline on success. Summing overlapping calls measures aggregate effort only. The client cannot measure thinking time, model tokens or the value of review.
- History grows until cleared. For authorized removal only, check the latest unfiltered `through` and use `commonbasis --expect-destination FINGERPRINT activity clear --through END`. This deletes **all recorded attempts and statements for the selected project across clients** if the sequence is unchanged. The next capture continues above `cleared_through`. Project evidence, pending reports, reviews, pins, other projects, exports and backups remain. Capture continues.

## A first size check

A release build repeatedly ran `context --source archive.rs` against one synthetic note. Each backend used a fresh store, 40 sequential calls, then 256 calls with four workers. Each batch ran once with capture paused and once with capture on. Each call started a new process. The PostgreSQL 16 server used TLS in a local container. Other checks were running.

| Backend | Median ms per call, paused → on | Four workers, median ms per call, paused → on | Attempts returned by receipt | Attempt JSON bytes |
| --- | ---: | ---: | ---: | ---: |
| SQLite | 6.74 → 7.27 | 7.30 → 8.76 | 296 of 296 | 349,883 |
| PostgreSQL | 169.86 → 168.55 | 307.24 → 271.94 | 296 of 296 | 353,424 |

Paused batches added no attempts. Each recorded call had a distinct sequence. A page of 100 attempts took about 122 kB of JSON. Attempt sizes exclude indexes and other database costs. Variation in the PostgreSQL runs exceeds any visible overhead. These timings include startup, connection and capture. They cannot predict remote latency or show that capture speeds anything up. Large views can repeat many identities with each call. In a separate SQLite run, a single matching note with 500 replies yielded 277,332 output bytes and 148,144 stored detail bytes. All 501 receipt IDs were recoverable. A one-match page limit cannot bound the size of a thread.
