# How much work fits in three inspections?

[When do readers learn about a new revision?](../timing/README.md) measures retrieval before anyone decides which work to inspect.

[Did the repair work in time?](clock.md) follows a different shift with measured deadlines, a rejected order and a late loss of access.

**One disputed test led to 15 open rollout decisions.** In the large case an unrelated permit due within the hour appeared second in the reader's list. Finishing the first group before moving on would put the permit **16th** even with free deduplication and a free check for completed work. The table measures possible workload. In the [two-shift exercise](shifts.md), all four leads ordered the three urgent actions, including the unaided lead. Reading was untimed and the exercise cannot establish whether the orders would have arrived before the deadlines.

## First return

[The reader](../attention/recovery.py) groups challenges by proof, lists paths to the plans that rely on it and then presents the remaining pending receipts in arrival order. Each triple below gives cumulative counts after one, two and three such groups. References count one per dependency path or stand-alone ticket receipt. Open decisions count each active ticket once. The last four columns locate the permit, counting from one.

| Case | References | Open decisions | Permit group | Permit decision | Oldest open | Most recent |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| small | 2/3/4 | 1/2/2 | 2 | 2 | 1 | 4 |
| medium | 7/8/9 | 6/7/7 | 2 | 7 | 1 | 9 |
| large | 16/17/18 | 15/16/16 | 2 | 16 | 1 | 18 |
| copies | 16/17/18 | 15/16/16 | 2 | 16 | 1 | 18 |
| proposals | 46/47/48 | 15/16/16 | 2 | 16 | 1 | 18 |
| proofs | 16/32/48 | 15/15/15 | 4 | 16 | 1 | 18 |
| late | 16/17/18 | 15/15/15 | 4 | 16 | 18 | 1 |
| replies | 16/17/18 | 15/15/15 | 11 | 16 | 18 | 1 |
| combined | 46/92/138 | 15/15/15 | 13 | 16 | 18 | 1 |

- Each site independently decides whether to switch writers. Its rollback requires v7 to read v8 files, index and journal. The files test actually ran v8 twice. The first three cases have 1, 6 and 15 open linked sites. East originally used the same tests, but its owner has independently verified all three reads and completed rollout. Seeing East still incurs a lookup. West has the same requirement in prose only. Even the full group list misses West on both passes.
- Relative to large, four reports of the same error add three pending receipts with no extra group (copies). Three alternatives per site add paths to the same decisions (proposals). Errors on three different tests spend three groups on the same set (proofs).
- In the first six cases the permit predates the absence. Moving it behind two owner reports (late) pushes it to group four. Increasing the number of owners who have paused and queued a retest from one to eight (replies) pushes it to group eleven. Verification remains due for each. Repeating the pause request would be redundant. Combined adds the copies, alternatives and three disputed tests to replies.
- Each run injects a correction to a separate archive proof **after** the first fresh view, before the inbox read. All nine first passes exclude it. All nine next intervals recover exactly one event. Restoration now requires investigation and its proof sorts first by ID. Each permit moves back one more group and one open decision. Ticket activity order stays the same.

## Comparison and limits

The fixture records direct activity on ordinary tickets as it creates them. Oldest open uses first ticket event, most recent uses last direct update. Neither propagates test activity to every ticket. Each gets one ticket per slot. For a second comparison, traverse the reader's groups in order, flatten paths in returned order, and count the first occurrence of each open ticket against the same decision limit. All methods get the same ticket identities and owner states for free. Only this fixture guarantees that one scope is one decision. The pending East receipt and its independent verification are separate facts.

Across first returns the permit makes the first three groups in **5 of 9** cases, the first three distinct decisions in **1 of 9**, oldest open's first three in **6 of 9** and recent's in **3 of 9**. The timing split is constructed. In large, the first three decisions under these orders expose 3, 3 and 2 affected tickets respectively. Only oldest open reaches the permit and West. A maintainer could scan ahead, change order, resolve several sites with one shared retest or need multiple checks per ticket. There is no evidence of elapsed effort, actual interruption, delivery, or a superior policy. The [follow-up](shifts.md) capped adviser inspections and checked the resulting orders.

## Reproduce

From `experiments/replay` using Python 3.9 or later, score the [archived projections](observations.jsonl) and run the offline regressions.

```sh
python3 -B -m load.score
python3 -B -m unittest load.test_load
```

For the optional [SQLite lab](exercise.py), supply a trusted schema 4 build explicitly. Each run creates and removes fresh temporary homes under the working directory. It passes a minimal environment, uses the local backend only and checks the newly created project and destination. Use a disposable scratch folder with the replay directory on `PYTHONPATH` to keep all temporary files outside the repository.

```sh
python3 -B -m load.exercise /absolute/path/to/simplex --case small
python3 -B -m load.exercise /absolute/path/to/simplex
```

Each JSON line records parameters in the order shown in [the case table](exercise.py), ticket states and orders, then two cuts. Each cut retains event cutoff, interval and pending counts, ordered ticket references and compact JSON sizes of the reader's three focus budgets. No account or receipt IDs are archived. The [score](score.py) labels affected tickets independently of the returned paths. It prints cumulative references, open, affected and queued counts, permit ranks, affected tickets absent even at exhaustion and affected counts at equal decision budgets.

**Overhead.** CPython 3.9.6, macOS arm64, CLI commit `ae59b9dd3a9addcd86990adb29b9560b581235b0`. Nine measured projects used 816 setup calls (1,014,915 stdout bytes), nine concurrent writes (4,888), 27 first reads (354,916) and 27 second reads (337,341). Each return read view, inbox and pending reports once. Focus sizes at three groups ranged from 1,262 to 27,780 bytes on first return. These sizes describe derived subsets and add no CLI transfer. Sizes may vary by environment. Excluded from totals were exploratory checks, one small smoke run and one combined recheck. The recheck matched the archived cuts, orders and states. The implementation agent inherited the session settings. Exact model variant, reasoning effort, token counts, cost and human time are unknown.
