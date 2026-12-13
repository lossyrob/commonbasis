# Handing off a finding

Trial proposal for the [README experiment](../intent/first-trial.md). A working agent can stop after one sentence. A later reviewer should be able to continue without the chat.

## Leave a note

> I recorded contrary inventory evidence and the fleet answer stayed green until I added that record to the question myself.

That [existing report](../../experiments/catalog/friction.ndjson#L2) suffices. Reuse an ordinary work artifact when possible. Otherwise say what happened, including any doubt. No tagging, assessment of scope, claim lookup or search for documents to edit.

The person or tool collecting notes supplies the rest. In the [sample inbox](../../experiments/alignment/contributions.ndjson), each line carries the original `note`, a stable receipt `id`, a `source` path with line numbers and the source `revision`. Reuse the receipt on retry. Give a correction its own receipt and put the earlier ID in `corrects`. If the source is missing, keep the lead unresolved until a reviewer can recover it.

## Pick up the work

For a [direct correction](../../experiments/alignment/README.md#try-a-correction), preserve the previous assessment and flag dependent recommendations for review. Check which parts still have independent support before relying on them. The challenge alone supplies no contrary observation.

1. **Read around the note.** Recover the speaker, referent, conditions and qualifications. In [U12](../intent/conversation.md#u12) the assistant supplied the wording and Rob endorsed the direction. [U11](../intent/conversation.md#u11) limits how far to carry assent. A repeated summary adds no endorsement.
2. **Find what could change.** Search the baseline for decisions and passages that depend on the finding, including assumptions outside existing checks. Compare populations, versions and timing. Reproduce reported behavior where possible. Keep conflicting observations available and explain exclusions. Group reports of the same issue into one investigation with both sources.
3. **Leave a recoverable result.** For each affected question, save the receipts, target and revision, previous and current answers, what still holds, and the smallest proposed diff or reason for no edit. Name the next check or condition for reopening. Preserve earlier results when evidence changes. Reuse the result on replay unless a relevant input changed. A receipt reused with different content needs reconciliation.

**Example handoff for c02 and c03.** At `09b36ce`, the [second enrollment run](../../experiments/catalog/03-bootstrap.md#reproduce-the-finding) confirms the friction report. Recording the observation alone leaves the original fleet check green. Considering both inventories exposes a conflict. Without the completeness claim, fleet coverage is open and delivery to A and B still holds. The README's manual selection description stands. Recheck it if the checker starts finding challenges outside the supplied list.

Investigate factual gaps first. If a consequential choice remains outside delegated authority, give the operator one question with the alternatives, consequences and remaining uncertainty. For example, does the preview promise cover the second enrollment path? Inclusion means finding and checking those servers. Limiting the promise to A and B changes its scope. Record who decided, where the decision applies and when to revisit it. A risk decision supplies no test result. Publication requires separate authority.

## Follow a failure

[Rob's default](../iterations/02-relevance.md#follow-the-failure-to-other-consumers) applies to the investigator. A contributor can still stop after a sentence.

1. Describe what has to happen for the failure to occur. Look for other consumers of that mechanism, including indirect calls, copies and work in flight. Say which systems and revisions you could inspect.
2. Test each plausible path. Group consumers when the same evidence covers them. A shared mechanism warrants investigation. A failure on one path alone cannot settle another. Challenge an apparent pass with an input that exercises the suspected cause.
3. Repair and verify affected paths within your authority. Explain exclusions. If time, access or cost interrupts the work, leave the remaining paths, consequences and next check visible. Reuse the investigation until a relevant input changes. Bring a consequential decision to narrow coverage or accept remaining risk to its owner.

## Test the handoff

Give a fresh session the baseline and an unseen note. Withhold expected targets and review results. Compare with an ordinary review given the same input. Replay the note, then try an unrelated change and a different snapshot. Expect no duplicate work or spurious edits. Change the behavior and check that earlier findings survive alongside the new assessment. Count misses, needless edits, extra contributor steps and operator interruptions. Record any hint needed to find the decisive evidence. The samples exercise known cases. Discovery needs an unseen case.
