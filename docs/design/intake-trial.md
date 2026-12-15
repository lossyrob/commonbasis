# Intake trial · Who supplies the next question?

Proposed handoff at `2826e2b`. The [four original sample notes](https://github.com/lossyrob/simplex/blob/2826e2b5382d7f21d4df3e37a4e7b6a78c9a356f/experiments/alignment/contributions.ndjson) include the second catalog friction report but omit the first. I reviewed it manually. See the [follow-up](session-trial.md#what-the-next-revision-learned) for the later addition.

## As received

> I had to know which questions to put in ask before the checker could tell me what was worth investigating.

Source at `2826e2b` · [friction.ndjson, line 1](../../experiments/catalog/friction.ndjson#L1) · recorded location `check.py / fleet`.

**Intake.** Keep the sentence and source together under one [receipt](agent-protocol.md#leave-a-note). Attach later findings separately. The existing sentence and location sufficed. No extra contributor work. As reviewer I followed the second report back to the file, copied the first report’s locator and revision, and searched beyond the [original five questions](https://github.com/lossyrob/simplex/blob/2826e2b5382d7f21d4df3e37a4e7b6a78c9a356f/experiments/alignment/claims.json) for the relevant wording.

## Reviewer’s finding

Does the [README’s claim about exploring combinations](../../README.md#run-the-first-experiment) imply that the tool invents investigations? I ran both catalog examples. With A and B passing, the [fleet case](../../experiments/catalog/catalog.json#L55) offered only inventory reconciliation. The [checker](../../experiments/catalog/check.py#L67-L68) reads proposed questions from `ask`. The [separate replay](../../experiments/catalog/test_propagation.py#L8-L37) clears `ask` and tries subsets of five named checks. After B passed, it still reported `open` and offered two alternatives, inventory or coverage of the remaining servers.

**Keep the wording.** The replay demonstrates combining checks. Both paths rely on someone supplying candidates. This report concerns choosing what to investigate. The neighboring report concerns which observations enter a verdict. Leave the two evidence-selection passages alone.

## On the next arrival

- **Retry.** Have the receiver reuse the original receipt and finding when the note and relevant inputs are unchanged. Count one report, with no new review or operator request.
- **Changed inputs.** Recompute affected options if the pool changes. Revisit the wording if the tool starts proposing checks outside the pool or the README starts promising that ability. Keep the earlier result with its revision.
- **Missing context.** Suppose only “It still says open” arrives. Preserve it unassigned. Look for the originating run, then ask the contributor which check and inputs they used if necessary. Retry routing when those arrive. Several [different branches](../../experiments/catalog/02-propagation.md#replay-a-fork-in-the-work) say `open`.
- **Operator.** No decision here. If fleet coverage remains unknown and someone wants to proceed anyway, bring the [risk owner](../intent/conversation.md#u08) the choice to wait for coverage or accept the risk of unchecked servers. Record any acceptance separately from the check result.

## Next test for the model session

Give a fresh reviewer the baseline and raw report. Withhold this assessment. Can they find the combinations sentence without a hint and explain both candidate lists? Replay the receipt, then hypothetically remove `others` from the replay pool. Score the branch after B passes. Expect zero duplicate reviews on retry, then a revised plan. Only inventory remains, even though the status stays `open`. An unchanged plan, a README edit or an operator interruption counts as a miss.
