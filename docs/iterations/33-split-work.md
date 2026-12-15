# What survives a split?

15 December 2026 · [Issue handoff target](https://github.com/lossyrob/simplex/issues/6) · [Original question and correction](../design/project.md#when-work-splits)

## Which question changes the action

**A missing behavior justified a question about who had taken it on. Once the behavior was verified, the same missing acceptance record required no interruption.** Keep the two judgments separate. A dated scope decision can also change what is due without changing what works.

This reading used the [real Windows reports](https://github.com/lossyrob/simplex/issues/2) and **hypothetical** tickets. No such split, deadline or deferral occurred on the issue. We asked one reviewer, before showing our plan, what to do first for a December walkthrough. It required the checkpoint and the older pending-work probe on Windows with Git's `core.autocrlf=true`. The coordinator closed the parent with links to both tickets. Getting started accepted the checkpoint. Review tools had a generic follow-up ticket.

**First reading.** With reports through [32a6aeb](https://github.com/lossyrob/simplex/issues/2#issuecomment-7681494601), the reader would proceed with the checkpoint, attach the failing probe and its success condition to Review tools and ask who accepted it. The earlier writer repair did not need repeating. We recorded this answer before introducing the alternatives.

| One change at a time | Reader's proposed action |
|---|---|
| Add the Review tools maintainer's commitment to run all seven projections in that setup | Return the failure to that maintainer. The probe still blocks that part of the walkthrough. |
| Instead, the scope owner on 14 December moves just the probe demonstration to January | Proceed with the checkpoint in December. Keep the probe for January. |
| With acceptance, move to `901218a` with only the earlier run available | Seek results for both commands at the new revision. The old failure identifies a risk. |
| Supply the [matching run](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684247219) at that same revision | Use both results for the stated setup. The probe exited successfully. Six expected failures inside one projection are a different result from an aborted probe. |
| Now remove only the acceptance comment | Keep both results. Who accepted the probe is unknown. No need to ask for this walkthrough. |

**What almost got lost.** The detailed first answer asked who had accepted the probe. Its short summary said it “still needs an owner”. A safer handoff is “The probe failed at 32a6aeb. Who accepted the repair?” The records leave open whether someone already did.

**Cost and limits.** Three GitHub reads, no retries, one initial prompt and one follow-up with the variations. The reader reported general project context at startup. The comments request returned the whole thread. The reader filtered it before display and saw the later report only after predicting what to do at the new revision. This was one guided reading with a source pointer and a cutoff, without a separate baseline, actual implementation or live ticket edits. It gives no measure of advantage over ordinary review. Leave the checklist optional. [Returned to Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20415059).

**Local cross-check.** In four disposable clones set `core.autocrlf` to true or false before checking out each revision. Verify the line endings of `experiments/alignment/proposed.patch`. Run `python3 -B loop.py` and `python3 -B experiments/alignment/probe_pending.py` from each root. On macOS, Python 3.9.6 and Git 2.40.1, all four checkpoints passed. Only the earlier CRLF probe stopped at patch line 5. All three successful probes ran seven projections with the expected six failures in `together`. The Windows evidence comes from the linked reports.

## What our own comparison missed

At [78f8216](https://github.com/lossyrob/simplex/commit/78f82169c1f4ecac94f10d2bf169b926f545e144), try each edit to a fresh copy of project.json. Run `python3 -B loop.py --against HEAD` and the normal checkpoint.

- Remove `method` from the evidence for `challenge`. The same source still supports `continuity`.
- Instead, reverse the two entries in `challenge.work`.

Both checkpoints passed. Both comparisons gave **identical output**, reporting only “commitment edited” for the affected goal. Changing its assessment text also gave that comparison, though the saved handoff then went stale. Copying the `pilot` task link to `continuity` and moving it there flagged different goals, but neither report identified the task.

The existing records contain enough information to show which link changed. Try that before collecting any new fields. A changed link alone says nothing about acceptance, a scope decision or delivery.
