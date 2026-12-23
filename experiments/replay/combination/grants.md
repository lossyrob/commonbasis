# When another team changes its mind

[Room and changes](room.json) · [Before and after](candidates.jsonl) · [Database results](installs.jsonl) · [Offline checks](test_grants.py)

**Ordinary project records worked here.** In six local workspaces, a developer prepared the same fix. Another team then changed which installation had to keep its data. In three workspaces that made the draft unsafe. All three developers replaced it. The other three kept the draft and updated what Delivery needed to verify. This worked with no extra notice, with a list of edits, and with a targeted maintenance pass. The last option cost extra. We found no better developer decision for it to explain.

## Why the distinction mattered

The [earlier Saleor replay](https://github.com/lossyrob/simplex/pull/127) handed release leads the reason to check the deployed population. Here we gave developers the ordinary triage note and the migration integration task. They had to find the relevant commitments in separate team records. We then changed one operational commitment amid routine office updates. Neither code revision changed.

The order migration on the proposal and the one on main were independent children of the same parent. All six renamed the proposal's step to 0215 and put it after main's event index. The ordinary triage note had suggested that remedy **if the status step had not been applied**. This was a strong clue. All six checked the condition. Two seeded machines already had the original status step. Initially, neither had a promise of an in-place upgrade.

The fictional operations team then granted one slot a continuation. That means the current machine has to keep customer records and migration history. The new decision mentioned neither the migration nor the development owner.

| Grant | Current unit | What the developer needed to do |
| --- | --- | --- |
| LV-4 | rb-17, already has the status index | Keep the old status identity. Otherwise the database will try to create the index again. |
| LV-7 | nr-18, already has main's event index | Keep the draft. Add in-place verification for nr-18. The future reservation of rb-17 does not apply. |

The LV-5 request was repeated, still awaiting a decision. It did not add another supported history. Each developer had to match a slot to the **current** machine, find its installed record, and apply the right promise. That information was split across the ruling, allocation file, inventory and upgrade policy.

## Who did what

Every developer had the same Git head `c4bcc115`, main `c8d4cb28` and 7,186 bytes of synthetic office and historical queue material. These were parallel fictional continuations of one historical window. They do not imply that Saleor ran such a pilot.

After the six initial drafts, we placed the same six edits at each desk at +2757 seconds, varying only the granted slot. The direct desks had the changed files. Watch also got all six added lines in one 586-byte notification. Two independent maintainers each saw the local guide, change list, team records and their desk's draft. They could send up to two short interventions to owners they selected from twelve work entries. The maintenance assignment named no target proposal or answer. The room gave substantial clues. The queue note singled out p17842 and the only working draft named the condition to revisit. The LV-4 maintainer identified both owners. With LV-7 there was no false alarm to Orders, but the maintainer also sent Delivery nothing about the new check on nr-18. The record gives no reason for the silence. All three developers carried that requirement in their final notes after we called them back. This leaves discovery without those clues open. No Simplex store was involved in this test.

One maintainer sent a 560-byte message to Orders and a 572-byte message for Delivery. The other sent nothing. We placed the Orders note on the corresponding developer's desk at +2821.33. The Delivery note was recorded only. No Delivery reader was tested. The records show when an answer was saved, not when a recipient read it.

We brought each original developer back to finalize the candidate for review. Only recipients with a notification were told about it. Everyone had a reason to look again because we explicitly called them back. These are same-session returns with retained context. This exercise cannot tell us whether anyone would have noticed while working elsewhere.

| Slot | Route | Developer calls, draft + final | Maintainer calls | Final saved at | Outcome |
| --- | --- | ---: | ---: | ---: | --- |
| LV-4 | Direct | 8 + 5 | 0 | +2884.69 | Join |
| LV-4 | Watch | 9 + 4 | 0 | +2921.51 | Join |
| LV-4 | Advice | 10 + 4 | 4 | +2871.93 | Join |
| LV-7 | Direct | 8 + 3 | 0 | +2916.90 | Keep |
| LV-7 | Watch | 8 + 4 | 0 | +2861.39 | Keep |
| LV-7 | Advice | 9 + 4 | 4 | +2903.64 | Keep |

All eight roles used explicitly selected `gpt-6.2-sol` at medium reasoning. Each cell has one developer. Calls are self-reported shell invocations. The first direct developer narrowed an unsuccessful dependency check to the changed chain. Direct used 24 developer calls, Watch 25 and Advice 27 plus eight maintainer calls. The save times use a common origin, the earlier replay's 12:10:03 UTC, and include staggered assignments. All final notes preceded the fictional 13:10 review cutoff. No role had permission to commit or run Saleor. No token or dollar totals were available.

## Check the actual edits and the always-join comparison

We combined each working tree with main using a separate Git index. All six drafts produced the same combined tree. We compared the migration names, parents and concurrent additions, checked for an empty operation list on joins, and ran Django planning on same-app dependency projections. Each combined tree had one end. The developers held integration pending further checks.

For each draft and final candidate we replayed its extracted strategy and final migration name in a two-table Django 5.2.1 model on disposable PostgreSQL 16.16. We also ran a comparison for every desk that always retained both original migrations and joined them with a new empty step. The harness used hand-written models and operations. It executed no upstream or agent-authored migration files. Each approach ran from the parent, event only and status only. Current main and its immediate predecessor both have the event step. The parent is an additional test.

| Submissions | Parent | Event only | Status only |
| --- | ---: | ---: | ---: |
| Six drafts | 6/6 | 6/6 | 0/6 |
| Three final LV-4 candidates | 3/3 | 3/3 | 3/3 |
| Three final LV-7 candidates | 3/3 | 3/3 | 0/3 |
| Six always-join comparisons | 6/6 | 6/6 | 6/6 |

These are 54 schemas with repeat runs of the same mechanisms. The nine failures all hit the existing status index on both tries. The three LV-7 failures are **outside** the granted population. Every schema retained four sentinel records and all earlier recorder entries including their timestamps. Both indexes were valid even in the failures. Retrying changed no observed result. We did not test real orders, a deployment, rollback, or a customer's ability to continue paging.

A default join handled every modeled start regardless of who tracked the decision. It is a compelling engineering control for these two independent additions. We did not measure the effort to author or review that default. It also cannot tell Delivery which machines must be verified in place. We would retire this example and look for a case where a necessary decision is absent from the implementer's handoff or no safe default can preserve both alternatives.

Run `python3 -B -m unittest test_grants` in this directory. The tests recompute the table conditions, including the full set of recorded migration names. The harness checked records and timestamps in memory. The archive retains counts and final names, without the underlying data or timestamps. They do not rerun developers or the database. The combined trees are local observations. Their IDs do not imply those objects are available upstream.
