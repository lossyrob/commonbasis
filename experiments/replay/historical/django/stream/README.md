# Does an older check know when it needs help?

**The old check could have prompted a review of both proposals. It could not explain all of their consequences.** The five observations preserved by a maintainer changed together across the first proposal. Three changed at the later repair. None of them checked how the bulk caller stored a missing value or whether a conditional update selected the same row as a read. That distinction affects what a reviewer still needs to do.

## Which handoff could actually have happened?

The first two implementation commits were part of **one** [Django proposal, #19073](https://github.com/django/django/pull/19073). They landed at the same time on 22 January. The [commit associations](pulls.jsonl), [review revisions](proposal-commits.jsonl) and [merge metadata](pr.json) distinguish the proposed tree from main. So an intervening main-based review could not have warned the author of the second commit. Treat the earlier simulated handoff as a way of reviewing parts of a pending change. We have no evidence that anyone actually saw them separately.

We verified this after checking timestamps in the full replay. We [repeated the observations](proposal.jsonl) on the pending base, first commit and head. Their Django package trees matched the respective main trees exactly. Two other files differed, a workflow and unrelated settings documentation. All six additional runs returned the same observations. A credible intervention could inspect **the whole pending change** before review or check the resulting release afterward. Replaying an extra action between these two main commits would give the system a fictitious opportunity.

The [repair proposal](repair-pr.json) had [one commit](repair-commits.jsonl). We ran [four more checks](repair-check.jsonl) at its base and proposed head. The corresponding main trees had no file differences at all.

| Actual public review | Earlier observations changed across the review | What the separate comparison added |
| --- | --- | --- |
| #19073, base to proposed head | 5 of 5 | A bulk update no longer stored SQL NULL. |
| #19503, base to proposed head | 3 of 5 | The bulk update was repaired. A conditional update now missed a row. |

**What changed our reading.** Our first interpretation stressed the unchanged result between the two January commits. The fourth independent direction review pointed out that the appropriate comparison for dispatch is base to head. We checked both public proposals. Even if this retrospective probe had been available before January, neither proposal would have been quiet. The evidence supports a gap in the scope of a check. It does not demonstrate a missed review. The checks were written for this research after the fact. No historical reviewer is assumed to have had them.

## What moved within the history

A [maintainer](job.md) saw the earlier [Juniper review](originbox/delivery.md) with only the first commit and its history. The maintainer could choose a note or a program. They [kept five observations](originbox/keep/README.md) in a [2,455-byte program](originbox/keep/probe.py). The coordinator already knew the later results and prepared a [separate comparison](additional.py) for two behaviors from the earlier experiment. Those two observations cannot be credited to the maintainer. Both programs were [fixed](choices) before replay.

| Main history | Earlier maintainer's observations | Independent checks of other consumers |
| --- | --- | --- |
| Parent, before consolidation | Three nested writes have parent behavior. Two rewritten temporal expressions preserve the summary flag. | Plain None in a bulk update is SQL NULL. A JSON-null predicate picks the same row on read and update. |
| Consolidation, position 0 | All five change. This was the finding the maintainer inherited. | Both still agree with the parent. |
| Second commit, position 1 | **Nothing new in those five.** | Bulk update stores JSON null instead. The Python value is still None. |
| Positions 2 to 323 | No further change detected. | No further change detected. |
| [Repair #19503](https://github.com/django/django/pull/19503), position 324 | Three writes return to the parent values. Neither temporal result regains the flag. | SQL NULL is restored. The JSON-null branch now selects a row on read but none on update. |

The temporal check concerns metadata. The earlier author did not establish incorrect aggregate output. The independent checks use SQLite. Other backends and the completeness of these observations were outside this comparison.

## How many runs were necessary here?

The [plan](plan.md) set out four ways to select jobs. The owner described semantic triggers, so we did not invent an exact matcher for them. The three paths come from Juniper's review. We measured all 324 revisions after position 0. Each other schedule is a **subset of the same measurements**, not a separate optimized execution.

| Selection | Runs per program | Earlier program time | Independent program time | First independent change |
| --- | ---: | ---: | ---: | --- |
| Every first-parent commit | 324 | 122.29 s | 122.87 s | At the change |
| Any edit to one of three cited files | 12 | 4.49 s | 4.52 s | At the change |
| Also include the composite test directory | 21 | 7.87 s | 7.88 s | At the change |
| Last commit each UTC week | 20 | 7.52 s | 7.54 s | 12 commits later |

Every schedule included the last revision, the repair, by construction or a file match. The weekly delay of 292,193 seconds is the interval between recorded commits, not a real scheduler's latency. The three named paths picked up both consequential commits for the independent program. Eleven of those twelve runs had no new observation from the maintainer's program. This cannot establish that eleven reviews would be useless. The first of those eleven is the internal commit in #19073. Treating it as a separate opportunity would overstate what this replay can tell us about dispatch. Our counts are for Git positions, without treating commits as separately reviewed changes.

## Review and rerun

* [events.tsv](events.tsv) lists both starting points and the 324 first-parent successors. E, J and D mean the cited expression code, JSON field and expression documentation. C includes tests/composite_pk/. Result IDs resolve within each program's [observations](observations.json). No unsuccessful executions occurred in this replay. On the stored evidence, `python3 -B reduce.py` reconstructs [the measurements](measured.json).
* For full reproduction, use the [same disposable Python and Git setup](../REPLAY.md) with CPython 3.13.14, asgiref 3.8.1 and sqlparse 0.5.3. Review the pinned public revisions and scripts before running historical code. Work offline in a disposable copy without credentials. Use `python3 -B replay.py /absolute/path/evidence.git /absolute/path/venv/bin/python` to emit JSON lines. Each iteration materializes only the Django package and starts two fresh processes on local in-memory databases. To recompute tables, save that output and run `python3 -B reduce.py path-to-output` **in the disposable copy**. This replaces events.tsv and observations.json. Exclude elapsed times from equality comparisons.
* For the extra pending check, make the [proposal head](https://github.com/django/django/pull/19073/commits) and its history available in a copy of the bare repository. Run `python3 -B proposal.py /absolute/path/compare.git /absolute/path/venv/bin/python`. Compare with the matching three positions including the parent. For the proposed repair, fetch the [second proposal](https://github.com/django/django/pull/19503/commits) into that same copy and repeat the command with the additional argument `--repair`.
* The [explicit launch](launch.txt) used a fresh `gpt-6.2-sol` medium session about 10:37–10:39 UTC. Its assignment and available review were [frozen](frozen). The inherited GPT-6 family coordinator selected the follow-up, wrote the independent checks and judged results. Precise coordinator configuration, tokens per agent and charges are unavailable. A first local clone needed an explicit checkout because the bundle's branch was named before. No worker was started on an empty tree. Ten preliminary executions at five landmarks matched the full replay. The main run used 652 processes in 258 elapsed seconds including preparation. Ten further executions checked both proposals. The timings above cover program invocations only. No study clock implies a historical opportunity to intervene.
