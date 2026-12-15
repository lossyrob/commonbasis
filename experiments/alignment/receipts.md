# When a finding changes under the same ID

**A reversal can look exactly like a retry.** Imagine a report saying that a checker missed new evidence. Later someone edits the report to say the checker picked it up immediately. The identifier stays the same. If Simplex receives only the edited version, its current README replay still recommends the original wording.

**My recommendation.** Keep a way to retrieve the version an investigator relied on. Compare new arrivals with that version before reusing the decision. An agent can clear a harmless rewrite, review a reversal against its sources or flag a missing original. Only escalate a consequential choice left after investigation. No change to the running checker is proposed for this turn.

## Which decisions should reopen?

Three [sample notes](contributions.ndjson) led to different kinds of decisions. In each case I supplied a synthetic paraphrase and a reversal. I kept the underlying catalog observations fixed.

| Finding | A reversal calls for another look at | What an explicit correction actually did |
|---|---|---|
| `c02` says the checker missed contrary evidence | Two proposed sentences, one about an earlier experiment and one about today's demonstration | Held both edits, kept their prior assessments and left the unrelated opening proposed |
| `c05` says someone had to supply candidate questions | The decision to keep a sentence about combining supplied checks | Reopened that decision. The draft stayed identical because no edit was being proposed there |
| `c04` says a rejection applied to a different workload | The [earlier choice to set this finding aside](routing.json). A reviewer should check whether that reason still holds before attaching it to any statement | Queued the correction. No passage was linked and no prior dismissal surfaced |

An identical retry needs no new review when the sources and target also match. A wording change calls for a comparison first. If meaning and scope survived, reuse the earlier judgment. A reversal or explicit challenge calls for reassessing the relevant decisions. The [earlier support test](../../docs/iterations/03-local-loop.md#what-changed-the-decision) explains how a sentence may still stand after a source is challenged.

## What the replay saw

The [experiment](receipts.py) ran seven variations on each of the three notes in disposable copies of [6f98bef](https://github.com/lossyrob/simplex/tree/6f98bef7935089244a6c715cfb135e6d02610356). Each variation began with the reviewed set. I compared the complete JSON assessment, pending work and proposed patch with the original.

| What arrived | Result across the three notes |
|---|---|
| Identical retry alongside original | All three reused the result |
| Paraphrase replacing original | All three reports and drafts unchanged |
| Reversal replacing original | All three reports and drafts unchanged |
| Original plus paraphrase under one ID | All three rejected as conflicting input |
| Original plus reversal under one ID | All three rejected as conflicting input |
| Reversal under a new ID alone, original retained | All three entered intake. No prior decision reopened automatically |
| Same new note with an explicit `corrects` link | All three entered intake. The two linked cases reopened three passage decisions. Only one case changed the draft |

The [replay](replay.py) checks conflicting records together in one input, then uses IDs to match reviewed decisions. It has no saved body from an earlier input to compare. Comparing parsed records with a saved copy outside the replay flagged all three replacements that reversed meaning, plus all three harmless rewrites. It ignored the three retries. Treating every difference as a reversal would have spent half those reviews on harmless changes in this constructed mix.

## A real correction during this turn

The [new account of the startup incident](../../feedback/discussion-1.md#w009) arrived as a separate discussion reply. Its authors explicitly corrected their earlier account. This differs from silently replacing a record in place. I traced it manually.

**Reopen** the belief that the assignments were lost, the timing of the follow-ups, whether both receivers noticed, and which cases the test should cover. The newly described behavior includes an agent recovering instructions from elsewhere before the original message arrived.

**Keep** the seven [synthetic results](handoff.md), the historical record of what we believed and the independent [coverage comparison](coverage.md). The test now carries the corrected account beside its limits. No new delivery scenario ran this turn.

## Reproduce and challenge

Run `python3 -B experiments/alignment/receipts.py` from a checkout with Git history. Python 3.9, 3.10 and 3.11 produced identical output on macOS, including with automatic Git line-ending conversion and cp1252 output enabled. The [unmodified replay](https://github.com/lossyrob/simplex/blob/6f98bef7935089244a6c715cfb135e6d02610356/experiments/alignment/replay.py) runs inside the temporary tree.

The distinction between paraphrase and reversal comes from the investigator. The comparison detects changed records. Interpreting their significance still requires judgment. An unchanged note can also cite a source that later changes. This comparison alone cannot detect that.
