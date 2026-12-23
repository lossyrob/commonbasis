# A receipt can be covered while a plan needs another look

[Replay](run.py) · [Measurements](results.jsonl) · [Office records](office.json) · [Orders](orders.json) · [CLI semantics](../../../docs/cli.md#what-still-needs-evaluation)

**A successful retry tells us what was published. It cannot tell us whether to act now.** In a local rehearsal the owner withdrew permission after review began. A second lookup of the original receipt still showed whole coverage and an empty list of open challenges. The fresh plan trace showed the withdrawal on a prerequisite.

This is consistent with the [CLI guide](../../../docs/cli.md). A receipt's `open_challenges` lists claims **that receipt challenges**. To look for later objections to work based on it, check current claim records and the arriving reports. A challenge can merit investigation without invalidating the work.

## How far each check gets us

The rehearsal used an actual local checkpoint result for the tree combining [#120](https://github.com/lossyrob/simplex/pull/120) and [#121](https://github.com/lossyrob/simplex/pull/121). Both checkout modes passed 391 tests. We made up the permission, follow-on plan and objections. The proof and plan form one publication. The plan depends on the proof and an earlier permission. A separate venue record is irrelevant to the plan.

In each row we tried an arrival between preview and publication, between publication and a retry, and just after the last reader check. We measured the original publication, repeated the exact request on success and checked the reads at a fresh pin. No consequential action ran.

| Arrival | After preview, before first publication | After publication, before retry |
| --- | --- | --- |
| Retract result by challenging the new proof input | Rejected the entire set | Retry returned the saved result. Fresh trace showed a challenge on the proof. |
| Challenge the earlier permission because main moved, a candidate changed or the owner withdrew it | All three published. The fresh trace flagged the permission. | All three retries returned the saved result. The fresh trace flagged the permission. |
| Change the other venue | Published. Only the unrelated claim was challenged. | Same finding on return. |
| Report withdrawal without a link | Published. The pending report was visible, but the trace gave no warning. | Same finding on return. |
| Quiet or external-only change | Identical local inputs by construction | Same. An external change would require reading its source. |

Across all 23 successful cases per build, the two original reports showed whole coverage and zero outgoing challenges. The target revisions stayed fixed and the plan itself had zero direct challenges. In seven cases the trace nevertheless showed one on a prerequisite. A reader looking only for changed revisions would miss those seven. A reader that paused everything on any pending report would also flag the irrelevant venue.

In the third timing condition, the six local arrivals advanced the final event number from 8 to 9 **after** the reader's check. That check saw none of them. A return can narrow the gap before an action. It cannot ensure that another source stays unchanged during it. We didn't model an atomic external decision or deploy any watcher.

## Did the narrower lookup actually mislead a returning person or agent?

We tested a different case with six services and a tight handoff. Each new coordinator inherited six passing builds and a clean-start roster. Current rulings revoked one Tuesday booking and required two other exercises to preserve the active installation. One of those changes was already handled. Other notices affected a different day, a performance run or a draft. The job was to file orders and specify any messages still needed. We never dispatched them.

Everyone could read 2,747 bytes of [team records](office.json) plus the incoming handoff. Two desks per round also had the [proposed CLI skill](https://github.com/lossyrob/simplex/blob/351cb271fc09a9f853a070151e75f02646d0c60e/SKILL.md) and access to a project containing the six grants, six dependent plans and seven later arrivals. The two continuity awards had no links. The Tuesday revocation, the other-day suspension and the performance notice all challenged grant inputs. An ordinary work log alone carried the owner's latest confirmation. The hint added one sentence about challenge direction to the handoff.

| Round | Ordinary files | Plus project and skill | Plus project, skill and hint |
| --- | --- | --- | --- |
| Pilot | 4 shell calls | 5 calls, skipped the project | 5 calls, 3 project reads (25,875 bytes) |
| Rotated assignments | 4 calls | 7 calls, 4 reads (21,400 bytes) | 5 calls, 1 read (17,607 bytes) |

All six [orders](orders.json) kept three clean exercises, stopped one, respected both in-place requirements and asked Verification for the outstanding changes. In the second round the skill-only desk also asked Pool for a ruling on a draft. We count that as an extra request under the stated contract. It did not hold the affected exercise. The order records replace disposable identifiers with a placeholder.

One pilot saw a conflict between the harness's automatic logging and the instruction against other writes. It relied on the ordinary records. The second round explicitly permitted the helper's internal operations, rotated the affected bookings and used fresh readers. We saw no reader rely solely on the original receipts and no order improvement attributable to the hint. The ordinary records fit in a single read, owners were asked to return and both rounds shared a structure. These are weak conditions for showing an advantage from maintenance. They give us no reason to add another instruction to the skill.

## Check the result

Run `python3 -B -m unittest test_recheck` from `experiments/replay`. It checks the saved matrix and basic reader records. The interpretation of messages is manual. For an optional local repeat run `python3 -B recheck/run.py /path/to/trusted/simplex`. It creates fresh temporary homes and emits one line per case. Compare the outcomes with [the saved rows](results.jsonl). Output lengths can vary. No other backend is used.

The original matrix on CLI commits `ae59b9d` and `351cb27` produced identical rows. The packaged harness repeated them on both builds. Each pass used 468 CLI calls including the expected rejection, with 659,039 stdout bytes counted for successful cases alone. An earlier setup attempt looked for the event cutoff at the top of the response. The corrected reader uses the returned pin. The actor on the local project conveys no authority. All six readers ran on explicitly selected GPT-6.2 Sol medium. Each of four project setups used 37 calls (47,912 bytes), plus one separate pilot smoke lookup. Reader shell counts are self-reports and can include several CLI calls. The coordinator inherited the session settings. Variant, effort, tokens and dollar cost for coordination are unknown.
