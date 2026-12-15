# The change described the new work. One link ruled out a repeat.

14 December 2026 · Crank 25 · First checkpoint of the second approved pair

**Add one step to the planned rollback demonstration.** Between a closed ticket and the matching test result, introduce a comment claiming the test passed. Keep rollback unverified. Switch from arranging a run to finding and checking the claimed result before repeating work.

That instruction was recoverable from the added lines alone. A reader starting cold also needs the earlier tests that should stay valid and the work the project has already done. I recovered those from three lines of surrounding context and one link supplied by the update.

## Answer from the historical record

I compared the pause at `76f321d` with its direct successor `974c555`. The latter records [the clarification](03-local-loop.md#turn-20) and the [revised proposal](14-meaning.md#after-the-maintenance-replay). This is a reconstruction by someone familiar with the project. The later outcome is excluded from the input comparison.

- Keep the fictional release note, ticket and test report. Preserve the original build 7 result and the pass for 8 reading its own file. Neither settles 8 writing and 7 reading.
- Record the expected action before inspecting the view at each step. Arrange the missing test, look for the claimed result once there is a lead, then stop pursuing this check only on matching evidence. An unrelated edit should change nothing. Compare repeat reading with setup included.
- Leave the [earlier wording comparison](14-meaning.md#what-the-tools-returned) alone. It already showed that changing an assumption to a claim of a pass left previous warnings unchanged. The new question is whether a reader gets a different action while the answer stays open.
- At the time, the [triggering report](../../feedback/discussion-1.md#same-status-different-remedy) described a replay on known relationships. A proposed remedy had become inadequate. The forward comparison was still pending. Neither prevention nor savings had been established. Nothing authorized a schema, new reporting duty, external pilot or change of defaults.

## How much context was enough?

| Text available across the five changed files | UTF-8 bytes | What I could recover |
|---|---:|---|
| Added lines only | 5,187 | The new step, changed action, control, limits and a pointer to an earlier finding. Missing the explicit same-build setup and what the earlier tools actually compared. |
| Added lines plus up to three lines on either side | 8,291 | Also the prior checks and what they cover. The earlier comparison is still only referenced. |
| Nearby lines and the cited “What the tools returned” section | 10,147 | Also the two earlier variants, their unchanged warnings and why a new rollback step adds information. |
| All five updated documents | 143,670 | Same action and scope. More history, including how the earlier trial was run. |

This comparison charges for the new side of each change, including repeated text in the queue and pause report. It excludes removed lines, patch headers and the later result. The full documents include two growing logs. A reader who already knows which two files matter could instead open the complete proposal document and feedback log for 43,544 bytes. This case did not require reviewing a deletion.

Run `python3 -B experiments/alignment/changed_context.py` with local history. Use `--show nearby`, `--show linked` or `--show full` to inspect the text. The script measures source text and locates phrases. I judged what the passages support. No independent reader, token charge or time saving was measured.

## Check against the next record

After recording that reconstruction I checked `704136d`, the following commit. Its [four visits](15-rollback.md#four-visits-to-the-release) and [expected actions](../../experiments/alignment/rollback.md#expectations-before-replay) agree at all four points. The 09:15 comment is the added step. The earlier passes remain intact. The later result also shows what an update based only on a change in answers would miss.

The historical update included the author's own interpretation and a rewritten task. It tests recovery of that decision from the record. It cannot establish independent discovery from an unprocessed source. This leaves a specific question for the [authorized second investigation](18-reread.md#conditional-second-crank). Which edits actually carried the changed work to both readers?
