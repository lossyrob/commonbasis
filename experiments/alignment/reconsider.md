# What can an unchanged draft hide?

The README says the example explores combinations of checks. A [contributor](contributions.ndjson) had to supply the candidates. We deliberately kept the sentence because it makes no promise to discover candidates. Now imagine two ways that decision could go wrong.

1. The note was filed, but never reached the review of that sentence. Restore the connection and review it.
2. The review still names the note. Its contents now say the checker discovered the candidates on its own. Compare the accounts and their sources before relying on the old explanation.

**Both gave exactly the same proposed README patch and an empty intake queue.** In the second case even the full replay report matched the original. The reversed note was invented for this test. The original contribution is intact.

## Two comparisons that changed the next action

For this decision, the [saved judgment](edits.json) names `c05` as expected support. The [replay](replay.py) records which notes reached each passage. The [experiment](test_reconsider.py) also keeps a copy of the note as reviewed so it can compare the current record with the earlier one. The replay itself does not save that copy.

| Does the recorded decision list the expected note? | Does the incoming record match the reviewed copy? | What to investigate |
|---|---|---|
| Yes | Yes | Neither fault indicated. Other failure modes remain possible |
| No | Yes | Restore the route to the specific decision and check the result |
| Yes | No | Reassess what changed and whether the old reasoning still holds |
| No | No | Restore the route and reassess the changed evidence together |

Either comparison alone leaves two pairs of cases indistinguishable. Together they separate all four here. Without a historical decision record or a reviewed copy, leave the corresponding answer unknown. A successful replay today cannot reconstruct yesterday's delivery.

### What the replay actually saw

I changed the [routing](routing.json) in a disposable copy so the note went to a destination no passage uses. Intake still considered it handled. The `combinations` row changed from `retain` with `c05` to `unchanged` with no note. Both leave the sentence alone. Separately I replaced the note body under the same ID, leaving the destination intact. The replay matched by ID and repeated the old explanation. Combining both faults again produced the missing route in the row.

All four runs produced the same nonempty [saved patch](proposed.patch) and the same catalog comparisons. Appending a space to the note also registered as a version difference. A change is a reason to compare meaning. It cannot by itself justify reversing a decision or rewriting the README.

## Limits of a connection

The result depends on already knowing which decision should have received the note. A requirement nobody identified, a source that changed behind an unchanged note and a reviewer who overlooked a contradiction can each escape both comparisons. A decision listing a note shows a recorded association. Whether a person or agent retained the decisive information and used it in reasoning is a further question. The [work-side follow-up](../../feedback/discussion-1.md#digest-2) illustrates why that matters.

For an investigation, first recover the decision, expected support and version used, preferably from existing records. If any is missing, say which diagnosis remains open. Revisit this advice if retrieving them costs more than a fresh review, or the [version comparison](receipts.md#which-decisions-should-reopen) misses a material change. No new logging obligation was adopted.

Run `python3 -B experiments/alignment/test_reconsider.py` from the repository root for the four histories and controls.
