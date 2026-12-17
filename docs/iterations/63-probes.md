# Can we resume from the evidence we saved?

## Original check

At [933863f](https://github.com/lossyrob/simplex/tree/933863f076a9e74f200a192f4d7e5426385e9045) the evidence for `support` points to [What changed the decision](03-local-loop.md#what-changed-the-decision). A fresh GPT-6.2 Sol medium reviewer was asked to find a failure in a claim about resuming work. The reviewer picked this link. No one supplied the heading or the failure mechanism.

In a disposable export rename that heading, leaving the file, task and plan untouched. The ordinary checkpoint still passed all 275 tests. `--task support` returned the old link. `--source` found the recorded reference and two outstanding descendants, `adopt` and `placement`. Only resolving the passage or comparing with the earlier revision revealed the break. A question mark appended to the heading preserved its anchor. The coordinator independently repeated the rename. A different change to the heading for turn 37 did make NEXT stale because a project observation already covered that section.

The original checkout has working links. This is a demonstrated failure of the check, with no reason to withdraw the earlier result or to revive these two waits.
