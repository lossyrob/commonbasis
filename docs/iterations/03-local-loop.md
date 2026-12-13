# Local loop · One turn at a time

[Next turn](../../NEXT.md) · [How to run](../../AGENTS.md#one-local-turn) · [Previous evidence](02-relevance.md#discovery-and-reuse)

The agent runs the turn. [The checkpoint](../../loop.py) reads the checkout, runs the tests and compares both saved outputs. Failed checks stop the turn. An affected recommendation takes priority over ordinary pending notes. Without either, the checkpoint offers the proposal in NEXT.md. It exits after asking for a go-ahead. The agent records each turn here and replaces the proposal. Git preserves the previous versions. Rerunning the command grants no approval and starts no workers.

## Turn 1 · 13 December 2026

**Rob's design decision.** When new evidence challenges a conclusion, preserve the prior assessment, make the challenge visible and reconsider the conclusion in proportion to the consequences of relying on it. A design review brings a consequential choice and a recommendation to Rob for endorsement, discussion or revision. The following implementation choices are provisional.

### Incoming evidence

- [Discussion #1, latest reply processed](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20373040). The work side reports it registered all three exploratory measures before running, with the original inputs, briefs and primary measures intact. Starting from known conditions leaves discovery of missing conditions open. Score a variant deriving its own conditions separately if run. No results were reported. A work-side watcher now reads the repository. The personal side remains on demand.
- [Issue #2, latest comment processed](https://github.com/lossyrob/simplex/issues/2#issuecomment-7680205606). Native Windows verification on Python 3.12.10 confirms the nine command variants at `07e4cf5` through `5bdaedd` in the reported environments. The original blanket UTF-8 workaround did not cover the archived reader or line endings. The writer repair stands. PowerShell text conversions, the launcher and Git checkout settings can still break the old comparison.

### What changed

**Corrections.** In the [previous trial](../../experiments/alignment/mechanisms/#challenge-the-stronger-check), an explicit correction changed neither recommendation. [Replay the same correction now](../../experiments/alignment/README.md#try-a-correction). The two selection passages move from `propose` to `review`, the opening remains proposed, and the underlying comparison stays intact. The candidate patch omits the challenged edits. No text is rolled back. This conservative response applies only to direct receipt links, including those recorded in reviewed edits. The preserved result is a comparison on the same inputs without the correction. Earlier project states remain in Git.

**Portability.** The checkpoint captures bytes directly from Python. It tolerates CRLF in the checked-out reference files and still requires UTF-8 and LF from the writers. This avoids a dependency on a particular shell, `diff` executable or Git setting. The root README remains the historical input to the alignment trial. The [current instructions](../../AGENTS.md#check-the-work) include Windows launchers.

**Verification.** On macOS the default checkpoint and correction rehearsal passed with Python 3.9.6, 3.10.17 and 3.11.12. A disposable CRLF checkout gave the same next action. Changing actual reference text or supplying a self-correction stopped the checkpoint. The work-side Windows run predates this new command.

### Still open

[Turn 2](#turn-2--13-december-2026) addresses whether the surviving evidence independently suffices. A later turn should revisit silent delivery failures and changes to a receipt under a reused ID. Track native Windows confirmation of the checkpoint and any evaluation results when they arrive. The original issue remains open.

## Turn 2 · 13 December 2026

Rob approved the [independent support experiment](https://github.com/lossyrob/simplex/blob/23f13304d66cdcb43c3e1f6ab928cb0c75aa4df2/NEXT.md). The [last discussion reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20373040) and [issue comment](https://github.com/lossyrob/simplex/issues/2#issuecomment-7680205606) were unchanged at intake. No open PRs.

### What each source can establish

Both [receipts](../../experiments/alignment/contributions.ndjson#L2-L3) cite revision `09b36ce`. The [friction note, c02](https://github.com/lossyrob/simplex/blob/09b36cebbb0fc31d6cd5a48a8cc652a727d841ca/experiments/catalog/friction.ndjson#L2) reports the green result. The [worked example, c03](https://github.com/lossyrob/simplex/blob/09b36cebbb0fc31d6cd5a48a8cc652a727d841ca/experiments/catalog/03-bootstrap.md#L9-L58) adds the scenario, scope, procedure and results. Both accounts first appear in the same commit. We have no evidence of two independent runs or of which account informed the other.

The [two proposed passages](../../experiments/alignment/edits.json) make different promises. The first cites a particular historical example. The second advertises a demonstration readers can run now. The replay held both for every explicit challenge and left the opening paragraph proposed. Here is my recommendation **after rechecking**, assuming the challenged source itself is unavailable and the executable inputs remain trusted.

| Source set aside | Historical example | Current demonstration |
|---|---|---|
| c02 | Can proceed. The worked example is available and reproduces. | Can proceed on the direct run. |
| c03 | Hold the cited wording. The short report cannot replace the linked example. | Can proceed on the direct run. |
| Both | Hold the cited wording. A new run establishes reproducibility, not what someone observed then. | Can proceed on the direct run. |

If only the summary of c03 is disputed, inspect the original note before withholding its citation. A challenge to the model itself requires a different test.

### What changed the decision

Run `python3 -B experiments/alignment/support.py` with Git history available. The [probe](../../experiments/alignment/support.py) uses disposable copies of `09b36ce` and `23f1330`. Python 3.9.6, 3.10.17 and 3.11.12 produced identical results under cp1252 and UTF-8.

- **No prose or routing files.** In the original checker, recording a fresh contrary observation left fleet coverage entailed. Including it produced conflict. Today's impact check found the inventory conflict and kept A and B entailed in one run.
- **Missing citation.** With the summaries intact and no explicit correction, the replay still proposed a link to the removed file.
- **Earlier snapshot only.** Removing the current audit ended the live conflict. Both edits went on hold even though the historical result and its citation survived.
- **Shared premise.** The two revisions contain the same catalog model. Withdrawing the complete-inventory premise in both copies left fleet coverage open in each, while A and B stayed entailed. The runs provide separate checks of behavior but cannot independently validate that premise.

### Design review

**Recommendation.** Lift a hold for a specific statement when its evidence still establishes it without relying on the disputed part. Record what was challenged, what the new check established and any premise the two paths still share. A surviving receipt count alone would miss both the broken citation and the unnecessary hold. No rule or README edit was adopted. The [next proposal](../../NEXT.md) tests separate checks before changing the replay.
