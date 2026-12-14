# Which warnings would disappear?

Crank 32 · [Approved challenge](23-readers.md#conditional-challenge) · [What changed in the rehearsal](25-rehearsal.md)

**Keep the earlier example reproducible. Hold off on adopting the change to the checker.** The rehearsal let us revise the opening without rewriting history. It also removed two warnings we would want to keep. A check can serve a purpose nobody recorded when they built it.

Consider two edits to the very same sentence. One changes “small” to “compact.” The other removes “synthetic” from the description of the observations. Losing that word makes it harder to tell whether the example is evidence from a real deployment. The old checkpoint stopped both edits because it compared every character of that line in a saved patch. The revised checkpoint passed both because nobody had asked it to check the origin of the observations.

## Same changes on both versions

Each row starts from a clean version of its own document. The existing version has today's opening. The rehearsal has the [hypothetically accepted draft](22-opening.md#proposed-opening). “Pass” means the checkpoint would keep offering the same next work without raising the edit. No case represents permission to publish.

| Change | Existing checkpoint | Rehearsal | What needs attention |
| --- | --- | --- | --- |
| Remove “synthetic” | Patch mismatch | Pass | Restore the evidence qualification or substantiate a change |
| Change “small” to “compact” | Patch mismatch | Pass | None |
| Give agents authority to accept all risks in the principles | Pass | Pass | An existing gap. Reconcile with human authority |
| Rename the adjacent example heading | Patch mismatch | Pass | None |
| Add “Every tool already shares all project decisions automatically.” before the example | Patch mismatch | Pass | A goal became an unsupported claim about today |
| Replace the tracked limit on manual evidence selection with automatic selection | Locate passage and patch mismatch | Locate passage | Recheck the summary. The example proposal remains |

**Two incidental stops disappeared on consequential edits and two disappeared on harmless edits.** The authority reversal escaped both versions. The old comparison could draw attention to text in a patch without giving the reader any reason why it mattered. The raw current diff still changed in both newly missed cases. The six passage assessments, evidence comparisons and next work stayed identical to those in the unchallenged rehearsal.

## What still worked

All five challenges specific to the new opening stopped the checkpoint and identified the opening. We changed the design claim, turned a qualified goal into a promise of support today, restored the original paragraph, substituted the earlier proposal and duplicated the preview. Both pending catalog edits survived each time. Two of these five challenges left the current patch byte-identical. Checking that patch alone would miss them.

Separately I changed only the historical heading. The original comparison failed while the current report stayed identical. Restoring the input restored a passing checkpoint. In all eleven changes to the live rehearsal the three original suggestions still reproduced.

Run `python3 -B experiments/alignment/opening_challenge.py` with local Git history. The [script](../../experiments/alignment/opening_challenge.py) uses the [Crank 31 simulation](../../experiments/alignment/opening_rehearsal.py) unchanged. Six paired cases, five additional opening challenges and one historical control give 18 changed-input runs per interpreter. The first attempt stopped on the first case because my harness expected four failures. The four failed comparisons also caused a fifth failure counting completed histories. I corrected the expected count and reran the complete matrix. No change to the candidate or live checks.

Final runs on Python 3.9, 3.10 and 3.11 agreed and took 26–29 seconds each locally. The [copy costs](25-rehearsal.md#what-changed-in-the-copy) exclude engineering time. These are constructed counterexamples. We measured neither a general miss rate nor the cost of a person interpreting a warning.

## Design implication

The [three loops](../intent/design-review.md#three-loops) come together when we replace a check. Project work changes a passage. Knowledge maintenance keeps the earlier evidence and today's assessment distinct. Model evolution asks **which changes would stop getting anyone's attention if we adopted this improvement?** Running old and candidate checks side by side gave us a concrete answer.

I would keep a reproducible historical input and a separate, explicit record of the reviewed version. Before relying on the latter, show an agent what changed outside the reviewed edit. Let it examine the relevant sources and explain what still holds. A missing qualification warrants investigation. Rewriting who can accept risk would require Rob's judgment if someone actually proposed that change. A harmless rewording should be cheap to dismiss. This is a proposal. No new review rule, default, README or real authorization has been adopted.

## Proposed next crank

**33 · Can an agent see what an approved edit did not cover?** In disposable copies, combine the simulated opening decision with the five changes outside the tracked passages above, separately and once with two changes together. Use the approved opening alone as a clean control. Compare the existing checks, showing the remaining changes with context and reviewing the entire document. Account for omissions, irrelevant review, duplicate warnings, amount reread and any missing source needed to make the call. Show the actual review a person or agent would receive. Distinguish exposing the change from understanding it. Stop if the comparison needs a new authority rule.

## Conditional follow-up

**34 · Does one review stay settled when the next edit arrives?** Only if 33 surfaces the consequential changes, simulate a reviewer clearing a harmless change while a consequential one stays open. Repeat the same input, then change it again before the earlier review returns. Check that the previous answer cannot clear later text, that repeated work stays bounded and that the original example and pending catalog work survive. Compare the cost with simply rereading this short README. Bring back a recommendation, including whether the simpler alternative is enough. Stop before changing live behavior, accepting wording, adding agents or posting externally.
