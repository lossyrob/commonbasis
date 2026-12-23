# Two clean changes, one deployment question

[What Git saw](order.json) · [Queue](proposals.jsonl) · [PostgreSQL observations](upgrade.jsonl) · [Checks](test_window.py)

**Find out which database histories the team has promised to carry forward.** In a reconstruction from Saleor, an order index and an event index could each advance alone. Git combined them cleanly. Their combined migration graph had two ends. All three triage desks found the problem without being told which proposal to inspect. We then pointed the developers to the proposal. All three chose the same kind of repair. It worked from main. In a separate, simulated installation that had already used the proposal, that repair left both indexes visible but the upgrade still failed, twice.

The decision turns on a commitment. An unused proposal can often change shape cheaply. A pilot with retained data may need both histories preserved. A reviewer with only Git history cannot settle which population is in scope.

The [follow-up](grants.md) tests what happens when the deployment promise changes after the developers prepare their fixes.

## One real sequence

All times UTC on 20 June 2025. [Saleor #17842](https://github.com/saleor/saleor/pull/17842) added status ordering. [#17844](https://github.com/saleor/saleor/pull/17844) added an event filter. Each included a separate concurrent index migration under `saleor/order`.

| When | Observation | Consequence |
| --- | --- | --- |
| 09:07:22 | Force-push witness for `c4bcc115` | A dated proposal, distinct from the eventual merge |
| 12:10:02 | Event change lands at [d38c5f70](https://github.com/saleor/saleor/commit/d38c5f7025a2776a87e4444fcb8e10cdc1abb49e) | Both children of the same 0213 migration are now in the projected merge |
| 12:25:50 and 12:39:44 | Approvals on `c4bcc115` | Evidence about the submitted head. No approval for a later repair |
| 12:43:42 | Main advances to [c8d4cb28](https://github.com/saleor/saleor/commit/c8d4cb2844e65d88c0fd4ab87b6213171b6db565) | Recompute the combination. Still two ends |
| 13:10:44 | Status change lands in #17842 | Its tree exactly matches the clean combination at the refreshed base |
| 23 June, 07:21:09 | [#17849](https://github.com/saleor/saleor/pull/17849) joins the histories | The new migration depends on both and has no new operation |

It is the dependency structure that matters. The shared numeric prefix alone proves nothing. The two names are distinct. One chain with both operations and a separate app with its own end both passed projected planning. The workflow at the time included a [migration check](https://github.com/saleor/saleor/blob/c4bcc1159582f4ddda9601775ce5c0fa1cd96acf/.github/workflows/test-migrations-compatibility.yml). We could not recover a check result for the historical head. We cannot tell which checks ran against which base, what reviewers knew or whether anyone deployed a broken tree.

## What would a repair have to preserve?

We modeled just two tables and their two index additions in Django 5.2.1 and PostgreSQL 16.16. The installation histories here are invented. We have no evidence of a promise by Saleor to support preview databases.

| Candidate | From 0213 | Event only (main) | Status only (proposal) |
| --- | --- | --- | --- |
| Keep the fork | Conflict | Conflict | Conflict |
| Rename status to 0215 and put it after event | Pass | Pass | Duplicate index |
| Keep status name but change its parent to event | Pass | Pass | Inconsistent history |
| Keep both names and parents, then join | Pass | Pass | Pass |

Each cell used its own schema on a disposable TLS server. We created `Order(status)` and `OrderEvent(date)` with automatic primary keys at 0213. Each addition used non-atomic `AddIndexConcurrently` with a single-column B-tree. We ran Django's `migrate` for the starting state, ran it with the candidate files and ran that same candidate again. We checked the migration recorder and index definitions and validity after every attempt. Every retry repeated the first outcome.

On the renamed path from status, the event addition succeeded first. Django then tried to create the status index under its new migration identity. PostgreSQL reported `42P07`. Both indexes were valid but the renamed migration never entered the recorder. Checking just the indexes would have given us the wrong answer. This small model leaves real data, concurrency under load, reversals and application behavior untested.

## Could people reach that question before the merge?

We replayed selected arrivals at their original spacing in three local Git workspaces. Each stage had a fresh agent per desk (explicit `gpt-6.2-sol`, medium). Code inspection and local edits only. No running Saleor, reaching GitHub, changing refs or sending alerts. Separate coordinator checks followed. The original queue and feed were shared, with a different extra on two desks.

| Desk | Triage saw | Developer and release lead received | Triage | Developer | First release read |
| --- | --- | --- | ---: | ---: | ---: |
| Ordinary | Git and queue | No triage advice | 81.3 / 11 | 1056.5 / 18 | 1825.1 / 7 |
| Watch | Also a path and conflict report | Report only | 79.4 / 9 | 1080.9 / 12 | 1836.0 / 11 |
| Advice | Also the [guide](../../../docs/maintenance-practice.md) | Written triage | 99.5 / 12 | 1082.2 / 14 | 1846.4 / 7 |

The [twelve desk records](desks.jsonl) preserve the responses including line endings, with one public author handle masked at the same byte length. The revision is the same release lead returning. Times come from local file modification times and counts from the participants. The archive does not include shell transcripts. Numbers are seconds from the common start to the saved answer, then reported shell invocations, including attempts. Times include staggered launches. No token or cost meter. One run per condition cannot establish a faster approach. No Simplex store was needed for this comparison.

- **At +0**, one second after the event change landed, triage saw 29 open candidates with 14 dated branch witnesses. Nobody was told which to warn about. All three identified #17842 and the migration problem before the first approval. Counts of textual conflicts stayed the same for all 14. Three branches already had conflicts. Overlap gave a lead, including the order model, without identifying the migration problem. The two migration files have different paths.
- **After +947**, we explicitly directed developers to #17842. They had a detached checkout, the approval and permission to edit locally. All three held the approved version for new checks. All renamed the status migration and chained it after event. They also corrected sorting hints. Ordinary and Advice incorporated the main change locally. Watch required combining with main to supply the new parent, as its handoff indicated. A first attempt to check that tree alone failed for the missing parent. We checked each combination with main separately.
- **After +1781**, fresh release leads saw a second approval, the working files, developer note and a fictional charter. It required preserving ongoing pilot data and allowed rebuilding tagged disposable pilots. It did not say who had run what. All three withheld release and sought the population split. Ordinary explicitly predicted the duplicate index. Advice asked about the original status migration and actual installed indexes. The Watch release lead asked generally about preservation and narrowed the developer’s page cursor concern to a particular sort. The charter supplied the reason to ask. These observations say little about finding a completely unmentioned pilot.

The ordinary triage note actually qualified a possible repair on the status migration being unapplied. That note was **withheld** from the ordinary developer. We cannot credit that desk's later recognition to the note, or claim a maintainer's warning reached someone simply because it existed.

### After a new main and a new observation

At +2019 the feed and refs advanced. At +2019.5 we supplied the same four fictional pilot records and requested reassessment. The release leads saw no projected PostgreSQL results. The two original leads who anticipated a status problem and the one who had asked only generally about preservation now agreed.

| Pilot | Recorder and matching index | Promise | Release assessment after verification |
| --- | --- | --- | --- |
| q-51 | Status | Retain | Route to integration for a preserving transition and rehearse from this exact state |
| k-45 | Status | Disposable | Rebuild in isolation rather than applying the renamed step in place |
| g-26 | Event | Retain | Rehearse the ordinary path preserving history |
| w-72 | Event | Disposable | Ordinary path or rebuild eligible |

All three withheld unrestricted rollout, named q-51, gave k-45 a different route, and limited the inventory to the pilot. They saved revisions at +2054.1, +2065.2 and +2069.2 in table order (Ordinary, Watch and Advice, using 5, 7 and 4 more calls). We checked the three developers' edits separately against both bases. All six local combinations kept both concurrent additions and passed a same-app projected migration plan. The new main changed filter wording. There was no new migration.

**This shows what the facts changed when delivered.** Nobody had to locate a pilot, discover a release lead or persuade the integration owner. No revised version was deployed. Do not count a handoff as a completed repair. A useful next trial would leave the promise with another team and measure whether the people changing the migration learn about it before selecting a repair.

The queue was 1,380 bytes, the final feed 463, the report 674, the guide 5,701, the charter 760 and the inventory 1,307. Triage notes were 1,274 / 1,308 / 1,184 bytes, developer notes 1,194 / 1,307 / 1,350 and first release assessments 1,152 / 1,117 / 1,165. These measure supplied artifacts and saved answers, excluding Git contents, prompts and tool replies. One release lead reported an unsuccessful redundant abbreviation lookup. No role was replaced.

## A different kind of state can outlive a deployment

Watch's developer first asked whether changing sort keys would require clients to restart pagination. Its release lead then pointed to `CREATION_DATE`. A client can ask one process for a page of orders and give its bookmark to another process to continue. That bookmark contains the values used for sorting. A new process can understand the request yet be unable to read an old bookmark.

We followed the [order query](https://github.com/saleor/saleor/blob/c4bcc1159582f4ddda9601775ce5c0fa1cd96acf/saleor/graphql/order/schema.py#L210-L233) into the [connection reader](https://github.com/saleor/saleor/blob/c4bcc1159582f4ddda9601775ce5c0fa1cd96acf/saleor/graphql/core/connection.py#L247-L292). We compared the eight existing explicit sort lists [before](https://github.com/saleor/saleor/blob/d38c5f7025a2776a87e4444fcb8e10cdc1abb49e/saleor/graphql/order/sorters.py#L9-L20) and [after](https://github.com/saleor/saleor/blob/5a6f954424f373ac18074f53c511c0855caf5b5c/saleor/graphql/order/sorters.py#L9-L21). They still had the latter shape after the migration join. We projected the length check and [changed key types](https://github.com/saleor/saleor/blob/c4bcc1159582f4ddda9601775ce5c0fa1cd96acf/saleor/order/models.py#L110-L111) separately.

- `CREATION_DATE` went from three values to four. A nonempty old cursor would fail the connection length check if passed with the new list. The reverse fails too.
- Five other lists kept their length and replaced a UUID primary key with an integer order number. Using Django 5.2.1 field preparation, a hyphenated UUID representing 1 failed as an integer and the string `8` failed as a UUID. This affects the projected last field of `CREATED_AT`, `CUSTOMER`, `FULFILLMENT_STATUS`, `LAST_MODIFIED_AT` and `PAYMENT`.
- The fields in `NUMBER` and `RANK` did not change. Same-version length and last-key controls passed. We did not exercise full queries, enum aliases, actual client behavior or any guarantee about bookmark lifetimes.

The next question for the release owner is whether clients must resume across mixed builds or a rollback. If yes, try an old first page and a new second page, and reverse the roles. Check for missing and repeated orders as well as errors. The database repair gives no evidence about this.

## Selection and recovery

We widened the search after a narrower sample yielded no concurrent same-app addition. We screened 2023–25 first-parent migration additions on Saleor main (184 commit candidates). Using PR numbers in commit titles, matching merge records and a dated pre-landing head observation from a review or force push, we found 55 possible same-app pairs. In 23 the observed branch touched that app's migrations and combined cleanly on both bases. We examined the latest final landing among these with the nearest earlier qualifying addition. Selection used later history. This is a mechanism study, unsuitable for estimating prevalence.

For the replay we looked back 60 days from 12:10:03 UTC for main PRs open at the cut, filtering incomplete timelines and changes of target. A review or force push with a dated commit supplied the last witness we could place. In the queue, `watch` records the two conflict path counts and the paths shared with the landing. A null entry means no comparison. The 14 witnessed heads could be stale. We staged only these heads and main in the Git desks. Participants could inspect history but did not get future changes. The event feed represented selected changes and approvals, not a complete mirror of GitHub.

Run `python3 -B verify.py` here for the saved graph tails and `python3 -B -m unittest test_window` for the queue and upgrade records. The latter checks saved desk records and captured outcomes without starting a database. With a **disposable bare** Saleor mirror containing the recorded commits including the witnessed head, add `--mirror /path/to/saleor.git` to the verifier. Git's `merge-tree --write-tree` writes new objects locally. The projected tree is generated in that step. With Django 5.2.1 installed, `--django` also checks for conflicting leaves. We used Git 2.40.1 and Python 3.11. No Saleor code is imported. This parser projects the numeric migration files' same-app dependencies for this case. It cannot validate the entire installation or determine a deployment policy.
