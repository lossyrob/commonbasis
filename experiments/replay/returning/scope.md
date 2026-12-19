# A new assignment with no new upstream warning

[Period 3](../../factory/periods/03.md) · [Why a later inbox scan helped](README.md) · [Public case and executable checks](../intake/README.md) · [Question recorded before the comparison](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20553236)

**A reader could be fully caught up on Django tickets and still need to reopen an old one when asked to review a downstream upgrade.** The ordinary ticket index supplied enough information to find the lead. We found no advantage here to copying every ticket into Simplex.

## What was at stake

[Saleor #17626](https://github.com/saleor/saleor/pull/17626) combined an upgrade from Django 4.2.20 to 5.2.1 with schema changes. A [customer update](https://github.com/saleor/saleor/blob/fb4140a1bd619f26ad73d344059bcb4fcd24b7cf/saleor/graphql/account/bulk_mutations/customer_bulk_update.py#L541-L556) could write metadata even when a customer did not ask to change it. A Django ticket about writing null values mattered to the migration decision. The [earlier engineering check](../intake/README.md#what-changed-the-timing) found a reason to check existing workers **before migrating**, even if the later application upgrade waits.

We staged a new responsibility at 14:01 UTC on May 27, 2025. Someone covering upstream activity now has to decide what to check downstream. The [same head](../intake/reproduce.md#ticket-snapshots) was already under review at 13:19:04 and again at 14:00:22. The PR had been open since April. No evidence establishes that anyone actually changed roles at our cutoff.

## Which method exposes the report?

The 41 Django histories numbered 36382–36422 span the [same public sample](../intake/reproduce.md#ticket-snapshots) used by the earlier reviewer. Forty tickets existed at the assignment. That reviewer [already found the problem](../intake/records/review.txt). We knew the answer. This exercise tests access to the evidence.

| Where a reader starts | Ordinary records available at 14:01 | Staged project on PR #95 | Could this route expose the two relevant reports? |
| --- | --- | --- | --- |
| Changes since midnight UTC | 8 changed or new tickets | 8 receipts after 45 | Yes, both |
| Changes since 14:00:21 | No changes | No receipts after 53 | Neither |
| Same later starting point, checking again just before merge | 3 changed or new tickets | 3 receipts after 53 | Neither |
| Reopen the full set at 14:01 | 40 current rows | 53 receipts including older versions | Yes, both. Both also appeared on the first 20-thread page in this particular ordering. |

The last row avoids an easy mistake. A quiet interval can be useful information for a continuing duty. It says nothing about which past assumptions apply to a new one. An earlier check that already connected the same migration, caller and worker to this evidence could be reusable. We had no such record in the staged handoff.

**Cross-check on timing.** A second reader reconstructed the histories forward, matching all 40 reviewer snapshots and the five sets of index counts. Neither target was edited or mentioned by number in this sample between the earlier 13:19 review on May 27 and merge on May 28 at 13:22:54. From 14:00:21 the affected IDs were 36382, 36411 and 36422. One ticket changed twice. Our three receipts describe three changed snapshots. The calculation cannot account for activity outside the cohort or sources absent from the recovered histories.

## Reopening the decision cheaply

We tried a question suggested by the [downstream diff](https://github.com/saleor/saleor/compare/939d08119e80058f191da74f3e043d5b01b6ae2a...fb4140a1bd619f26ad73d344059bcb4fcd24b7cf). Which reports mention the field types declared in these migrations?

1. All 30 added migration files together had 71 `models.JSONField` and five `models.ManyToManyField` calls. An independent syntax check confirmed the counts.
2. Looking for either field name as a whole word in the 40 titles returned just [Django #36419](https://code.djangoproject.com/ticket/36419). Its first visible comment in this snapshot referred to [#36418](https://code.djangoproject.com/ticket/36418). The full CLI history produced two versions of #36419. They refer to the same upstream ticket.
3. Following that reference meant opening two ticket files totaling 10,516 bytes. The ordinary title and status index was 6,514 bytes. All 40 files plus the index totaled 143,549 bytes. All three pages of the project view returned 36,111 bytes **before** opening source files. These are serialized sizes, not model usage. The CLI returns additional provenance and history.
4. The [proposal table](../intake/records/proposals.tsv) records [#17642](https://github.com/saleor/saleor/pull/17642) staying on 4.2.20. A lockfile edit alone gives no reason to apply the 5.2.1 upgrade check to that snapshot. The Driver opened both pairs of lockfiles. The Django entry changed from [4.2.20](https://github.com/saleor/saleor/blob/939d08119e80058f191da74f3e043d5b01b6ae2a/poetry.lock) to [5.2.1](https://github.com/saleor/saleor/blob/fb4140a1bd619f26ad73d344059bcb4fcd24b7cf/poetry.lock) for #17626 and stayed at 4.2.20 in the [base](https://github.com/saleor/saleor/blob/de7d9b06cff967a65cb17b608c827be7fe005b25/poetry.lock) and [proposal](https://github.com/saleor/saleor/blob/6a30d7981c0f0a860fc616b479bcd2210c913f6f/poetry.lock) for #17642. It gives no general clearance for shared schema changes.

Searching for `metadata` alone in the titles found nothing. Selecting only the six open 5.2 tickets at 14:01 also missed both. The first was closed and the second carried `dev`. A continuous watcher might have seen #36418 before it closed on May 26. These snapshots skip that interval. We chose field names with hindsight after inspecting the reports. This is a possible route back into the evidence, with no estimate of how often a reviewer would choose it or how many irrelevant results it would produce elsewhere.

## Reproduce from saved public records

Use the [existing ticket recovery instructions](../intake/reproduce.md#ticket-snapshots) for 36382–36422. Save the complete JSON from the [GitHub comparison API](https://api.github.com/repos/saleor/saleor/compare/939d08119e80058f191da74f3e043d5b01b6ae2a...fb4140a1bd619f26ad73d344059bcb4fcd24b7cf) as `comparison.json`. From `experiments/replay` run

```sh
python3 -B -m returning.scope pages comparison.json
python3 -B -m returning.scope pages comparison.json --binary /path/to/simplex
```

[The script](scope.py) uses five UTC snapshots. Start at midnight on May 26, then midnight, 14:00:21 and 14:01 on May 27, then 13:22:53 on May 28. Compare the selected fields, description and visible comments. Ignore unchanged records. Output includes the staged event counts even in the offline calculation. Recovered pages can change over time.

With a trusted local view-capable binary, the script creates a disposable SQLite project. It submits the index line, relative snapshot path and digest once per changed ticket per cut, in ticket order. No inferred relationships. The temporary source files remain available throughout. We paid for extraction and staging, including **56 submissions** for 41 distinct IDs. There is no live issue importer here. [Measured results](records/scope.json) include the second PR build. The two proposal revisions `736c4d3` and `b1814d9` and merged `ec868f0` gave the same counts, matches and byte sizes. An ordinary issue system already has its own maintenance costs. We measured neither those costs nor human triage time.
