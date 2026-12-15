# Simplex directs its development

14 December 2026 · [Direction](../intent/design-review.md#directing-development) · [Project view](../../NEXT.md) · [Method](../design/project.md)

## Starting point

At `fabc1d6`, 47 tasks had recorded outcomes, three were waiting and the sole eligible proposal was to investigate where verification notes belonged in the old log. The notes had already been corrected. The error was real. Its recurrence would matter if a decision relied on a disputed result. Rob's change of direction made recovery of commitments across sessions more useful to pursue now. The agent deferred the investigation and kept the three other waits.

The [last adoption](03-local-loop.md#turn-37) changed the README locally. It preserved the original three-edit trial and left two catalog edits pending. The current design overview still claimed the earlier text was in use. This was known at design review. Looking for other readers turned up a second, ambiguous statement in the review guide at the same revision. Its opening described the proposed edits together as under review. The alignment instructions already distinguished the two cases.

## Merging the baseline

Rob merged [PR #4](https://github.com/lossyrob/simplex/pull/4) while the milestone was underway. The tree at `8c55d6c` was identical to `fabc1d6`. The README and its checks were now on main. The historical adoption record still describes the narrower authorization at the time.

The old history reader followed only the first parent. On main, `git log --first-parent --format=%h 8c55d6c -- NEXT.md` returned one revision. Running the reader against the merged queue produced only checkpoint 37. The original commits still existed. Following the history of the file through the merge yielded 41 candidate revisions, including repeated updates to the same checkpoint.

## What changed the work

A new direction displaced the placement investigation. The project now links the old task to a reason to wait and to a condition for reconsideration. The catalog decision, release study and independent case retain their own limits.

**A merge changed the recommendation.** The [loss of visible history](#merging-the-baseline) was unexpected. A person noticed the merge and the agent tested the consequence. The agent added it to the plan, repaired the reader and checked the result. The new view recovered all 37 numbered checkpoints. A regression test builds a small repository and merges a branch containing multiple reports. The other first-parent consumer, the [fixed historical comparison](../../experiments/alignment/opening_basis.py), still reads its original ten revisions and passed unchanged.

**A correction changed two assessments.** The first plan included a correction for readers and a separate check of project continuity. After editing the overview and review guide, the preview replaced both suggestions with requests to recheck their sources. The third commitment remained independent. The agent reviewed the new descriptions, checked the live two-edit proposal (2,144 bytes) and the original three-edit replay (2,894 bytes), and retired the correction. The historical trial and its saved input remain intact.

**What remains open.** Can an unfamiliar participant take the right action given these sources? A new process can reconstruct a plan. Only a fresh participant can test whether our evidence and instructions are sufficient. The [discussion](../../feedback/discussion-1.md#reusing-observations) also raises the cost of maintaining and reading the selections. The next useful observation is a real handoff, including what someone still has to reconstruct.

## A second input during the work

The [reply on passage availability](../../feedback/discussion-1.md#reusing-observations) arrived during verification. After the agent added it to the cited section, the planner withdrew the previous handoff suggestion for review. The reading and continuity assessments stayed in place. The agent added `--references` and revised the proposed comparison to ask what evidence actually reached the reader. This was an ordinary change to the plan. It provides no causal evidence about anchoring.

## Cost and limits

Three commitments use fourteen selected source locations. Several are whole files. Their breadth is a cost when unrelated text changes. The agent had to select the sources, interpret the consequences, write the assessments and review new fingerprints. Previewing the project also runs the local test suites. This first use establishes neither net savings nor general discovery. Watch for unnecessary reviews, missed dependencies, and requests to reconstruct context at the next handoff.

At review, 110 tests passed on Python 3.9, 3.10 and 3.11. Local Chrome showed the three commitments, source navigation and the 37 prior checkpoints at 1280, 390 and 320 pixels. A rehearsal of the existing inventory correction still surfaced both catalog claims. No release study or independent agent comparison ran.

## Restart check

At [6d183ca](https://github.com/lossyrob/simplex/commit/6d183cac30613e32ed73d4f1ced4e468a4f71fc8) an exported copy had no Git directory, generated dashboard or saved plan at the start of the check. A new process reproduced the same plan text from the tracked inputs. Refresh regenerated both outputs. The fourteen reference locations matched the observations. An edit in the copy to the overview's description of the original trial triggered two reviews while retaining the handoff suggestion. The copy could not recover historical Git navigation. This separates recovery of the current plan from verification of history, and neither demonstrates independent reasoning.

The [discussion update](../../feedback/discussion-1.md#project-planning-feedback) reports the result. Issue #2 was unchanged at intake. Rob reviews the milestone PR against main. Approval and merge remain with him.
