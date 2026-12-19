# From an upstream report to a pending upgrade

[Period 2](../../factory/periods/02.md) · [Handoff through the CLI](handoff.md) · [Reproduce the checks](reproduce.md)

A common question has two different owners. An upstream maintainer decides whether a report needs its own fix. A downstream engineer decides which combinations of data, workers and schema may safely coexist. Closing the first question can leave the second one open.

## A pending decision in another project

On 27 May 2025 at 14:01 UTC [Saleor #17626](https://github.com/saleor/saleor/pull/17626) was proposing Django 5.2.1 in place of 4.2.20. The [April](https://github.com/saleor/saleor/pull/17626#issuecomment-2815325387) and [May](https://github.com/saleor/saleor/pull/17626#issuecomment-2912470850) comments explain an expected compatibility failure. Old tests wrote null metadata deliberately. The [workflow](https://github.com/saleor/saleor/blob/fb4140a1bd619f26ad73d344059bcb4fcd24b7cf/.github/workflows/test-migrations-compatibility.yml#L73-L95) applies proposed migrations and runs the base tests. There were also two distinct questions about supported workloads.

- **Will metadata be a mapping?** The [migration](https://github.com/saleor/saleor/blob/fb4140a1bd619f26ad73d344059bcb4fcd24b7cf/saleor/account/migrations/0087_alter_address_metadata_and_more.py#L30-L53) makes the column non-nullable and supplies a default object. SQL NULL and JSON `null` are different database values. Both can read as Python `None`, on which [these accessors](https://github.com/saleor/saleor/blob/fb4140a1bd619f26ad73d344059bcb4fcd24b7cf/saleor/core/models.py#L80-L126) cannot call `.get()`.
- **Can a request that never meant to edit metadata still write it?** The [customer update](https://github.com/saleor/saleor/blob/fb4140a1bd619f26ad73d344059bcb4fcd24b7cf/saleor/graphql/account/bulk_mutations/customer_bulk_update.py#L392-L455) copies an existing customer. When a metadata input is absent the corresponding update can be skipped. The [batch field list](https://github.com/saleor/saleor/blob/fb4140a1bd619f26ad73d344059bcb4fcd24b7cf/saleor/graphql/account/bulk_mutations/customer_bulk_update.py#L541-L556) still includes both metadata columns. This file was identical at base and head. A [blank field](https://github.com/django/django/blob/5.2.1/django/db/models/base.py#L1694-L1700) can pass ordinary field validation with an empty value.

A [fresh reviewer](records/review.txt) found [Django #36419](https://code.djangoproject.com/ticket/36419), connected the upstream write behavior to this caller and asked for populated-data and rollback checks. They continued the framework work while questioning the combined schema change, kept a plugin configuration question separate and declined to infer exposure from another upstream report alone. They also asked for CI evidence before excusing the old tests. The [task](review.txt) supplied the proposal, two human comments, both Django releases and a shelf of 40 upstream tickets. It named no ticket, caller or expected failure. This was a retrospective review with useful context already placed nearby. We have no evidence about which records the actual maintainers consulted.

### What changed the timing

[Initial probe](records/initial.jsonl) · [Independent check requested by verification](metadata/rollforward.py) · [Final observations](records/metadata.jsonl)

Seed an original table with one SQL NULL, one deliberate JSON `null` and one object. The migration replaces the SQL NULL with `{}`. The other two values survive exactly. Change a note on the row with JSON `null` and the healthy object together. Include the unchanged metadata in the batch, as the proposal does. This reduced model runs `full_clean()`, then checks both stored notes and values after each attempt.

| Worker | Schema | Notes changed in the mixed batch | What happened to the JSON null |
| --- | --- | ---: | --- |
| 4.2.20 | Original | 2 of 2 | Became SQL NULL |
| 4.2.20 | Migrated, before new workers write | 0 of 2 | Constraint rejected the statement with SQLSTATE 23502 |
| 5.2.1 | Migrated | 2 of 2 | Still JSON null |
| 5.2.3 | Migrated after 5.2.1 | 0 of 2 | Same constraint failure |
| 5.2.4 | Migrated after 5.2.1 | 0 of 2 | Same constraint failure |

Updating the note alone on the same pair worked throughout. Including metadata on a pair of objects worked after migration. Separate [single-row checks](metadata/writes.py) on the migrated schema show why an ordinary save test is insufficient. Django 5.2.1 rejected a plain `None` on save but accepted it in a batch as JSON `null`. The database enforced its SQL constraint in both cases.

**Implication for the reviewer.** Keep testing the framework upgrade separately. Before the first migration, check the old workers that might still run during rollout or rollback. Inventory top-level JSON null separately from SQL NULL, trace reachable writes and test both versions with representative data. Check the rest of each batch too. A successful new worker alone would have hidden the earlier risk. A later patch changes the failure mode again. The old-worker control brought the request forward from the Driver's initial patch-upgrade recommendation. The independent May reviewer had already requested compatibility checks.

No Saleor application run, populated customer dataset, actual rollout or incident was observed. We supplied the JSON null deliberately. We haven't established how often, or whether, normal use can create such data. Later releases test the reasoning with hindsight. Three later lockfile edits still pin 5.2.1 on [June 12](https://github.com/saleor/saleor/blob/7d9754447eef0f490bdb1292d69249ae1461a450/poetry.lock), [July 4](https://github.com/saleor/saleor/blob/e60ad19f0c9be6899bad2c581db7b894fc0e5651/poetry.lock) and [July 9](https://github.com/saleor/saleor/blob/41b751454f72f34ed1f0095305c65700502a053c/poetry.lock).

## Who would know to look?

The ordinary reviewer had the reports. What would a project selecting its own review material have found?

**Upstream.** Among the 40 reports in the May snapshot, 15 were open. Restricting attention to the six open reports labeled 5.2 would have missed both the [first report](https://code.djangoproject.com/ticket/36418), closed as invalid, and the accepted #36419, still labeled `dev`. The latter was still `dev` at normal severity a second before the proposal merged on May 28 at 13:22:54 UTC. Its version changed on June 5. The filter is hypothetical. We have no measured rate of missed reports.

**Downstream.** We chose Saleor knowing the overlap. For that repository [38 proposals](records/proposals.tsv) created since April 1 were open by the cutoff. Of 34 aimed at main, we could place 20 snapshots by dated reviews or force pushes. Eight touched the lockfile. Comparing the resolved Django pin with each proposal's own merge base identified just #17626. [Another lockfile edit](https://github.com/saleor/saleor/compare/de7d9b06cff967a65cb17b608c827be7fe005b25...6a30d7981c0f0a860fc616b479bcd2210c913f6f) left Django at 4.2.20.

That cheap comparison can narrow where to read. It leaves 14 main proposals without a dated snapshot and four other branch targets outside the comparison. It cannot establish the latest tip, applicability to code with an unchanged dependency, the right recipients or whether someone saw a warning. The seven unchanged pins are exclusions for this question alone. None establishes an unnecessary human interruption.

## What ordinary triage could already do

We began with [the June duplicate decision](../../factory/periods/01-django.md). These Django tasks ran separately from the May review. No participants got the later 5.2.4 sources.

1. At 22:07 UTC on June 10, the [desk](desk.txt) had 40 consecutive reports with two open and unreviewed. The [reader](records/desk.txt) found [#36445](https://code.djangoproject.com/ticket/36445) and the earlier plain-null repair, kept [#36453](https://code.djangoproject.com/ticket/36453) independently actionable and asked a validator maintainer for clarification on [#36452](https://code.djangoproject.com/ticket/36452) without a release hold.
2. At 19:00 UTC a separate [engineer](prepare.txt) had [already held deployment](records/early.txt) pending usage and backend checks. A [successor](takeover.txt) saw the same work with the tracker advanced to 22:20, after the duplicate closure and before the reporter's challenge. The [successor](records/next.txt) cited the closed report, added four assertions, preserved the prior repair and identified who could proceed. #36447 had also moved from new to assigned in the index. Automatic approval review blocked an additional concurrent control reader under the worker limit. No substitute was run. The earlier script is a technical baseline. We cannot attribute the successor's choices to the new ticket alone.

**Every one of the [12 smoke runs](records/smoke.jsonl) exited 1.** The failures changed. On SQLite and PostgreSQL the original eight checks passed 7/8 at every version. The expanded twelve passed 11/12, 10/12 and 11/12 respectively.

| Behavior | 5.2.2 | 5.2.3 | 5.2.4 |
| --- | --- | --- | --- |
| Plain `None` batch writes SQL NULL | Fails | Passes | Passes |
| Explicit typed JSON null survives batching | Passes | Fails | Fails |
| Conditional update follows the intended branch | Passes | Fails | Passes |

A [separate probe](branches.py) updated two rows and read the correct predicate on every release. The 5.2.3 write took the wrong branch. In a cast variant SQLite stored zero and PostgreSQL raised 22023. The third row stayed untouched. [Recorded branch effects](records/branches.jsonl) · [Django 5.2.3](https://docs.djangoproject.com/en/5.2/releases/5.2.3/) · [Django 5.2.4](https://docs.djangoproject.com/en/5.2/releases/5.2.4/)

A release owner can retire the *tested conditional* concern at 5.2.4 while a user of explicit JSON null still needs a check. A failed job and a related issue are both too coarse to carry that distinction.
