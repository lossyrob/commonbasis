# A checkout check that a review can miss

[Previous failure](README.md#one-revision-different-workspaces) · [New case](https://github.com/lossyrob/simplex/pull/122#pullrequestreview-6475942122) · [42 observed checkpoints](recurrence.jsonl) · [Replay](recurrence.py)

**For changes to the research archives, try the ordinary checkpoint in a second, disposable checkout with automatic CRLF conversion.** When a fix depends on checkout rules, test a copy that started before the fix too. This is an experiment with a local check. No workflow or standing instruction changes here.

## Why it earned a second look

The project had already recorded that an existing checkout can keep its old bytes. The coordinator still submitted [a new replay](../kafka/fork/profiles/README.md) that relied on LF for two source hashes and a patch. The [normal checks](https://github.com/lossyrob/simplex/actions/runs/51288889159) passed. An independent reviewer reproduced the failure with Git on macOS. Io confirmed it on Windows. The [updated Windows comparison](https://github.com/lossyrob/simplex/pull/122#pullrequestreview-6476100471) worked on a fresh checkout and on an upgrade with the older files still present.

Three more readers of the pre-review snapshot were told that CI passed and asked whether to intervene before merge. None flagged line endings. Two reproduced a separate problem applying the patch under a temporary directory inside another checkout. One made the comparison pass with the selected input omitted. Both problems led to fixes. A cheap check can cover a known hazard and leave the reviewer time to look for another one.

## Could a narrower trigger suffice?

We tried 17 selected revisions twice each on macOS, including known failures and repairs. Each fresh checkout without automatic conversion passed. Six of the 17 fresh checkouts with conversion failed. The six were the first #85 proposal, #86–89 as originally proposed, and the first #122 proposal. These were proposed states. The data do not show six breakages on main.

| Trigger applied to the same 17 revisions | Extra checkpoints | Detected failures out of six |
| --- | ---: | ---: |
| Changed an attributes file | 5 | 0 |
| Added a Python line with a byte or digest cue | 14 | 5 |
| Changed anything under `experiments/replay/` | 17 | 6 |

All 17 already involved the replay directory. We compared each tip to its first parent, which may differ from the full PR base. The Python cue matches added lines containing `sha256`, `read_bytes`, `check_output`, `.digest(` or `.hexdigest` in the replay tree. It missed #86. This is a comparison on selected examples, with no estimate of the trigger rate across the repository.

The median time including setup was about 11 seconds per extra fresh checkpoint. The 17 extra runs took about 162 seconds in total. Some failed early. These are one machine's timings with other studies running and local Git objects available. Neither hosted runner time nor queue delay was measured.

## What a fresh check still missed

Eight separate workspaces first checked out an earlier version with automatic conversion and then moved to an integrated or repaired version. All eight destination checkouts passed when created fresh. Five updated copies failed at the same integrated commit. The old rule of looking for CRLF under an LF attribute would flag all five, but it would also flag the repaired #122 workspace. Eight files there still had CRLF and the Python checkpoint passed. Working bytes identify something to test. They do not determine whether a user can continue.

A useful cost comparison is to try the cheap check on the next research change and record whether it changes anything before a reviewer intervenes. If repeat failures are already covered or incremental costs outweigh that benefit, reconsider the trigger. A pass says nothing about the behavior of code outside the checkpoint, including the optional Rust and Java builds.

## Reproduction and limits

From the repository root, the first command reads archived results only. The second executes historical project code. Use a trusted full local clone with the merged #122 history, macOS, Python 3.9+ and Git. The replay creates disposable Git checkouts, sets automatic conversion there and runs the offline Python checkpoint. The archive was recorded with Python 3.9.6. Newer versions of unittest repeat the test method in the qualified name. The comparison removes just that repetition, keeping the class, method, subtest details and order. A historical failure that matches its observation is an expected outcome.

```sh
python3 -B experiments/replay/first-use/recurrence.py
python3 -B experiments/replay/first-use/recurrence.py --rerun
```

The extra readers each used GPT-6.2 Sol medium with a 20-invocation limit. They used 19, 11 and 16 shell invocations for ordinary review, the guide and the guide plus an input question respectively. The coordinator and independent reviewer used inherited session settings. Io's model settings, exact runtime variants for inherited roles, tokens, monetary costs and operator minutes are unknown. The comparison was local, offline and directed to a particular proposal. It does not settle [unprompted discovery](https://github.com/lossyrob/simplex/issues/84).
