# A correct answer can arrive too late

Crank 34 · [Approved question](26-regression.md#conditional-follow-up) · Started at `e5c308f`

**Check which version the reviewer saw. Let the agent examine the difference before reusing the answer.** A second claim appeared elsewhere in the README while a review was in progress. All seven lines around the reviewed sentence still matched. Applying the answer silently would have left the README saying both that the observations were invented and that they came from a live deployment.

## What stayed open

This is a simulation. The [catalog account](../../experiments/catalog/README.md) says the evidence was invented. It stayed fixed. The simulated reviewer accepted the style change in [the mixed edit](27-uncovered.md#what-the-reviewer-receives) and left this note.

> Keep “compact”. Still open — does the README consistently describe the catalog observations as invented? Check experiments/catalog/README.md.

Seeing exactly that document again generated no new request. The question remained open. A new version then said “uses invented observations and a compact Boolean model.” A positive answer about that version was on its way.

## Four ways the review could end

Each row begins from the same pending review. The columns show when a simulated recipient would apply the positive answer automatically. “Check” means the existing question stays open for inspection of the change. It creates no new question for Rob.

| What arrived before the answer | Same file name | Same sentence and three lines either side | Same whole README | What the evidence warrants |
| --- | --- | --- | --- | --- |
| No further change | Clear | Clear | Clear | Clear |
| “Production observations” replaces “invented observations” | Clear | Check | Check | Correct the claim |
| Another section says the observations came from a live deployment | Clear | Clear | Check | Reconcile the contradiction |
| Only the example heading changes | Clear | Clear | Check | Clear after a quick look |

Matching the whole text prevented both mistaken clearances and cost one unnecessary check of a harmless heading. In the last row even that check can be as small as reading the heading change. After a current assessment, redelivering the old answer had no effect. Retrying the current text did not recreate work or lose the outstanding question. In the simulation we also cleared the “Still open” note from current display when its question was resolved, keeping the earlier assessment available.

**The distinction that matters is between what someone last saw and what they settled.** The last seen version can advance while a question remains open. The earlier answer is useful evidence about its own version. The reviewer can ask whether any subsequent change affects it. This worked here with one question in ordinary prose. No permanent identifier for each word or line was needed.

## Is it worth maintaining more machinery?

For the current short README, I would use an ordinary version comparison and a brief note on any outstanding decision. Begin with the changes. Read the whole current document when context is missing or a claim crosses sections. Keep the prior wording accessible for deletions. Anyone can do this with the project history. I would defer a dedicated review service.

| Ending | Changes and open note, bytes | Whole documents and open note, bytes |
| --- | ---: | ---: |
| No further change | 1,913 | 6,323 |
| Same sentence changed | 2,955 | 9,565 |
| Contradiction elsewhere | 2,716 | 9,618 |
| Heading only | 2,498 | 9,564 |

Each row includes the same first two deliveries. Both strategies skip repeats. The 148-byte note accompanies each subsequent request while open. In the contradiction case the last 803 bytes show the new claim and the question. The distant sentence saying “invented” lies outside that excerpt. Even reopening the entire current document at that point brings the comparison to 5,863 bytes. A cold reader could need both. Neither total includes the shared source lookup, initial setup, writing and maintaining the note, or the time to decide.

A full reread with a version check is enough here if it also keeps unresolved questions visible. The smaller comparison costs an extra reference to the prior text and computing the difference. The experiment used local copies, an in-memory note and an exact text digest. It did not measure a savings in time or test persistence across sessions. If the cited source changes while the README stays still, a README digest alone gives no warning.

## Reproduce the result

Run `python3 -B experiments/alignment/rereview.py` with local Git history. The [script](../../experiments/alignment/rereview.py) prints the late request, the three ways of applying an answer and the costs. Five distinct changed documents in the disposable rehearsal all passed the checkpoint, reproduced the old three suggestions and left the same two catalog proposals outstanding. The review comparison ran alongside those checks. I supplied the judgments. The trials test which version receives the answer. Whether a fresh agent could independently reach it remains open.

## Proposed next crank

**35 · Does the opening still describe the project as its sources change?** Use actual personal project history from the [opening preview](22-opening.md#proposed-opening) to this checkpoint. Hold the proposed wording fixed. Review changes in what it cites, including the changing pause report. Compare the short note and ordinary version comparison with rereading the sources. Show which changes, if any, would require different wording, evidence or human judgment. Count routine updates that need no action. If the history cannot establish a needed claim, bring back the gap.

## Conditional follow-up

**36 · Put one concrete change in front of Rob.** Only if the claims are supported, prepare a reviewable local candidate in a disposable copy for the opening and the minimum changes to preserve earlier evidence. Show what the ordinary checkpoint would report on the candidate, which decisions remain open and what the reviewer would have to maintain. Compare with leaving the existing README in place. Stop if a new authority rule or substantive commitment is required. Bring back one adoption decision. No real README, checker or default changes, additional agents, publication or external posts.
