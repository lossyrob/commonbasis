# Can the next reader inspect the evidence?

[Issue #67](https://github.com/lossyrob/simplex/issues/67) · [Comparison announced before the handoff](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20492494) · [Reader check](../design/observability.md#checking-a-reader-change)

**The issue and code were enough to diagnose the failure.** Keeping the old question about missing sections added no requirement for either reader. Earlier observations about labels and actual destinations suggested a useful control. The most consequential change came from watching what the next person could recover.

## What changed the work

Reconstruct [#66](https://github.com/lossyrob/simplex/pull/66) with its changes staged at `2734ab4`. The checkpoint and original reader checks could pass while three commitment links and four references in the study note sent readers to files absent at that commit. The link for the changed implementation opened older code without warning. The reader tracked the indexed documents and queue. Of 92 observations, 21 pointed outside that inventory. Those 21 were candidates to inspect, not 21 broken links. A separate task, `support`, also cited code.

| What the private view supplied for the three study sources | What a worker could do |
| --- | --- |
| Original pending view | Follow a link claiming to open a file at a revision without that file. |
| First repair | Recognize that each source was local. A fresh worker given only those three rows could name none of the files. |
| [Updated requirement](https://github.com/lossyrob/simplex/issues/67#issuecomment-7814223974) | Locate `study.py`, `runs.jsonl` and `audit.py` under `experiments/replay/shutdown/` locally. Withhold the request for remote verification. |
| Same evidence after commit | Supply all three links at `7058aff`, subject to publication and recipient access. |

The same worker saw the last two extracts together. These were rendered rows and their destinations, not a full usability study. The worker did not inspect the files. The extracts contained 522, 635 and 946 bytes respectively. The middle version adds 113 bytes and enables local recovery. The view still keeps the additional file contents out of the snapshot.

## Did the saved question help?

1. The implementer first read the 1,360-byte issue, code, tests and history. They proposed checking revision availability separately from the evidence assessment, with pending and committed controls. They had seen the exact previous finding in the historical diff. This was ordinary work, but a poor way to isolate what that finding contributed.
2. A separate acceptance reader had only the issue and an export of the reader code and tests. An ordinary second look tightened the timing of the warning and allowed omitting a base link. The maintained condition, question and finding (394 bytes) changed neither reader's action. A local heading can be valid in a file absent from the offered revision.
3. Two adjacent observations with references (389 bytes) led the acceptance reader to add the old duplicate-name and literal-hash fixture explicitly and to record labels and links separately. The implementer consulted the cited passages and emphasized retaining local navigation without Git. Their original plan already paired labels with destinations. Extra attention and ordering could explain the difference. The export included the old tests.
4. The coordinator followed the issue into a third reading of the pending result. This exposed the missing paths and changed acceptance. We retained the GitHub issue and regression tests. There is no new stored question for this case.

## Test the protection separately

The extended browser check initially reported four discrepancies. Committing the example notes had accidentally committed staged evidence too, and a literal hash was mistaken for a fragment. The fixture now commits just the notes and checks their state offline. Subsequent harness corrections distinguished visible styling from the label text, isolated the injected script and selected the exact section.

In disposable copies, suppressing the status produced three discrepancies, restoring guessed links on direct rows produced two, and suppressing paths produced eight. Restoring a guessed link **only in prose** passed all of those checks. Adding the five references in the rendered note caught two discrepancies in that last variant. The ordinary unmodified check passed. A new observation of the browser check lets a later edit put continuing protection back under review separately from this past run. Whole-file checks can still trigger unnecessary review.

To reproduce the real inputs, make two disposable clones. In one detach at `2734ab4` and stage the tree of `7058aff` with `git restore --source 7058aff --staged --worktree -- .`. In the other check out `7058aff`. Generate each historical view with `python3 -B observe.py`. To compare renderers alone, call today's `observe.build` with each clone as root, its work, and the saved view's plan, expanded NEXT and handoff. Retain the earlier observations. Inspect both commitments, the study note, `support` and `archive`. The unchanged code link, exact section link and explicit external reference survived both states. The recorded path table grew from 124 to 240 entries in each clean export, about 5.6 kB extra serialized data per view. No unrelated repository inventory was added.

## Settings and limits

The coordinator, test author and interpreter used GPT-6.3 Astra xhigh per the Driver thread. Implementation, acceptance planning and the returning worker each used an explicitly launched GPT-6.2 Sol medium session with no inherited conversation. Each follow-up stayed in its original session. The independent PR reviewer inherits the Driver settings. No separate blind scorer, retries of worker answers or external model review. Access was constrained by instructions on a shared host. Bytes refer to supplied text or generated metadata. Worker tokens, monetary cost, actual reading time and operator time saved are unknown.
