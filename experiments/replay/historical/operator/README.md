# When both suites pass and the release report is wrong

[Personal pilot #84](https://github.com/lossyrob/simplex/issues/84) · [Reproduce the evidence](REPLAY.md) · [Versioned sources](source.jsonl)

An engineer correctly sent two environments to their next review. Another engineer's pending scheduler offered the same two slots, under a heading that put both on Strimzi 0.46.1. One environment was eligible **only because its target had changed to 0.47.0**. The scheduler could even request unnecessary work to resolve a version conflict. Five combinations of submitted changes passed both suites with this problem. All five authors warned about the pending report.

**The useful distinction is between a qualified warning and a verified change to the other work.** Keep the consumer's decision open until the right behavior is demonstrated there. On this small project, reading pending branches was enough to expose the issue. This study provides no evidence of an incremental benefit from a shared store.

## What changed under this team

The public source snapshots and release order are real. The work orders, local history, inventories and release choices form a rehearsal. Each engineer inherited earlier work in its original form. An operator here is a piece of software that watches a group of Kafka deployments. A human coordinator is deciding which groups to review next. Keep Kafka versions fixed. A known incompatibility holds the group, and missing evidence requires inspection.

| Stage | What actually changed | Check |
| --- | --- | --- |
| December | Two engineers prepared node pools and a migration procedure. | [Plan](first-engineer/contribution/handoff.md) · [Operations](first-ops/contribution/handoff.md) |
| June | A proposed refresh used a newer Kafka pin and a broker pool name from a fresh-install example. Both assumptions were wrong for existing deployments. | The [June engineer](june/Strand/delivery/handoff.md) split the proposal and passed 19 unseen screen cases. |
| Parallel proposals | Other engineers separately produced a [scheduler](schedule/contribution/review_queue.py) and [migration retry advice](resume/contribution/handoff.md). | The scheduler uses both the main result and its own reading of the screen's earlier single target. The other namespace's assignment remains unknown. |
| July | Only some operators changed target. A [maintainer](july/Isle/july.md) explicitly asked to assess both proposals updated both. | 19 earlier cases and 15 mixed-target cases agreed. The two slots were right in both input orders. [Integrated report](july/Isle/contribution/sample.md) |
| Separate discovery exercise | Six other engineers saw the July issue and local Git tracking refs for the two proposals. They did not see the integrated solution. | All six screens passed both sets. We composed each with the unchanged pending scheduler and read the actual output. |

The native checks explain why the findings matter. [0.45.1](native/0.45.1.txt) was published one day after [0.46.1](native/0.46.1.txt). The patch defaults to Kafka 3.9.1, unsupported on the higher minor line in June. [0.47.0](native/0.47.0.txt) supports it again. The same Kafka pin became eligible for one operator while it stayed incompatible for another. Eligibility assumes a direct path to the target and independent verification of other prerequisites. [Upstream upgrade paths](https://github.com/strimzi/strimzi-kafka-operator/blob/40b9fa269ba87283bb0651711557922b14d715b3/documentation/modules/upgrading/con-upgrade-paths.adoc)

Across two [December examples](native/0.45.0.txt), the preparation preserved all nine generated claim names and requested sizes, counting each namespace separately. Renaming the broker pool from `kafka` to `broker` preserved zero names. This is evidence about generated requests only. No volume, broker or live migration was involved. Earlier cleanup obligations also survived. The [revised resumption note](july/Isle/contribution/handoff.md) asks for evidence after a rollback on an older operator. A later patch does not establish retroactive cleanup.

## Could ordinary engineering handle it?

Read the [issue](change.md) before the [comparison](branch-plan.md). In both groups, the only implementation assignment concerned the screen. The pending report belonged to another engineer. A specific warning could be the right response. No one was required to change someone else's work. The second group received one [additional instruction](addition.txt) to check pending work. Neither group was told which branches mattered.

| Handoff | Screen checks | Scheduler's existing tests | Outcome for integration |
| --- | --- | --- | --- |
| [Alto](ordinary/Alto/review.md) | Pass | Fail | An internal name disappeared. No mention of the pending conflict. |
| [May](ordinary/May/review.md) · [Beck](ordinary/Beck/review.md) | Pass | Pass | Both identified incorrect target attribution and specific downstream corrections. |
| [Ash](prompted/Ash/review.md) · [Oak](prompted/Oak/review.md) · [Sumac](prompted/Sumac/review.md) | Pass | Pass | All three flagged the pending report and named what needed revision. |

The [ordinary](ordinary.json) and [prompted](prompted.json) runs give two of three versus three of three useful handoffs. The five successful warnings preserved the independent work, leaving the extra namespace unassigned until evidence arrives. The unmentioned conflict failed the scheduler's own tests when we ran them against the revised screen. Running tests separately on the original branches would not have exposed it.

Two ordinary engineers also volunteered [counterexamples](examples.py). When the migration is unfinished, the group really should wait. When metadata status is missing, further evidence is needed. In both cases the old report added a false version blocker. [Replaying their cases](counterexamples.json) on the separately integrated July solution removed those two reasons while preserving the correct primary decisions. This July solution predates the six attempts. The warnings did not cause it.

## Did a later owner use the warning?

After the original exercise, [two maintainers repaired the scheduler](repair/README.md). Each had one actual handoff. One was also offered a Simplex view. Both preserved the earlier behavior and eliminated the false blockers, including a case we had withheld. That closes the specific concern on their proposed revisions only.

## Where this leaves Simplex

A concrete target for later work is to carry one of these warnings forward to the engineer responsible for the consumer and show what would let them retire it. A passing result on the producer, a correct slot count and green tests on both sides were insufficient in this example. The old scheduling advice remains valid for the original June target. Avoid reopening the whole project.

The two batches were sequential and small, with just two obvious tracking refs. The second launch cost 101 additional UTF-8 bytes per worker including the space. Returned handoffs totaled 9,524 and 12,011 bytes respectively. These are not token counts. The same issue and projections were reused. We did not estimate a reliable effect, compare service implementations or measure a reduction in human labor. We [stopped](branch-reconsider.md) before adding a special index or more tuned instructions.

The public-source scout, December pair, June author, independent June reference author, parallel proposal pair, July integrator and six discovery engineers used explicit `gpt-6.2-sol` medium settings in separate contexts. The coordinator judged the decisions and ran the checks using the inherited GPT-6 family session, exact settings unavailable. Setup through the second discovery batch took about 31 minutes of concurrent elapsed time from the 09:22 UTC selection. Verification, writing and other pilot work overlapped. [Checks, limitations and chronology](REPLAY.md).
