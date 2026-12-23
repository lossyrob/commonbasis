# Choosing what a maintainer checks next

[Check for later objections](../recheck/README.md) · [Period 7 findings](../../factory/periods/07.md) · [Maintenance practice](../../../docs/maintenance-practice.md) · [Earlier migration study](../intake/README.md)

These offline exercises separate recovering the record, choosing an investigation and checking whether it matters. Each can succeed while the next one fails. Run from `experiments/replay` with Python 3.9 or later.

```sh
python3 -B -m attention.sweep --method area --budget 3
python3 -B -m attention.score
python3 -B -m unittest test_attention test_attention_recovery
```

The tests check the archived observations. They don't launch agents, a CLI, databases or a watcher.

The [follow-up with 19 bookings](../load/shifts.md) counts the decisions inside an inspection and checks what the next shift actually ordered.

[How much history should a returning maintainer read?](return_cost/README.md) measures calls, bytes and time for two recovery strategies and two batch sizes.

## Which proposal would get an inspection?

[The prototype](sweep.py) accepts [dated observations](windows.jsonl) and a fixed number of proposal inspections. Each line records the UTC cut, starting and ending main commits, migration areas touched on main, open work and unavailable heads. Each work row contains PR number, observation time, observed commit, count of paths shared with the main change, and migration areas touched. Pass another JSONL file with `--windows`. `snapshot` builds a row from a forward GitHub main comparison and a list of (number, observation time, tip, comparison) tuples. The adapter checks comparison bases and tip dates. The caller still has to establish when a proposal or change to main was observable. A commit date alone cannot do that.

| Method | Who gets attention first? |
| --- | --- |
| `recent` | Latest dated evidence of an open head |
| `files` | Most paths in common with the main change |
| `area` | A migration in the same Saleor app as a migration on main, then the files policy for remaining slots |

Break ties by most recent observation, then lowest PR number. One slot buys one proposed inspection, regardless of diff size. Omitted proposals and missing observations stay visible. The output cannot establish a conflict, priority for the organization or a reason to interrupt someone.

[Scoring](score.py) reads [a separate record of dependencies](dependencies.jsonl). For each overlapping app, consider only migrations added on each side. Remove every name referenced as a same-app parent. A remaining tip on **each** side is a reason to check integration. This narrow measure misses cross-app dependencies, replacements, older conflicts, run-time problems and unseen heads. A changed file outside the question may deserve its slot for another reason. The score counts heads, including alternative proposals for the same work.

### Recover the observations

- Start with the [38-proposal reconstruction](../intake/reproduce.md#rechecking-the-pr-selection). Keep the same 34 main proposals at both subsequent cuts. The first spans [May 27 to May 28](https://github.com/saleor/saleor/compare/939d08119e80058f191da74f3e043d5b01b6ae2a...0f5203fbd31b29348fbeb08a81939518ea70329d), the second [May 27 to May 30](https://github.com/saleor/saleor/compare/939d08119e80058f191da74f3e043d5b01b6ae2a...bd11af3ea0a496febb937759cbe59bb9cb7b90f4). Keep closure and reopening events only through each cut. Three and seven were closed respectively.
- Three earlier comparisons use the seven days before midnight UTC on June 1 and December 1, 2024 and March 1, 2025. We picked all three dates before retrieving their outcomes. This is retrospective selection. Even a later retargeting excludes that proposal to avoid guessing its former base. For example #17424 was excluded from March for a June change and also had no usable March observation. Repeat the [two searches](../intake/reproduce.md#rechecking-the-pr-selection) for proposals created in the preceding 60 days through each cut. Drop ambiguous target histories and incomplete timelines (1, 1, 2), and other bases (6, 6, 2). The remaining open proposals include 12, 3 and 4 without usable head evidence.
- Select the latest dated review commit or force-push target known at the cut. Exclude the head if absent or committed after that observation. This is a lower bound on available evidence. A normal push can go undetected. The historical search can miss a closed and later reopened proposal. Do not give a participant a future closing date or later revision.
- For each archived row, retrieve `repos/saleor/saleor/compare/MAIN...TIP` at those exact SHAs. For main use `FROM...MAIN`. Preserve the proposal's own merge base. Take both previous and current filenames on rename. The area adapter recognizes numbered Python files under `saleor/APP/migrations/`. For each area match, take complete added migration files, parse literal same-app dependencies without executing the patch, and key the two maps by filename stem. Missing patches, unsupported expressions and capped comparisons need separate investigation.
- For example, compare the tax migration at [the earlier proposal](https://github.com/saleor/saleor/compare/0f5203fbd31b29348fbeb08a81939518ea70329d...08afa3c69bf9b9cf914cb7c9a018097d793f3953) with [the later join](https://github.com/saleor/saleor/blob/e666e671e4409858a2b4b7b1edf57a775cf47557/saleor/tax/migrations/0011_merge_20250530_0929.py). For the March control the [checkout migration](https://github.com/saleor/saleor/blob/c9b7f900bf7af928f688895c0df7fec1e7a1cbe0/saleor/checkout/migrations/0076_checkout_save_billing_address_and_more.py) already depends on the new merge node.

## Recover a return after downtime

[The reader](recovery.py) accepts a verified read function and the prior full `view --limit 1`. It assumes the same project, destination and continuous append-only history on schema 4. A pin alone cannot establish continuity after a restore. The callback takes CLI arguments as separate strings, returns decoded objects and raises on errors. Keep outputs private. These records can contain original sources.

1. Read a new full view. If its revision changed, read history at that pin, including intermediate reversals. Also read it when a dependency cites an earlier version, even if no new revision arrived. Otherwise skip the transfer on a quiet revision.
2. Account for each intervening event. Page the inbox if there are arrivals. Its own cutoff can be later, so trim to the fresh view. Read **all** pending pages at the view pin even on a quiet return. Fail on inconsistent event counts. The helper advances no checkpoint.
3. `events` preserves chronology. Adjacent revisions alone cannot prove an atomic group. `affected_claims` lists direct changes and `pending` keeps open reports. `focus` suggests three investigations by default, groups challenges with the premise and includes the claim text for recorded work or decisions reachable by `depends_on`. It reports how many questions remain. Use `view.claims[ID].change.claim.id` for a claim ID in the original view.
4. Begin with current work and decisions. Follow each dependency at the exact revision it cites. Each path is listed from the premise back to the consumer. Compare the earlier statements in `earlier` to today's `statements`. One group can include many decisions. The budget bounds groups, with no limit on reading or investigation time. With no open challenge, only consumers citing an older version get priority over pending reports. If the plan caught up during the same absence, its new publication stays visible in the interval. A version difference means “check whether this still applies”. It can be deliberate. Check applicability in the receiving plan and the latest owner record. A missing link, unresolved work after a review, or unrelated urgent note can escape this ranking. Persistent challenges can crowd out new items. There is no automatic hold, contact, authorization or publication.

[Optional integration exercise](exercise.py) with an explicitly selected trusted executable. This creates a temporary SQLite project, sets its own home and verifies the local destination. It writes synthetic data there only. Use `--sets` only with a build supporting [#119](https://github.com/lossyrob/simplex/pull/119).

```sh
python3 -B -m attention.exercise /absolute/path/to/simplex --pages
python3 -B -m attention.exercise /absolute/path/to/simplex --pages --sets
```

The second run corrects a separate prerequisite **between** preview and publication. Both runs recover two publications with no new arrivals, follow the correction two links to an unchanged action, exercise pagination and leave a concurrent arrival for the next pass. A later change drops the dependency. One plan still uses its earlier version. The exercise checks that the reader suggests the right plan and then stops suggesting it when both switch. Omit `--pages` for a short smoke test.

The [offline test](../test_attention_recovery.py) also starts *after* the designs diverge and introduces the challenge during the reader’s absence. It follows a plan through a proof back to an earlier revision of that same plan. Additional controls include an unrelated mention, missing link, reversal, unresolved earlier arrival, resolved challenge, changed project, invalid cursor and inconsistent cutoffs. The tests cannot tell whether an operator actually changed course.

## Would a different check expose a different failure?

[The optional PostgreSQL lab](workers.py) uses just the field shapes needed to contrast two write paths. The [observations](observations.jsonl) are synthetic. Each row in a readback is ID, quantity, first name, public SQL-null flag and JSON type, private SQL-null flag and JSON type, both payloads as text, and price override. IDs 1–3 vary public metadata, IDs 4–6 private. Each trio begins with SQL NULL, JSON `null` and a populated object.

Reproduce only on a fresh disposable [disconnected PostgreSQL lab](../intake/reproduce.md#database-controls). Use a private Unix socket in `/tmp` **inside the container**, database `simplex_attention`, no network, no existing data and no deployment credentials. We used PostgreSQL 17.5, CPython 3.12.10, psycopg binary 3.2.6, asgiref 3.8.1 and sqlparse 0.5.3. Run `python -B attention/workers.py PHASE` in separate processes against that same temporary database.

| Phase | Django | What changes |
| --- | --- | --- |
| `seed` | 4.2.20 | Create the nullable table and six rows |
| `before` | 4.2.20 | Exercise original clients before migration |
| `migrate` | 5.2.1 | Apply the two field alterations |
| `old` | 4.2.20 | Exercise original clients against the new schema |
| `new` | 5.2.1 | Exercise upgraded clients against the new schema |

Each write runs against a pair, rolls back and checks the starting rows. `omitted` changes quantity and includes existing metadata in the write. `supplied` merges a new entry first. `narrow` removes metadata from the write list. `name` changes first name while rewriting both metadata columns. The models omit the full migration graph, custom encoder, authentication, application hooks, GraphQL path, worker fleet and production data. None of the probes establishes that a deployed database contained JSON `null`.
