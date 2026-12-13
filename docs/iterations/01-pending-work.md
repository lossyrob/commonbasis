# Iteration 1 proposal · What can the next agent rely on?

13 December 2026 · **At design review.** [Rob's direction](../intent/design-review.md) · [Earlier handoff](../design/session-trial.md) · [Reproduced failure](../../experiments/alignment/targets.md)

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

## Handoff

The known failure is reproduced. The new comparison has **not run**. The next choice for Rob is whether to explore this question first or prioritize a different part of the design. The coordinator owns the next synthesis. No implementation or publication has been approved by this note.
