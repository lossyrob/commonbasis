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

The [next turn](../../NEXT.md) addresses whether the surviving evidence independently suffices. A later turn should revisit silent delivery failures and changes to a receipt under a reused ID. Track native Windows confirmation of the checkpoint and any evaluation results when they arrive. The original issue remains open.
