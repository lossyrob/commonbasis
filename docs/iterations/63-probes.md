# Can we resume from the evidence we saved?

## Original check

At [933863f](https://github.com/lossyrob/simplex/tree/933863f076a9e74f200a192f4d7e5426385e9045) the evidence for `support` points to [What changed the decision](03-local-loop.md#what-changed-the-decision). A fresh GPT-6.2 Sol medium reviewer was asked to find a failure in a claim about resuming work. The reviewer picked this link. No one supplied the heading or the failure mechanism.

In a disposable export rename that heading, leaving the file, task and plan untouched. The ordinary checkpoint still passed all 275 tests. `--task support` returned the old link. `--source` found the recorded reference and two outstanding descendants, `adopt` and `placement`. Only resolving the passage or comparing with the earlier revision revealed the break. A question mark appended to the heading preserved its anchor. The coordinator independently repeated the rename. A different change to the heading for turn 37 did make NEXT stale because a project observation already covered that section.

The original checkout has working links. This is a demonstrated failure of the check, with no reason to withdraw the earlier result or to revive these two waits.

## Repair and verification

[The plan before repair](https://github.com/lossyrob/simplex/blob/cb31bd2ce58d699d8623ac322f5c14940047c10f/NEXT.md) put the broken-section check first. A fresh GPT-6.2 Sol medium worker got [ordinary issue #63](https://github.com/lossyrob/simplex/issues/63) and the original checkout, without the planner changes. It extended the checkpoint, quick lookup, immediate prerequisites and source trace. It also supplied a regression test. The coordinator applied the patch to the plan in progress. Both the changes on disk and the new digests alone left the recorded finding at **Recheck**. There was still a separate question of whether the proposed implementation worked.

The coordinator exported the combined files to a disposable directory and ran `python3 -B loop.py --refresh` there. To repeat, use a clean copy and the following edits independently.

| Edit to the original heading in 03-local-loop.md | Observed outcome |
| --- | --- |
| Rename it to “Revised heading” | Both the ordinary checkpoint and refresh stopped on the task and destination. The saved NEXT and private view stayed byte identical. |
| Duplicate the entire heading on the next line | Same stop. A reference with two matches needs a reader's judgment. |
| Append a question mark | The checkpoint passed. The link still resolved. |
| Rename and retarget the citation in work.json to `#revised-heading` | Refresh and checkpoint passed. The warning cleared. |

For both failures, `--task support`, the prerequisite in `--task passages` and `--source docs/iterations/03-local-loop.md#what-changed-the-decision` warned. The two outstanding descendants were still listed. The passage lookup returned no text. Resolving a section says nothing about the accuracy of its contents. Remote destinations and arbitrary links in prose are outside this check.

## What changed the plan

The original hunch was that a changed interpretation could leave an old recommendation standing. That risk is real in a replay. Changing a recorded interpretation now withdraws the answer even if the underlying file is identical. The independent reader found a different, actionable gap outside the tracked observations. A plain issue was enough for another worker to fix it. The [question and answer](../design/probes.md) tell a later session why the check exists and when to revisit it.

The maintenance cost included three initial code observations, then two overlapping code observations to review again after the worker's patch. No task history was rewritten. The whole-file observations will also send unrelated changes in the same modules back for review. Narrow them if that burden recurs. One staged repair cannot establish that this process is cheaper than a ticket and regression test alone.

Independent review of [the first repair](https://github.com/lossyrob/simplex/pull/64) caught another failure. Swapping the intent and one supporting fact kept the same set of sources and silently retained the answer. The review key now records the roles separately. Reordering supporting facts is harmless. The correction required another review of both modules, a rerun of the four edits and a fresh answer. A second regression test ensures that an invalid task field gets the usual diagnostic before checking its target.
