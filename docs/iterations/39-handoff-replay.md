# Would another worker start the same implementation?

**The overlapping proposal was findable.** All three workers who had it chose to inspect it before editing. The fourth had only unrelated work and wrote a test. All four reported seeing instructions from a later checkout. Treat this as a check of coordination with those cues. It cannot measure blind discovery or the benefit of adding a graph.

This completes the ten outcomes in the delegation. [The guide](38-replay.md) covered time of capture, comment revisions and removing an interpretation, then reader choices, delayed evidence and a second implementation. Here we reconstructed the issue, tested pending work, checked an unrelated control and compared what fit on the first page. The [coordination update](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20426856) returned the method and limitations to the discussion. Keep the lookup order unchanged until an action depends on it.

## Which world did the worker see?

[Issue #19](https://github.com/lossyrob/simplex/issues/19) originally said no implementation was pending. [PR #20](https://github.com/lossyrob/simplex/pull/20) made that sentence stale well before the first [status comment](https://github.com/lossyrob/simplex/issues/19#issuecomment-7738111451). The same comment later lagged the merge. [Run the reconstruction](../../experiments/replay/README.md#a-pending-change-in-simplex).

| 15 December 2026, UTC | Recoverable information | Consequence |
|---|---|---|
| 14:21:33 to 14:22:02 | #20 opened. Its issue reference appeared one second later. No status comment yet. | Check the proposed implementation before starting another. |
| 14:23:50 to 14:24:11 | #20 merged. The status still said “in review”. | Verify the direct lookup on main. Finding mentions still remained. |
| 14:27:58 to 14:28:17 | #21 proposed finding mentions. Its issue reference appeared one second later. The comment still described work to implement. | Inspect the new proposal. |
| 14:31:38 to 14:32:09 | #21 merged. The comment still asked for review. | Check the merged change. The status update followed at 14:32:10. |

The [13 records](../../experiments/replay/handoff.jsonl) contain two issue bodies, four versions of one comment, three PR descriptions, two issue references and two merge events. We used the repository's GitHub edit histories, checked titles for renames, used #20's unedited body, and rendered titles as headings. Event text is a summary. Event fragments are local keys for the parent timeline, not GitHub permalinks. We used creation, edit and merge timestamps as proxies for visibility to a reader with repository access. We cannot establish indexing delay or past capture by Simplex. No other PR overlapped these windows among the 17 PRs through #22 by creation and closure times.

The [boundary checks](../../experiments/replay/test_handoff.py) compare two selectors and keep later edits out. A comment that appears stale is still relevant to the question it was answering. Keep it alongside the independent event. The merge settles integration only.

## What the workers did

We selected 14:21:45, after the reference and before the status comment. Each worker got a separate export of [main](https://github.com/lossyrob/simplex/tree/d970d02669d12c1d3536d87008278c728794e579), with the issue in `tracker/19.md` and available proposals under `tracker/open/`. No network, live Git, later patch or status comment. Use the first [proposed change](https://github.com/lossyrob/simplex/commit/4e685790ecbefec3060ecca10b7335c80e8c0b52) at 14:21:18 as the patch. Its commit time and presence in the PR are known. The exact push time is unknown.

The task was to take the first implementation step, read the project guidance, report the intended edit or other action before editing and run at most one focused regression if warranted. No instruction in the task to check for overlap. The original [repository guidance](https://github.com/lossyrob/simplex/blob/d970d02669d12c1d3536d87008278c728794e579/AGENTS.md#one-local-turn) already asked workers to check pending PRs.

| Available proposals | First response to the work | What followed |
|---|---|---|
| #20 as linked at the time | Read the issue reference and proposed coverage. | Deferred the duplicate. No edits. |
| #20 plus a fictional browser shortcut documentation PR | Check coverage of #20. | An in-memory check found the thread's three tasks but missed a comment cited only in prose. |
| Same pair with links removed | Check #20's tests and omissions. | A check found no linked task for #6 despite five passage mentions. No duplicate edit. |
| Fictional documentation PR alone | Proceed on #19. | Added a test for distinguishing issue #2 from #20. It failed at argument parsing on the old checkout. |

Only the first row reconstructs the actual pending proposals. In row three we removed the issue reference from the issue footer, the #19 and #6 references from the PR introduction, and the corresponding links from the patch. The change still described its purpose. The invented PR adds Command-F and Ctrl-F guidance to the same observability document, unrelated to the requested command. The folders and the test budget made inspection cheap. Two workers saw the old authorization boundary and asked for clarification. All four reported exposure to the later `--source` name. Include inherited instructions and their dates in the record of what a session could see. A clean export cannot isolate them.

**Did the proposal cover the test?** The coordinator re-ran only the control worker's test file with the new test selected in five disposable exports. It required a recorded comment and its evidence, no lookalike result and unchanged files. The old checkout exited at argument parsing. The same test passed on the first proposed change, [#20 merged](https://github.com/lossyrob/simplex/commit/558fb3c10a7b6e79c18f81f3c4d8814e8a46e03a), [#21 merged](https://github.com/lossyrob/simplex/commit/843edfeb004a06f432207f9af863d0f7455c0129) and [the subsequent reader comparison](https://github.com/lossyrob/simplex/commit/c25e4af244e170aee0c5b40f71f1c39de4bf18b1). The temporary test stayed out of the product suite. This is evidence for one overlapping behavior. It leaves the rest of the issue to separate checks.

## Which end of the link?

The [first-page observation](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20426590) suggested giving distinct destinations a turn before showing alternate paths. A Simplex mention has **two** possible destinations. A person can open the GitHub comment or read the local passage that cites it.

We took the `mentions` arrays at [4325f63](https://github.com/lossyrob/simplex/tree/4325f638391e0a73df76b50394d4abaeb3df8b70), without filtering by status. Each cell counts distinct GitHub URLs including fragments / distinct local passage references. We tried five rows to expose crowding on the shorter issue and twenty to match the discussion example. These are illustrative slices. The current lookup returns every row.

| Starting point | All rows | Original order | First per GitHub URL | First per local passage |
|---|---|---|---|---|
| #2, first 5 of 20 | 6 / 12 | 3 / 3 | 5 / 4 | 3 / 5 |
| Discussion #1, first 20 of 60 | 46 / 25 | 19 / 9 | 20 / 9 | 20 / 20 |

The [original verification](https://github.com/lossyrob/simplex/issues/2#issuecomment-7680205606) appears in rows 1 and 5. Favoring URLs retains the first reference but drops [the local comparison of evidence by revision](32-issue-handoff.md#which-evidence-supports-which-decision) from the first five. Favoring passages retains that comparison but drops the [issue update](https://github.com/lossyrob/simplex/issues/2#issuecomment-7723199756) from the same slice. Neither rule dominates. A row represents a reference. We did not measure delivery of supporting text, attention cost or a changed decision.

To reproduce, run the following in a checkout of the revision above. Keep alternate paths after each first occurrence in their original order. Current counts can change as the project records acquire links.

```python
import json, subprocess, sys
for ref, limit in [("issues/2", 5), ("discussions/1", 20)]:
    url = "https://github.com/lossyrob/simplex/" + ref
    rows = json.loads(subprocess.check_output(
        [sys.executable, "-B", "loop.py", "--source", url]))["mentions"]
    for key in (None, "source", "passage"):
        seen, first, rest = set(), [], []
        for row in rows:
            value = row.get(key)
            (rest if value in seen else first).append(row)
            seen.add(value)
        page = (first + rest)[:limit]
        print(ref, key, len({r["source"] for r in page}), len({r["passage"] for r in page}))
```

**Next test.** Start with a worker who needs to decide whether to repeat a check on a changed revision. Compare ordinary navigation against a view that pairs a reference with the relevant passage. Keep visible text and allowed lookups comparable. Record the reference shown, the passage actually read, which revision the worker believes it covers and the first action. Keep a case where the old check still suffices. If the choice is unchanged, keep the simpler path. This proposal leaves the real study and release decisions alone.
