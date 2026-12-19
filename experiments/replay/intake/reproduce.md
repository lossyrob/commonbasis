# Reproducing the observations

[Decisions](README.md) · [CLI exercise](handoff.md) · [Period 2](../../factory/periods/02.md)

The [plan before dispatch](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20551569) covers the June intake and adoption tasks. The downstream search, reviewer, dependency comparison and CLI use followed results. The Driver knew the historical outcomes and selected the cases. The evaluated agents had separate contexts and directories, ordinary shell tools, procedural offline limits and no access by assignment to other answers. This was not a secure replay environment. Earlier model knowledge is possible.

## Ticket snapshots

Save the public HTML from `https://code.djangoproject.com/ticket/N` as `pages/N` for each requested number, respecting service limits. Retrieve histories once and reuse them. The combined timeline request returned HTTP 403 during setup. The individual public pages supplied histories. [window.py](window.py) parses two JSON values without executing the page. It rolls fields back and selects the latest visible comment edit. It refuses a missing file, wrong ID, out-of-order history, missing visible comment version or discontinuous field rollback. It cannot recover deletions. The input format can change.

From this directory with Python 3.9 or later, using new output directories each time, for example

```sh
python3 -B window.py pages desk --first 36414 --last 36454 --at 2025-06-10T22:07:00Z --component 'Database layer (models, ORM)'
```

Use the same range and component for the two engineering views. For May supply every component by passing `[r["component"] for r in rows]` as the third argument to `export` after `recover`. All cutoffs are UTC, inclusive. #36454 and #36422 check the far boundaries. A timestamp bounds visibility, not effort.

| Task and deliverable | Cutoff in 2025 | Range | Index / detailed | Tracker bytes | Work saved UTC on Dec 19 |
| --- | --- | --- | ---: | ---: | --- |
| [Desk](desk.txt) · [notes](records/desk.txt) | Jun 10 22:07 | 36414–36454 | 40 / 17 | 95,253 | 20:03:10 |
| [Prepare](prepare.txt) · [handoff](records/early.txt) | Jun 10 19:00 | same | 39 / 16 | 92,411 | 20:03:04 |
| [Take over](takeover.txt) · [handoff](records/next.txt) | Jun 10 22:20 | same | 40 / 17 | 95,460 | 20:05:17 |
| [Review](review.txt) · [decision](records/review.txt) | May 27 14:01 | 36382–36422 | 40 / 40 | 143,549 | 20:18:13 |

A verifier reconstructed the desk view forward independently. All 440 displayed fields, 17 full records and 50 visible comments matched. They checked 36 comment-edit boundaries. Later changes and comments were excluded. Another verifier checked the May view's 440 fields, 40 detailed records and 110 comments. A numbering gap at #36418, unavailable attachments and links, omitted authors, branch history outside the snapshots, CI and absent surrounding work limit historical fidelity. Tracker bytes include index and details. They measure provision, not reading or total context.

- June supplied [5.2.2](https://github.com/django/django/tree/9e2fe65967e3ad4da276d156c466fe1cf682ca7c) and [5.2.3](https://github.com/django/django/tree/15883bc669303242742a81f06958175dddbb66de) as `releases/VERSION`, with stock SQLite and a Python launcher. The predecessor's [script](records/early.py.txt) and status became the successor's starting files. The claim about existing application tests passing was simulated. The participants had no application. Initial Python import path errors required retries. A missing PostgreSQL driver in the participant environment left backend verification to the Driver.
- May supplied [4.2.20](https://github.com/django/django/tree/35c58a7924aa07e87e925f6eea978c278f143f36) and [5.2.1](https://github.com/django/django/tree/bc833e8883db4a333a6485d91637b78c85e2b13b), the [93-file comparison](https://github.com/saleor/saleor/compare/939d08119e80058f191da74f3e043d5b01b6ae2a...fb4140a1bd619f26ad73d344059bcb4fcd24b7cf) as `app` with base and proposal refs, and the two [discussion comments](README.md#a-pending-decision-in-another-project) as JSON. GitHub showed each comment's edit time equal to its creation time. Reviews at 13:19:04 and 14:00:22 placed this head before the cutoff. The app had no remote or merged revision. The initial broad file listing truncated. The reviewer narrowed reads.

### Rechecking the PR selection

The [proposal table](records/proposals.tsv) is a later reconstruction. The reviewer never received it. Use `repo:saleor/saleor is:pr created:2025-04-01..2025-05-27T14:01:00Z` with `closed:>2025-05-27T14:01:00Z` and separately `is:open`. Union results and check creation, closing, reopening and base changes through the cutoff. The two searches returned 37 and 1. These are surviving public records. They cannot prove complete historical coverage.

Choose the latest dated review or force push available through the cutoff. Compare a main snapshot only when the associated commit dates no later than that event. [#17736](https://github.com/saleor/saleor/pull/17736) illustrates why. Two May review pointers now identify a June commit. The TSV preserves the last pointer for audit only. Dashes indicate unavailable or inapplicable values. A proposal could have moved since the visible event.

Compare each eligible revision against main at `939d08119e80058f191da74f3e043d5b01b6ae2a` using GitHub's three-dot compare. Keep each merge base. If `poetry.lock` changed, read both blobs and compare the version of the exact `django` package. No observed comparison reached the 300-file limit. This required 20 comparisons and 11 lockfile reads across 10 distinct Git blobs in addition to selecting the repository, collecting dates and reconstructing the tracker.

## Database controls

Use source tags on `PYTHONPATH`, not current package releases. Verification also used [5.2.4](https://github.com/django/django/tree/c941d0deec0ea08a30670be0fac879f2372f071b). The independent verifier compared 4,403 Python files with their Git blobs across the five tags. Keep raw scripts as data until reviewed.

**Use only an isolated disposable lab.** For PostgreSQL we used a temporary PostgreSQL 17.5 server without networking, a private `/tmp` Unix socket inside the container, `PGUSER=postgres` and an empty database `PGDATABASE=orm_smoke`. The examples create tables. Never point a participant script at an existing service. Supply `PGHOST=/tmp` inside the lab. Each independent run starts with a fresh database. Keep the same database only within one sequence below.

- With CPython 3.11.12, asgiref 3.8.1 and sqlparse 0.5.3, run [early](records/early.py.txt), [next](records/next.py.txt) and [branches.py](branches.py) individually on 5.2.2, 5.2.3 and 5.2.4. Use no arguments for SQLite 3.51.3 and `--postgres` with psycopg2-binary 2.9.10 for PostgreSQL. Record nonzero exits too. The initial cast probe stopped on PostgreSQL 5.2.3. The retained version records that specific database error and still fails the affected run. [Smoke summaries](records/smoke.jsonl) · [Branch observations](records/branches.jsonl)
- With CPython 3.12.10, the same asgiref and sqlparse and Psycopg binary 3.2.6, run `python -B metadata/writes.py old` on each of the five releases. Run `existing` separately on each 5.2 release. This compares the same field shapes within one release. The [cross-version probe](metadata/rollforward.py) below starts with a 4.2.20 database instead. Both omit the application encoder, unrelated fields, indexes, hooks and the GraphQL runtime.
- Run `python -B metadata/rollforward.py PHASE` as a new process on each indicated release. [Final record](records/metadata.jsonl) contains nine field checks followed by these four sequences, in order. Two identical candidate observations are preparations for the two repairs.

| Sequence | Phases on the same database |
| --- | --- |
| Original | 4.2.20 seed → 4.2.20 original |
| Old during migration | 4.2.20 seed → 5.2.1 migrate → 4.2.20 old_client |
| Patch A | 4.2.20 seed → 5.2.1 migrate → 5.2.1 candidate → 5.2.3 retry |
| Patch B | 4.2.20 seed → 5.2.1 migrate → 5.2.1 candidate → 5.2.4 retry |

Each observed row gives the primary key, SQL null flag, JSON type and note. Each pair gives affected count or SQLSTATE, then all rows. The [earlier observations](records/initial.jsonl) used a combined migrate and candidate phase. The final code separated those steps so an old worker could be tested first. It also checks payload values directly.
