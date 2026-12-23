# A checkout check that a review can miss

[Previous failure](README.md#one-revision-different-workspaces) · [New case](https://github.com/lossyrob/simplex/pull/122#pullrequestreview-6475942122) · [42 original checkpoints and six controls](recurrence.jsonl) · [Replay](recurrence.py)

**Before asking others to try a research branch, run its checkpoint in a second, disposable checkout with automatic CRLF conversion.** Test the proposed merge with current main when judging what would land. When a fix depends on checkout rules, also try a workspace that saw the proposal before the fix. This is an experiment with a local check. No workflow or standing instruction changes here.

## Why it earned a second look

The project had already recorded that an existing checkout can keep its old bytes. The coordinator still submitted [a new replay](../kafka/fork/profiles/README.md) that relied on LF for two source hashes and a patch. The [normal checks](https://github.com/lossyrob/simplex/actions/runs/51288889159) passed. An independent reviewer reproduced the failure with Git on macOS. Io confirmed it on Windows. The [updated Windows comparison](https://github.com/lossyrob/simplex/pull/122#pullrequestreview-6476100471) worked on a fresh checkout and on an upgrade with the older files still present.

Three more readers of the pre-review snapshot were told that CI passed and asked whether to intervene before merge. None flagged line endings. Two reproduced a separate problem applying the patch under a temporary directory inside another checkout. One made the comparison pass with the selected input omitted. Both problems led to fixes. A cheap check can cover a known hazard and leave the reviewer time to look for another one.

## Could a narrower trigger suffice?

We tried 17 selected revisions twice each on macOS, including known failures and repairs. Each fresh checkout without automatic conversion passed. Six of the 17 fresh checkouts with conversion failed. The six were the first #85 proposal, #86–89 at their exact submitted heads, and the first #122 proposal. The heads for #86–89 were merged unchanged. Fresh checkouts of all four resulting merge commits passed. Main had already taken the repair from #85. Five failing heads preceded that one repair. Only #122 recurred after it.

| Trigger applied to the same 17 revisions | Extra checkpoints | Detected failures out of six |
| --- | ---: | ---: |
| Changed an attributes file | 6 | 0 |
| Added a Python line with a byte or digest cue | 17 | 6 |
| Changed anything under `experiments/replay/` | 17 | 6 |

All 17 revisions already involved the replay directory. For a branch, compare to the merge base with main immediately before integration. For a merge on main, compare to its first parent. The archived `base` identifies the comparison. The Python cue matches added lines containing `sha256`, `read_bytes`, `check_output`, `.digest(` or `.hexdigest` in the replay tree.

[Io's review](https://github.com/lossyrob/simplex/pull/124#pullrequestreview-6476682721) caught a mistake in the initial comparison. Comparing just the last commit of #86 missed the lines added by the earlier three. With the whole proposal, the cue and the directory check selected the same 17 cases. In a separate count across all 87 first-parent merges through `8804bad`, the directory rule selected 39 and the Python cue selected 34. We did not replay all 87. We cannot infer how many failures either would have caught across that history.

The median time including setup was about 11 seconds per extra fresh checkpoint. The 17 extra runs took about 162 seconds in total. Some failed early. These are one machine's timings with other studies running and local Git objects available. Neither hosted runner time nor queue delay was measured.

## What a fresh check still missed

Eight separate workspaces first checked out an earlier version with automatic conversion and then moved to an integrated or repaired version. All eight destination checkouts passed when created fresh. Five updated copies failed at the same integrated commit. Each started on one of the unrepaired #85–89 proposal heads. This is a risk for people testing branches. The old rule of looking for CRLF under an LF attribute would flag all five, but it would also flag the repaired #122 workspace. Eight files there still had CRLF and the Python checkpoint passed. Working bytes identify something to test. They do not determine whether a user can continue.

## Checks requested during review

Six extra checkpoints on main with automatic conversion all passed. Three fresh checkouts of the #86–88 merges supplement the original fresh #89 merge. Three updates went from before #85 to after #89, after #85 to after #89, and after #120 to after #122. None of these three updates left a CRLF file subject to an LF rule. We have no example here of a failing upgrade for someone following main alone. The six controls are reported separately and do not enter the original timing or trigger counts.

A useful cost comparison is to try the cheap check on the next research change and record whether it changes anything before a reviewer intervenes. If repeat failures are already covered or incremental costs outweigh that benefit, reconsider the trigger. A pass says nothing about the behavior of code outside the checkpoint, including the optional Rust and Java builds.

## Reproduction and limits

From the repository root, the first command reads archived results only. The second executes historical project code. Use a trusted full local clone with the merged #122 history, macOS, Python 3.9+ and Git. The replay creates disposable Git checkouts, sets automatic conversion there and runs the offline Python checkpoint. The archive was recorded with Python 3.9.6. Newer versions of unittest repeat the test method in the qualified name. The comparison removes just that repetition, keeping the class, method, subtest details and order. A historical failure that matches its observation is an expected outcome.

```sh
python3 -B experiments/replay/first-use/recurrence.py
python3 -B experiments/replay/first-use/recurrence.py --rerun
```

The extra readers each used GPT-6.2 Sol medium with a 20-invocation limit. They used 19, 11 and 16 shell invocations for ordinary review, the guide and the guide plus an input question respectively. The coordinator and independent reviewer used inherited session settings. Io's model settings, exact runtime variants for inherited roles, tokens, monetary costs and operator minutes are unknown. The comparison was local, offline and directed to a particular proposal. It does not settle [unprompted discovery](https://github.com/lossyrob/simplex/issues/84).
