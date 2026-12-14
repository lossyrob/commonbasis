# Which wording should an agent use today?

14 December 2026 · Crank 19 · Draft against `e8d9b9a` · [Why check the receiving text?](12-unlinked.md#after-the-field-report)

**Use these two passages for review.** Keep the account of the original experiment while its citation stands. State the assumption about B in the sentence that reports the result. The preview leaves the opening and the rest of the README alone. The neighboring paragraphs below show what the reader would see.

## Start with a failure

Suppose we want every server in a preview to serve the approved catalog. A and B pass, and an inventory says those are all the servers. Then someone discovers a second enrollment path.

In the [original experiment](../../experiments/catalog/03-bootstrap.md#what-happened), the fleet check still passed after someone recorded evidence of another server. **The checker uses only the evidence selected for the question.** Include both inventories and it reports a conflict. The results for A and B still matter. What needs another look is the claim that they cover the fleet.

The [first open question](../../experiments/catalog/03-bootstrap.md) is whether a fresh agent can find the affected conclusion, investigate it and leave the operator only the judgment that requires human authority.

## Run the first experiment

The [catalog experiment](../../experiments/catalog/) uses synthetic observations and a small Boolean model. It checks design assumptions, evaluates evidence within a declared scope and explores combinations of checks that could resolve an open question. The original checks use hand-selected evidence. A separate [alignment trial](../../experiments/alignment/) flags two conflicting inventories for the same snapshot. **Assuming B passes on this build**, that same run still supports delivery to A and B. The trial runs on demand and can only consider the observations supplied to it.

## If the author withdraws the account

Replace the first sentence of the failure example's second paragraph with this conditional statement.

If we record evidence of another server but leave it out of the question, the fleet check still passes.

Keep the rest of the paragraph and the complete summary. The link below the example still points to an open question. It makes no claim about who observed what. Resolve the withdrawal before using the historical sentence again, even if identical text returns.

## What the reader actually receives

| Reading | Ordinary generated patch | This preview |
|---|---|---|
| Example in context | Says someone eventually included the observation, then says it “never reached the decision.” A reader has to infer which decision. | Explains why the first check passed and what including both inventories changes. |
| Summary alone | Reports the A/B result without stating the earlier assumption about B. | Makes the condition explicit in the sentence reporting the result. Both outcomes come from the same run. |
| Withdrawal in the source file | Generates the identical patch, including the historical attribution. | Switches to a conditional claim about behavior. The next sentence still explains the mechanism. The question link and summary stay intact. |

**One unresolved question in the simulation.** What account, if any, does the author stand behind now? The [history and the live demonstration](09-commitment.md#from-intent-to-a-plan) need different evidence. The real account still matches the original. I supplied the editorial alternative for the simulated withdrawal. The software did not infer it.

**A consequence of improving the wording.** The ordinary replay recognizes its own saved edits. When I fed it this preview, it asked to locate three passages again. Two are the rewritten example and summary. The third was triggered by removing “original” from the nearby A/B sentence so it also works without a historical attribution. The [separate plan](09-commitment.md#how-to-resume) looks for the two earlier selection sentences even after its own recommended claims have been reworded. It asked for both locations on the saved patch as well as the new preview. Those are requests to reconcile text. Neither catalog run lost the supporting evidence.

## How to use this result

For the next review I would supply this [two-passage preview](#start-with-a-failure) with the [short evidence note](../../experiments/alignment/selection.md). Recheck the account and run the demo against the intended version before carrying either claim forward. Read the proposed text where it will be used, including any independently quoted summary. Check whether the meaning, the location or both changed before reopening implementation work. Keep the saved patch for reproducing the earlier experiment. The [opening](05-readme-intent.md) remains a separate editorial question.

For now a link from the [review guide](../../REVIEW.md) is enough. If people repeatedly have to reconcile competing drafts, consider showing the reviewed wording and its source revision beside the ordinary replay. Changing what the replay recommends would require a design decision. No default changed.

## Reproduce the read-back

Run `python3 -B experiments/alignment/consumers/preview.py` from a checkout with the starting revision and `09b36ce`. It reads the preview above, adjusts link paths for the repository root and prints the actual paragraphs from disposable README copies. It compares the saved patch, intact preview and simulated withdrawal. It also runs the ordinary replay and checks the new locations with the separate plan. The historical probe and the [live impact check](../../experiments/alignment/README.md#what-the-impact-check-found) support the conditional wording.

I inspected the text in those copies. No reader study, publication or claim of preventing a mistake follows. The [work-side clarification](../../feedback/discussion-1.md#what-the-traces-establish) makes the same distinction between a receiving record and what someone subsequently did.

## Proposed next crank

**What must survive a change of workflow?** Try one handoff using the existing short note and ordinary files. In disposable copies, compare an editor rephrasing the assumption about B with an editor claiming B actually passed. Work out which evidence still applies, what work becomes necessary and what result would close it. Compare with what the current tools flag. Keep only the information needed for the next person or agent to make that distinction. Stop before adding a schema, changing a default or involving another environment. This is a small test of the [proposed boundary for Simplex](../intent/design-review.md#how-the-two-definitions-fit).
