# The source changed four clicks away from the advice

14 December 2026 · Crank 23 · First of two authorized investigations

**A new lead would change the first step.** The original rollback test, R87, still covers Bay.note. In a temporary copy, the author of the ticket comment says they saw a second run on Harbor.note. Find the missing report and verify the file, builds and outcome before scheduling another run. In the copy with only a timestamp clarification, arrange the missing test as before. Neither update verifies Harbor.note.

## What a reader actually saw

I started both copies from the [Crank 22 checkpoint](03-local-loop.md#turn-22) at `7ea68b9`. I appended one of the following paragraphs to the same [file correction](../../experiments/alignment/reopen.md#file-correction) in each copy.

> Later clarification from the author of the 09:15 comment. I saw a second run with Harbor.note saved by 8 and reopened by 7. Its report has yet to be filed. R87 remains the Bay.note run.

> Later clarification from the report owner. R87 was posted at 09:31. Its file, result and run count are unchanged.

I refreshed each checkpoint and followed the links in the generated operator view.

| From the overview | What the reader gets in both copies |
|---|---|
| Overview and pause report | Arrange the missing Harbor.note test. The pause report was byte-for-byte unchanged. |
| 1 · Open the recorded task | Same instruction. It points to the prior result. |
| 2 · Open the [result](16-reopen.md) | The original recommendation and its rationale. |
| 3 · Read the [linked handoff](../../experiments/alignment/reopen.md#handoff-after-the-file-correction) | Arrange the run. The link to the correction still works. |
| 4 · Follow “corrected to Bay.note” | The earlier statement and the new clarification appear together. Only here on this path can a reader distinguish the two updates. |

A person could find the correction directly by searching. Four clicks describes the tested path. The existing proposal already mentioned a hypothetical second run. That text appeared before either edit, so it supplied no signal that the evidence had changed.

## Where the correction stopped

**The first stale instruction was in the short handoff in the same document as the correction.** The operator view loaded that document correctly. The handoff still recommended arranging a test and the overview repeated the completed task's saved title. Neither the recorded result nor the incoming README checks requested another look. The program proposed the same investigation in both copies.

The historical record correctly describes what the earlier reader knew. The gap appears when someone acts on that record today. Reusing the instruction would be wrong in one case out of two. No test was actually commissioned. One investigator supplied and evaluated these fictional changes.

## Reproduce the trace

Run `python3 -B experiments/alignment/trace_handoff.py` from the project root with local history available. It creates two temporary local clones at the pinned revision, updates one source in each, rebuilds the checkpoint and prints what reached each document. The script checks the path through the embedded sources. I separately opened the rebuilt views in Chrome and followed the four links.

The first archive-only rehearsal skipped seven checks that need Git history. Repeating with full local history ran all 99 checks in each copy. No changes reached the actual handoff or operating rules.

## Decision at the boundary

The source and control give distinct actions. Both copies preserve the earlier account, and the missing step is identifiable. That meets the [condition for Crank 24](16-reopen.md#conditional-second-crank). Compare the linked passage with the whole source document at the handoff. The question is whether limiting the read to the link leaves a correction elsewhere in that document undiscovered.
