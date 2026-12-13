# What travels up the graph?

Working note 02 · First use of the project to study its own design

## Capture one interruption

The [first friction report](friction.ndjson) took one sentence. An agent should be able to submit that sentence and immediately resume its task. A host could attach the current task, revision and source locator automatically. The receiving process can group reports by attempted operation, look for repeated workarounds and examine the cases with the largest consequences. A single observation is a lead. It cannot establish a recurring theme.

The difficulty here was having to name the questions worth asking before the checker could evaluate them. Can we at least compute what would suffice from a pool of candidate checks?

## Replay a fork in the work

In the synthetic catalog preview, A serves the catalog and the approved digest has been checked. Evidence for B is from the wrong build. Our objective covers every enabled server. Two investigations can start independently, checking B and reconciling the inventory.

| New evidence received | Fleet status | What would still suffice? |
|---|---|---|
| Neither | Open | B passes AND (the inventory is exhaustive OR every remaining server passes) |
| Inventory confirms only A and B | Open | B passes |
| B passes | Open | The inventory is exhaustive OR every remaining server passes |
| Both | Entailed | Nothing further for this goal at this snapshot |

Three different states of work share the word “open.” A scheduler watching only that word would miss both intermediate transitions. An operator watching every internal check would see needless noise. Keep the exact outstanding condition for scheduling and collapse it to the decision and its material changes for the operator. Preserve the evidence behind each branch.

Run `python3 -B test_propagation.py` to see the replay and `python3 -B -m unittest -v` for the suite. The [experiment](test_propagation.py) tries subsets of five named successful checks against the [existing checker](check.py). It finds the smallest sets by inclusion, so removing any member makes that set insufficient. It neither measures cost nor invents candidate observations. No live systems or concurrent workers are involved.

## Proposed processor

1. Keep a durable record of each active intent with its scope, revision and trigger for reconsideration.
2. Append a scoped finding once, recording which inputs the worker read. A retry with the same event ID has no additional effect. Keep historical results even if their inputs are superseded.
3. Recompute affected questions. Compare the answer, conditions, scope and material provenance. Recheck applicability against the current revision before publishing or scheduling work.
4. Commit a new derived result and any work requests together. Reuse equivalent pending work across parents. After one parent is satisfied, release its interest in that work. Other parents may still need it.
5. When no authorized action can improve the result, wait for evidence, a decision, a changed input or a scheduled recheck. Repeated failures without new information should surface once and stop consuming compute.

These are design proposals. The replay checks separate input orders, repeated record IDs and changing conditions. It does not implement transactions, a durable scheduler or concurrent execution.

## Next question

When a person or agent expands a formerly opaque node, can the parent tell whether the expansion changed the promise, exposed a missing assumption or merely supplied more detail? Try adding a second enrollment path. A new inventory source should be able to challenge the fleet conclusion while leaving valid A and B results intact.
