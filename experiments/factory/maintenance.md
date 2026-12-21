# Run a maintenance pass

[Returning to unfinished work](periods/06.md) · [Observed handoffs](periods/05.md) · [What a change means for the next owner](coordination.md) · [CLI](../../docs/cli.md)

This is an experimental procedure for the personal research project. An agent does the reading and reasoning. The CLI stores reviewed accounts. In period 5 the Driver arranged each return, supplied local sources and took periodic public snapshots. No permanent watcher, message service or permission to contact anyone is implied.

## Start from the work

Pick the decision someone is about to make. Find the owner's current plan, the source where they normally answer, the time by which the answer matters and an action that can continue independently. Keep the starting action before showing the owner new advice. If the owner has yet to choose, say so.

Use the existing issue or plan as the entry point. When a project is available, check its UUID, read a fresh view, save its pin and use `find --source` with the recorded locator. Follow `trace` at that pin to the affected work. Check for open challenges on prerequisites. Search the original sources for consumers the graph omits. In the first ten revisions of our trial, a trace alone would have found none.

## On a change or a return

1. **Check coverage.** Compare the previous reading with current main, pending heads, issue comments, review replies and the owner's working record. Keep the source versions and capture time. Record unavailable sources. A new timestamp needs interpretation. An unchanged PR head can still have a new answer.
2. **Follow the consequence.** Which exact assumption did this result support? Would withdrawing it change a decision? Keep unaffected work moving. Leave a short note and source for a new observation. A maintainer can review it with `preview` and `publish` in a designated project. Preserve the old pin.
3. **Record reliance when it matters.** If an owner actually changes course on the strength of a result, preserve the before and after, scope, owner and reason to revisit. Consider a `depends_on` link to the prerequisite's own review revision. Use it to locate a decision. Compare the new evidence before changing that decision.
4. **Before recommending a hold, a repeat or a skipped check**, go back to the owner's current source. Look for equivalent proof or the responsible person's scoped decision. A receipt and a review from the same account can both come from an agent. When proof is missing, preserve the specific uncertainty.
5. **Close the loop.** Update the owner's ordinary entry point within the delegation. Observe what was actually done and bring the answer back to any other active view. Say who still needs to know, what has actually reached them and which check would verify the effect. An unsent recommendation remains undelivered.

## Return to unfinished work

In [period 6](periods/06.md), one handoff quoted the pending arrival state without mentioning that all four reports had been reviewed. In another case a reply took an unfinished report out of the standalone count. Keep these checks distinct.

- **What arrived?** Finish paging the inbox before saving `through`. Use `inbox --after THROUGH` for newer receipts.
- **What still needs a check?** On [#112](https://github.com/lossyrob/simplex/pull/112) or later, page `reports --pending` with `reports --cursor NEXT_CURSOR` until the cursor is null. Use `reports RECEIPT --at PIN` to reconstruct what was known at handoff. The receipt’s `pending` state records arrival. A review can cover just one claim or part of a report. For consequential unfinished work, leave the receipt ID and next check in the existing handoff. Before repeating a request, run `reports RECEIPT` without a pin and check both `coverage` and `open_challenges`. Someone may have reviewed the whole report since the handoff while leaving a challenge to another claim open. Check that claim in the current `view`. If the handoff is incomplete, follow the view pages or reread the relevant inbox range.
- **What action is still owed?** An evaluated finding can leave a decision open. Check the receiving plan for the actual change or an explicit disposition. Keep a separate follow-up until the consequence is verified.
- **Which evidence did we use?** [Source lookup](../../docs/maintaining-a-project.md) matches the exact locator in reviewed evidence. If it misses, try `find --receipt ID --at PIN` for a known input. Check the cited revision and passage even on a hit. A changed issue can keep its URL and every quoted sentence. For superseded inputs use the earlier pin or `history`.

## Leave the next pass small

Use one existing record to say what changed, what still holds, and where to check next. Save only the volatile state needed for the next return locally. Track receipt, recognition, delivery, action, cost and missing observations when comparing approaches. If ordinary maintenance already gives the right answer at lower cost, keep it. Pause at the delegated boundary.

**Example from the trial.** The transition engineer verified the newer client in a fresh home. New research projects could use it. An existing installation kept its original client and project. An upgrade in a home containing managed profiles still needed its own compatibility check. The next person could follow the [evidence for that distinction](../replay/maintenance/README.md) without reopening all three decisions.
