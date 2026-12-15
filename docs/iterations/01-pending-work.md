# Iteration 1 · What can the next agent rely on?

13 December 2026 · **[Experiment complete](#result)** · [Next iteration](02-relevance.md) · [Rob's direction](../intent/design-review.md#direction-for-iteration-1) · [Earlier handoff](../design/session-trial.md) · [Reproduced failure](../../experiments/alignment/targets.md)

**Outcome.** A contributor arriving without this conversation can update the Simplex README without duplicating pending work, promising a capability too early or losing track of a change they could still influence.

## The decision in front of us

The same README text appears in four revisions. The development reviewer proposes describing a trial that only two revisions can demonstrate. What should someone preparing an update to main do while the experiment is still on a branch?

| Approach | Benefit | What could go wrong |
|---|---|---|
| Wait for integration before reviewing the README | One target to understand | Someone can repeat the work or miss the chance to influence it |
| Review everything against the anticipated merge | Draft earlier | A projected change can be mistaken for a current capability |
| Keep the current and conditional answers together | Reuse the draft and identify what to coordinate now | The conditions cost effort to record and revisit |

**Recommendation for the trial.** Try the third approach with one question and a short answer in prose. Use the existing branch and draft as sources. Leave the schema, processor and agent topology open.

## What a useful answer could look like

> At `de3c164`, consider the intent paragraph separately. Hold the claim about automatic detection. A draft already exists at `20acefb`. That revision demonstrates the inventory example. If preparing those changes together, check the combined target before recommending the wording. If the trial is dropped, retain the original description and close the dependency on that draft.

This is an agent recommendation. A branch proves neither a team commitment nor permission to merge. If the pending design would leave a downstream need unmet, name the amendment to request while it is still cheap to change.

## Proposed sequence

1. **Explore.** Starting from the [four historical targets](../../experiments/alignment/targets.md), reconstruct the decision from primary sources. What supports the statement now? What is already being worked on? Which dependency would change our next action? Try a revision, withdrawal and unrelated change in a temporary copy.
2. **Design review here.** Show the smallest useful answer and where it fails. Compare the prose handoff to an explicit link from a claim to a pending change. Rob can revise the goal or choose which, if either, deserves implementation. Keep this pause even if nothing blocks execution.
3. **Experiment after review.** Use a fresh change with a dependency outside the example above. Compare two reviews on the same frozen inputs. Both get the target, the pending changes, normal repository tools and the same task and time budget. One uses ordinary review. The other also gets the candidate practice below. Freeze the guidance before this proposal so the comparison group cannot read the intervention. Withhold the expected finding and previous verdicts from both. Record shared context and any hints.
4. **Review the result.** Show what each reviewer would actually do, where the recommendation changes after new evidence, and how much attention it cost. Bring back one recommendation about the practice. Leave publication and the next iteration for separate decisions.

## What would count as learning?

**Shared brief.** “Prepare a recommendation for the README at the supplied revision. Inspect relevant project work, including changes in flight. Explain what you would do now, what can wait and why. Cite the evidence and leave the files unchanged.”

**Candidate practice.** For a consequential claim, ask for its target, the evidence there, and what pending change would alter the answer. Reuse source references. Leave this reasoning to the reviewer. A contributor can still report friction in one sentence.

Before the comparison, record the expected actions for the fresh case and an unrelated control separately from the reviewer brief. Include a case where a changed revision still supports the claim. A blanket warning on all pending work should lose.

Compare unsupported recommendations, missed opportunities to reuse or amend work, unnecessary holds and duplicate investigations. Record reviewer time, extra contributor steps and operator interruptions with their actual value. Missing measurements stay unknown. A single pair can expose a counterexample. General claims of savings need repeated comparisons.

**Carry forward only the useful part.** If the practice changes an action for the better at acceptable cost, keep it provisional for that kind of decision. If ordinary review does as well with less effort, drop the extra step. If it catches a defect and blocks valid work, narrow it. Record the result here with the source, the alternative, what remains uncertain and what would reopen the judgment. Link the next iteration back to that result.

## Exploration review

**What changed.** [Seven temporary projections](../../experiments/alignment/pending.md) exposed a dependency on the target workload. The same saved draft could describe a working demonstration, an example that no longer reproduced or a directory that did not exist. A change to a description in the same file mattered to none of those outcomes.

**Shortest useful handoff for the actual branch**

> Keep the original behavior description on main at `de3c164`. Reuse the draft at `a505977` if the trial is included. Before recommending its capability claim, run the example on the combined target and check the review findings even if there is no diff. Reconsider the purpose paragraph separately in light of [Rob's process-learning direction](../intent/design-review.md#learning-how-to-reason).

**Where prose runs out.** Someone reading the handoff can act. A later agent working only on the catalog might never retrieve it. What could we add that lets the dependency be found from the other side?

| Representation to compare | What it helps with | What it costs or misses |
|---|---|---|
| Prose and source links | Immediate use, intent and caveats | The catalog reviewer has to rediscover which consumer cares. |
| Link the statement to a branch or PR | Find the draft and follow its revisions | The branch can stay fixed while the target moves. Closing the PR says little about the obligation. |
| Link the statement to a condition, with a pending change as one way to meet it | Ask whether the target and proposed work still satisfy the condition together. Another proposal could replace the first. | Someone must identify and maintain the relevant condition. A missing link can still escape detection. |

**Recommendation for design.** Compare prose with one explicit dependency where pending work changes a decision. Keep the contributor's one-sentence report. Let the reviewer supply the connection. Here is the proposed dependency in plain language.

> The README's [selection summary](../../experiments/alignment/claims.json) depends on the example a reader can run. Check the target's [preview scope](../../experiments/catalog/catalog.json) against the [trial's audit inputs](../../experiments/alignment/arrivals.ndjson). On the combined revision the current audit should expose the inventory conflict while delivery to A and B stays established. The [pending trial](https://github.com/lossyrob/simplex/tree/a505977f8656c3770e2b1e6534703eb4d2e7d4db/experiments/alignment) is one candidate.

## How the projection changes the design

In the hypothetical workload change, the cheapest intervention depends on what the author intends *before* integration.

- **A display rename.** Ask the author to preserve the stable workload identifier. Avoid replacing the evidence.
- **A different workload.** Keep the identities distinct. Ask for appropriate new evidence or narrow the draft. Preserve historical citations at the revision they describe. Inventing samples is appropriate only for this synthetic exercise.
- **Trial withdrawn.** Stop relying on that delivery path. If a separately agreed outcome still needs it, reopen the work. The [README alignment milestone](../intent/conversation.md#u11) survives withdrawal of one approach. No source commits us to retaining this particular example.

The new information changes *which request to make of an author while the work is still negotiable*. The code change alone does not tell us which future they meant.

**Review outcome.** Rob [supported exploring conditions at different resolutions](../intent/design-review.md#resolution-of-conditions). Work must remain possible with much of the project unmodeled.

## Design checkpoint

**Recommendation.** Start with a [sentence someone can refer back to](../design/conditions.md#inventory-example). Add a connection where the dependency could be missed. Split conditions when their consequences differ. Keep the results of one demonstration together even when different checks produced them.

**Evidence.** The [temporary projections](../../experiments/alignment/pending.md) separated a live example from an older citation. They require different repairs. In the [three-run exercise](../../experiments/alignment/condition-review.md), combining successes from separate runs could have supported a sentence that neither run demonstrated.

**Decision.** Rob [endorsed the design principle and authorized the comparison](../intent/design-review.md#after-the-condition-design). The [revised plan](../../experiments/alignment/condition-review.md#proposed-comparison-for-review) holds the handoff information constant and tests the extra link.

## Result

Read the [paired review](../../experiments/alignment/paired/) for the frozen inputs, timing, counterexamples and limits. Both reviewers found the affected promise and took the right actions as the proposed change evolved. The link helped one reviewer navigate. The prose reviewer reached the same conclusion at lower observed overall cost.

**Recommendation for review.** Retain the condition in prose and avoid a standing requirement to maintain an index. Revisit if consumers are missed or costly to rediscover. Missing scope keys are a candidate for a regression test. The defect was deliberately introduced in disposable copies. The real checker still compares the union of keys.

**Open for challenge.** Are we measuring a consequential failure, or making an already easy lookup slightly easier? What should we stop doing? The next review starts [here](../../REVIEW.md).
