# A comment changed the work before it proved anything

14 December 2026 · Crank 21 · One fictional editor release

**A closed ticket left rollback open.** Build 8 could read a file it wrote. The release planner needed to know if build 7 could read that same file after a rollback. When somebody said the rollback test had passed, the first job became finding the result. Scheduling another run immediately could duplicate work.

I recommend keeping the answer, its supporting evidence and the next action visible together for this handoff. A short note can do that. We have no reason yet to require another tool or a new record from the testing team.

## Four visits to the release

Open `experiments/alignment/rollback.html` locally to switch between the four visits and inspect the documents available at each one. The [source excerpts and expectations](../../experiments/alignment/rollback.md) are also readable here. The example comes from [the software factories discussion](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582).

| As of | What the planner can verify | All outstanding checks | What to do next |
|---|---|---|---|
| 09:00 · [Ticket closed](../../experiments/alignment/rollback.md#ticket-ed-412) | R77 covers 7 → 7 and R88 covers 8 → 8. | 8 → 7 | Arrange the rollback test. |
| 09:15 · [Pass claimed](../../experiments/alignment/rollback.md#ticket-comment) | Both earlier passes stand. The comment adds a lead. | 8 → 7 | Find and verify the claimed result before repeating work. |
| 09:30 · [Report updated](../../experiments/alignment/rollback.md#report-supplement) | R87 confirms 8 → 7 for Harbor.note with text and headings intact. Both earlier passes stand. | None | Stop pursuing this check. |
| 09:45 · [Help text edited](../../experiments/alignment/rollback.md#release-note-edit) | All three passes stand. | None | Leave the answer and action alone. |

The arrow runs from writer to reader. The ticket was closed throughout. The release note linked it, but there is no evidence the recipient accepted the extra work. No risk decision or authorization to release follows from a passing test.

## What a quiet update can hide

I compared each full set of answers and actions with [the expected actions](../../experiments/alignment/rollback.md#expectations-before-replay). Recomputing from the three documents matched all four times. Reusing the last action until an answer changed gave **one stale instruction in four visits**, at 09:15. The other quiet change at 09:45 was harmless. Counting alerts alone would treat those two visits alike.

[Discussion #1](../../feedback/discussion-1.md#a-quiet-stream-can-hide-stale-work) reported a different failure. Three unwarranted items stayed open even though there was no repeat alert. That prompted checking the complete list here. Moving R87 ahead of the older results and splitting the text across paragraphs preserved the pass. Copying R87 into the ticket alone left the question open. Changing either build, file, content check or outcome in the report withheld the pass and called for review. These controls say nothing about the cause of the field result.

## Was the view worth it?

One person who remembers the earlier evidence can do less reading by following the edits. For a new reader, the view supplies the connection between the release question and the three runs. We did not measure whether that reader would actually save time.

| Reading strategy over four visits | Material counted | UTF-8 bytes |
|---|---|---|
| Start over | All three documents four times, nine repeat opens | 2,408 |
| Reopen only changed documents | Three initial documents and three full revisions | 1,205 |
| Follow additions | Three initial documents and three new excerpts | 715 |
| Use the view | Maintainer reads the six excerpts once, reader takes four short answers | 1,162 |
| Use the view and verify R87 | Same plus the reader checks the 97-byte result | 1,259 |

The four short answers use 447 bytes for the count, three rows and next action. This deliberately favors the view. It excludes navigation, explanations and optional source reading. Verifying R87 alone reverses the 43-byte advantage over reading changed documents. The script itself still evaluates twelve document versions, including repeats. A careful reader and the view both avoided proposing a second run after the claim. **Zero test runs were demonstrated saved.** No actual tests of the editor took place.

Setup also required selecting the three checks, deciding which document could substantiate each pass, mapping the wording and writing a replay, page and six tests. The same investigator supplied the example, expected actions and mapping. Bytes count text only. They cannot price interpretation, maintenance or the cost of trusting a stale handoff.

## Reproduce the result

Run `python3 -B experiments/alignment/rollback.py` from the root. It reads the Markdown excerpts, compares the embedded data with the replay and prints both reading comparisons. Run `python3 -B -m unittest discover -s experiments/alignment -p test_rollback.py` for the controls. No network or server is needed.

The demonstration recognizes specific wording after whitespace normalization. It does not resolve contradictions, paraphrases or later withdrawals. The four explanations and order of edits are authored for this example. After reviewing changes to the example, `--build` on the replay refreshes only the embedded sources and answers. Review the explanations separately. There is no live integration.

## Proposed next crank

**What should reopen if a passing report is corrected?** In disposable copies of this case, append a correction saying R87 used a different file. Keep the original report visible. Compare a short source-linked handoff with the current view and direct reading. Check whether each approach reopens just the unsupported question, preserves the original observation with its correction and points to the right next action. Include a harmless correction as a control. Count stale instructions, needless work and upkeep. Stop before changing the demo, adopting a process or involving another environment.

I would test this before investing in new machinery. A reader who starts from yesterday’s true answer needs to know when to stop relying on it. If a short note can do that just as well, keep it simple.
