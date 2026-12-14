# Earlier evidence can survive a new decision

Crank 31 · [Conditions for the rehearsal](23-readers.md#conditional-rehearsal) · Disposable clone of `aa06d18`

Suppose Rob had approved [just the two paragraphs](22-opening.md#proposed-opening). A person returning to Simplex could then ask what was originally suggested, what would still need editing and what would reopen the decision. We got different, compatible answers from the same replay code. **No approval was recorded in the project.**

| Question | Observed in the temporary copy |
| --- | --- |
| What did the original trial suggest? | Three edits. All six assessments and the full report matched the pre-change run. The 2,894-byte historical patch matched exactly. |
| What does the edited README need now? | The expected opening is present. The example and summary still have proposed edits. The combinations sentence is retained. The run instructions and pair result are unchanged. The 2,144-byte current patch applied in a dry run. |
| What if we omit the incoming observations? | No edits proposed against the preview. The earlier fixture still tests the original opening proposal. |
| What if the inventory report is challenged? | Both catalog proposals move to review. No edits printed. |
| What if the original purpose receipt is challenged? | The opening moves from present to review. The two catalog proposals survive. |

Both challenges took precedence over scheduled work. Removing the temporary input restored the prior report. The original four-history test still passed. The separate build experiment printed identical results before and after.

## What changed in the copy

[Reproduce the rehearsal](../../experiments/alignment/opening_rehearsal.py) from the repository root with `python3 -B experiments/alignment/opening_rehearsal.py`. It needs local Git history and creates and removes a private temporary clone. The regular checkpoint does not run this experiment.

1. Materialize the [historical README](24-protections.md#which-input-belongs-where) from `09b36ce`. Use that input when testing the historical patch, the four histories and the older build control.
2. Render the preview and verify its independently recorded hash before simulating acceptance. Keep a separate exact copy of the expected opening. Read the actual edited README for the live test, normal command and correction reviews.
3. Preserve every assertion, including the non-ASCII output test, whose synthetic input now uses the historical path. No claim, edit proposal, observation, receipt, route, saved output or queue changed. The other five passage assessments stayed identical.

**Cost.** In addition to the README, the clone changed five code or test files and added two text inputs of 2,877 and 517 bytes. The final rehearsal took 5.1–5.6 seconds per run locally, including three checkpoints per Python version. Each ran 99 tests with no skips. This excludes writing, review and future upkeep.

**Limit.** “Present” means that the expected text was found and the modeled inputs did not reopen it. We reused the original link to the purpose receipt. That receipt alone cannot establish the newer claims about different tools, the present checkpoint or who decides. The [next challenge](23-readers.md#conditional-challenge) asks what could still go wrong while this check passes.
