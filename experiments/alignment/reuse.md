# Which results survive a new build?

Suppose we need to know whether two servers deliver the approved bundle on build r8. We have three green checks. **Keep the approval of the same bytes under the same policy, retest server A and look up which run passed on B.** If that lookup cannot settle the question, B still needs evidence. Running a new test requires permission.

This is a recommendation from a small simulation. The [previous counterexample](build_scope.md) showed how a missing build number could erase a retest from the plan. The [resend experiment](recovery.md#where-the-best-result-fails) showed why a task name alone cannot establish that work still counts.

## How much work changed?

All three scenarios start with the same records. The manifest comparison concerns only the artifact and the approval policy, both unchanged here. A ran on r7. B's report omits the build. The other conditions stay fixed. We assume reruns are allowed in this comparison.

| What the run log establishes for B | Checks needed on r8 | Reason |
|---|---|---|
| Same r8 activation | A | B already passed for this request |
| r7 activation | A and B | Both results belong to the earlier build |
| No reliable mapping | A and B | B might have passed on r8, but we cannot establish that |

I fixed those expected work sets independently of the three strategies. A miss is an omitted required run. An extra run repeats a check already supported by the available records.

| Strategy across three scenarios | Reruns | Misses | Extra runs | Log lookups |
|---|---:|---:|---:|---:|
| Repeat everything | 9 | 0 | 4 | 0 |
| Check what each result covers | 5 | 0 | 0 | 3 |
| Trust the completed task names | 0 | 5 | 0 | 0 |

**Four fewer runs** means three manifest checks and one server test. Whether this saves time depends on the cost of comparing scope and looking up records. If a new authorized run is cheaper than resolving an unknown, rerunning can be sensible. These are modeled actions, with no timing or token measurements.

### Could a skipped run hide a failure?

Yes. The [test](test_reuse.py) enumerates ten possible outcomes. A can pass or fail in each scenario. B is known to pass in the first scenario and can pass or fail in the other two. I fed each strategy's asserted r8 results into the unchanged [catalog check](../catalog/check.py) in memory. Repeating everything and checking coverage agreed with the expected verdict in all ten. Reusing by name cleared all ten, including **seven where delivery failed**. This is a constructed set of possibilities, so the fraction says nothing about the frequency of real failures.

The simulation supplies the rule that the manifest depends only on the bytes and policy. The checker cannot discover that rule or validate a claimed transfer. A different digest or policy forces another manifest check here. A different activation snapshot invalidates B's run even with the same build number. Reopen the recommendation if an omitted dependency, an unreliable mapping or an intervening change invalidates those assumptions.

## When permission changes during work

The [sequence correction](../../feedback/discussion-1.md#w009) and [w028](../../feedback/discussion-1.md#digest-2) suggested a separate test. A passes on r8. B still needs a run when permission to rerun B is withdrawn. Inspecting existing records remains allowed. The checker leaves the pair open.

- A correction links B's earlier pass to this r8 activation. The pair now passes with no new run on B. The restriction still stands.
- A correction links B to r7, or the mapping stays unknown. The pair remains open. A grant to someone else, for A, or for r7 clears none of those cases.
- A fresh grant to this reviewer for B on r8 allows the outstanding run. In the simulation it passes. If B was already covered, the grant adds no work.

**Keep the reason a result counts separate from permission to act.** This example assumes the order and scope of the messages are known. It supplies no general rule for ambiguous authority or for recalling work already performed.

Run `python3 -B experiments/alignment/test_reuse.py` from the repository root for the counts and four tests. No server was contacted and no checker or release policy changed.
