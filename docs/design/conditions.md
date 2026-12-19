# How much detail does a condition of satisfaction need?

Iteration 1 design proposal · [Rob's question](../intent/design-review.md#resolution-of-conditions) · [Evidence from pending work](../../experiments/alignment/pending.md)

**Start with the decision.** A condition states what would have to be true to accept an outcome for a particular purpose. Give it a stable reference when someone will need to find it again. A sentence under a heading can serve. A contributor can still leave [an ordinary finding](agent-protocol.md#leave-a-note) and move on.

For the later question of how much detail to keep about a dependency, see [when a relationship needs its own history](#when-a-relationship-needs-its-own-history).

## Inventory example

> If the [README draft](../../experiments/alignment/proposed.patch) advertises the live example, a reader running it at the target revision must see the inventory conflict while the result for A and B still holds in that same run.

This is a proposed interpretation of the draft's `selection-summary` claim. A reviewer can link to [this condition](#inventory-example) before choosing a way to check it. Withdrawing the feature proposal removes one way to meet the condition. Removing the sentence makes this publication condition inapplicable. Neither action settles the [wider alignment goal](../intent/conversation.md#u11).

### What earned its place

| Decision that went wrong or could go wrong | Detail worth keeping | What remains implicit |
|---|---|---|
| Apply the same patch to main and a development branch | Name the target when assessing the condition. Keep a projected combination distinct from the current checkout. | Other branches that do not affect this decision |
| Change a catalog field without realizing another example uses it | Connect the [preview workload](../../experiments/catalog/catalog.json#L22) and the [incoming audit scope](../../experiments/alignment/arrivals.ndjson) to this condition so it can be found from either side. | A field-by-field model of the catalog |
| Gather two successful observations from incompatible runs | Keep the two results together under one evaluation. | The full history of every intermediate check |
| Lose the examples cited by a historical note when updating the live trial | Give the historical reference a separate condition. It can fail while the example works. | A registry of every Markdown link |

These are independent refinements. A dependency can be worth recording even when only a person can judge the result. A precise test can be useful while the wider intention remains open. Neither a detailed model nor a test gives an agent authority to change the promise.

## Historical examples

> A reader following the [original design note](reconsideration.md#keep-three-things-distinct) can recover the two audit records it discusses.

The [pinned inputs](https://github.com/lossyrob/simplex/blob/a505977f8656c3770e2b1e6534703eb4d2e7d4db/experiments/alignment/arrivals.ndjson) are enough to identify a repair if the relative link drifts. In the simulated amendment the right action was to preserve the original reference and keep the new demonstration. No separate condition for each sample is useful yet.

Meanwhile the [opening paragraph](../intent/design-review.md#learning-how-to-reason) can stay an editorial question. It has no dependency on the sample workload. A change to that workload should leave the opening alone.

## When to add detail

1. **Keep a question open** while the intended outcome is unclear. A reviewer may propose an interpretation. If choosing it changes the obligation or accepts risk, surface the choice to its owner.
2. **Add a link** when a decision would change if another artifact changed and a future reviewer could plausibly miss the connection. Use a source reference. Reconstruct the relevant view when needed.
3. **Split** when two parts can warrant different actions. For a shared promise, say how the parts must hold together. If the split covers only part of the promise, leave the remainder visible.
4. **Automate** when a recurring or costly mistake has a discriminating check. Reuse an existing test first. Stop refining when the next distinction would leave the action unchanged. Retire noisy checks if they no longer earn their upkeep. Keep their historical findings.

## What travels back up

Suppose the live trial works after the amendment, the earlier note has lost its examples and the rest of the documentation has never been examined. A useful answer is “The live sentence is supported on the amended projection. Repair the historical citation. The review covered those two statements.”

Unexamined areas add no individual alerts. An unknown matters when it could change the pending decision. If the target revision is missing, ask which revision readers will receive before recommending that sentence. If the question expands to the whole README, report partial coverage and identify what still needs review. A count of passing checks cannot answer that broader question.

For a decision, reconstruct the relevant sources and keep the outcome tied to the condition's wording, target and evidence used. Reuse the condition across alternative implementations. If the promise changes from “works here” to “worked at revision X,” record the new scope explicitly. The old assessment still answers its original question.

See the [worked counterexample and proposed comparison](../../experiments/alignment/condition-review.md).

## When a relationship needs its own history

Design exploration, not a v0 requirement. [Rob's question about progressive resolution](../intent/design-review.md#progressive-resolution) applies even when neither component needs a more detailed description.

Suppose the map says **a reader relies on the evidence store**. A new question changes how much we need to know: can a returning reader reconstruct a past decision? The dependency is on retrieving the passage used at review, not merely finding the latest document. A test that reads the passage before an edit supports retrieval but says nothing about replay after the edit. A test that retrieves the old bytes after replacement settles that case, not what happens after retention expires.

Those are different claims about the same connection. Keep the route from reader to store easy to follow in either direction. When two guarantees can be challenged separately, let the investigator distinguish them, cite their evidence and revisit one without reopening the other. A short view should carry the relevant limit, not just say "retrieval verified."

**When designing links.** Compare a simple edge, a link with its own identity and history, and a separate record about the interaction. Can a later finding refer to exactly the guarantee it challenges? Can one interaction involve several participants without losing the condition that only holds when they act together? Start with the simplest representation that preserves those distinctions. The choice is open.

**When designing navigation.** A project map can show a component in several contexts. Keep the detail that took judgment to reconstruct, and point to the relevant code, deployment or design revision where the maintained account stops. A document can still witness an earlier decision after its description of the running system goes stale. Revisit the map if agents repeatedly reconstruct the same explanation or if a summary loses a qualification.

**When shaping a later wave.** Consider distant outcomes before specifying distant tasks. A future replay feature might constrain whether today's store overwrites old content. Resolve that question before choosing the write behavior; wait for actual use before designing the history browser. Record why the rest is open and what would bring it back. A deliberately deferred plan and an overlooked obligation can both have no tasks.
