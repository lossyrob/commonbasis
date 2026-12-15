# A current copy can give outdated advice

14 December 2026 · Crank 22 · Two disposable copies of the [fictional release](15-rollback.md)

**The report corrected the file name. The rebuilt view still said “No more testing needed for this check.”** Its source panel contained the correction. All six existing demo tests passed. A reader who followed the link could see what the view missed.

The only rollback run, R87, succeeded on Bay.note. The release requires Harbor.note. Preserve the run and its correction together. **Arrange the 8 → 7 test for Harbor.note.** It remains unverified. We have no evidence that it failed. Both same-build passes stand. A separate correction to the report time changes no action.

## What reached the reader

I recorded [the two additions and expected actions](../../experiments/alignment/reopen.md) before replay. Each addition went into the same report section in a separate copy. The original sentence and link survived. I scored the latest answer in each copy, including the full list of open checks.

| What the reader used | Different file | Corrected time | Wrong actions in two cases |
|---|---|---|---|
| Current documents read in context | Arrange 8 → 7 for Harbor.note | No run due | 0 |
| [Earlier handoff](../../experiments/alignment/reopen.md#handoff-before-either-change) read alone | Says no run due | No run due | 1 |
| Handoff with current R87 link followed | Arrange 8 → 7 for Harbor.note | No run due | 0 |
| Rebuilt view's summary | Shows zero open and says no test due | No run due | 1 |

No strategy proposed an unnecessary test. The error was an omitted test. Reading the expanded report in the view supports the same correction as following the link. I wrote both examples and judged the readings myself. No independent reader participated and no editor test ran.

The [revised handoff](../../experiments/alignment/reopen.md#handoff-after-the-file-correction) keeps the original run accessible and names its narrower scope. The timestamp correction requires no handoff edit. Neither case changes the ticket, grants a deferral or authorizes a release.

## What the checks established

The freshness check flagged both copies before rebuilding. After rebuilding, both copies matched their inputs. The replay looked for the original passing sentence anywhere in the report. Appending a correction left that sentence present. The earlier [controls](15-rollback.md#what-a-quiet-update-can-hide) replaced details in the sentence itself. Those checks could pass while this case failed.

The same result fed the printed answer, open count, test rows and next action. The page also carried a fixed explanation that all three results still applied. In Chrome the final visit showed that explanation in both copies. Expanding the report revealed both the original and the correction. The four-visit demo cannot represent the time of a fifth event. This test used the last visit in each copy as a readout and retained the original history separately.

**Design implication.** A changed source is a reason to review an answer. Rebuilding the copy does not discharge that review. For this case I would keep the short linked note and recheck the cited result when it changes. The difficult question for Simplex is how to get that correction to whoever is about to act.

## What each approach cost

| Reading or maintenance | File correction | Time correction |
|---|---|---|
| Read all three documents | 850 bytes | 817 bytes |
| Read only the addition with prior context | 127 bytes | 94 bytes |
| Read the note and current R87 section | 483 bytes | 450 bytes |
| Read the note and all three linked sections | 828 bytes | 795 bytes |
| Read just the view answer | 111 bytes, wrong | 111 bytes, correct |

The note cost 257 UTF-8 bytes to write, two source checks and one 236-byte replacement across the two cases. The view required two freshness reviews and two rebuilds. It still needs interpretation or a change in how it handles corrections. Direct reading maintained no extra artifact. Text sizes omit navigation, judgment and implementation effort. No time saving is established.

Run `python3 -B experiments/alignment/reopen.py` from the repository root. It makes two temporary copies, verifies the handoff links, checks freshness, rebuilds and runs the existing demo tests in each copy. It prints the report additions and the answers actually embedded. The table above compares those answers with the recorded expectations. A successful run reproduces the discrepancy. The original demo and normal checks stay unchanged.

## When to pause

**Try two named cranks on one approval now.** Keep the full checks and separate records after each. Interrupt Rob between them when his answer could change what happens next. This is a proposal for one pair.

[Crank 13](03-local-loop.md#was-an-earlier-checkpoint-needed) completed seven related investigations without a mid-block decision or redoing the first results. [Cranks 17 and 18](03-local-loop.md#turn-17) followed one withdrawal from linked to unlinked uses without an operator intervention. Conversely, [Crank 16](03-local-loop.md#turn-16) needed separate authority for fresh readers and a reply. [Crank 20](03-local-loop.md#turn-20) gained a different next experiment from the factory discussion. These examples support trying a bounded pair with a real opportunity to stop.

Before continuing, verify the first result against a source and a harmless control, account for any disagreement, check new evidence and confirm that the second question still follows. A demonstrated miss inside a disposable example can be a useful result. Stop for a failed project check, unexplained discrepancy, changed priority, ambiguity that changes the next action, or a result that deserves Rob's judgment before more work. Also stop for new authority, risk, external action, scope, design adoption or a change to defaults. Never substitute another task.

At the end report how many approval interruptions were avoided, any work redone, any point where Rob's earlier input would have helped and how many decisions he now faces. I would try three only after two pairs with no missed decision, material rework or overload at review, and only with a useful third question. Ask Rob whether the combined report was easy to review. Keep individual pauses for consequential work.

## Proposed next crank

**23 · Can a correction reach Simplex's own next recommendation?** In disposable copies of this checkpoint, append a later clarification to the file correction. Suppose the ticket comment referred to a second, unfiled Harbor.note run. The right first step becomes finding that result before scheduling a duplicate. Compare with a harmless timestamp clarification. Trace what reaches the next reader through the linked note, pause report and operator view. Record what stays true historically and whether the current action is visible before acting. Leave the real records and defaults intact.

## Conditional second crank

**24 · What is the smallest way to catch a missed correction?** Continue only if 23 establishes the two warranted actions, traces the handoff and identifies a gap worth testing under the same limits. At the first point where the correction was lost, compare reviewing the changed document with checking only the linked passage. Put the clarification inside and outside that passage and include a harmless edit. Count wrong actions, unnecessary reviews, repeated reading and upkeep. Recommend the simpler adequate option or record why neither suffices. Use disposable personal copies only. Stop after this comparison.

If 23 already delivers the right actions without another check, stop there. No further experiment, implementation, work-side request or publication is part of the pair.
