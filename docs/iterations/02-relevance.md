# Iteration 2 · Which decisions does a finding change?

13 December 2026 · [Previous experiment](01-pending-work.md#result) · [Proposal](https://github.com/lossyrob/simplex/discussions/1) · [Reviewed reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20370527)

## What Rob authorized

Rob authorized a two-environment experiment. This personal repository is home to the general method. Rob will start the work-side loop himself and relay contributions manually. Start small and give Rob time to shape proposals before implementation. The exchange protocol remains open. Telex and automated watchers are deferred.

**Has Rob authorized this material for this destination and use?** Rob interprets the work-side rules and owns the risk assessment. Keep the material at its source while any question is open. Bring the decision to Rob without widening access. Apply any future standing authorization only within its stated scope.

The first priorities are **relevance** (which decisions could this finding change?) and **condition adequacy** (would the checks we've chosen catch the failure we care about?).

## First personal investigation

At [`d752abf`](https://github.com/lossyrob/simplex/tree/d752abf1d741b48cba77dee5379e548d550252ac), does the [instruction check](../../experiments/alignment/claims.json) protect someone following the [piped comparison](../../AGENTS.md#check-the-work)? It asks about Python version. The [reported failure](https://github.com/lossyrob/simplex/discussions/1) also depends on the encoding of redirected output.

I added “`check.py` fails with redirected output using cp1252” to a disposable copy of the [intake sample](../../experiments/alignment/contributions.ndjson). After replaying it, I manually linked that receipt to `catalog.instructions` in the copy of [routing.json](../../experiments/alignment/routing.json) and replayed it again.

| Replay | Untriaged | README `run` question | Proposed diff |
|---|---|---|---|
| Original | None | Unchanged | Saved patch |
| Added finding | New receipt | Unchanged | Identical |
| Linked finding | None | Review | Identical |

The [checker](https://github.com/lossyrob/simplex/blob/d752abf1d741b48cba77dee5379e548d550252ac/experiments/catalog/check.py#L92) produces an arrow in its answer. [Impact](https://github.com/lossyrob/simplex/blob/d752abf1d741b48cba77dee5379e548d550252ac/experiments/alignment/impact.py#L100) carries that text into two question fields. [Replay](https://github.com/lossyrob/simplex/blob/d752abf1d741b48cba77dee5379e548d550252ac/experiments/alignment/replay.py#L105-L107) includes them in JSON and omits them from its patch. Following that value led outside the watched README passages to the [alignment commands](../../experiments/alignment/README.md#replay-from-the-repository-root).

With Python 3.9.6 and redirected stdout forced to cp1252, all three reports failed. The patch still printed successfully. **The output that showed a pending review was the output a reader couldn't obtain.** All 28 tests passed. This reproduces the encoding constraint locally. The original report supplied the Windows observation.

To repeat the encoding check at `d752abf`, run these commands from the repository root in a POSIX shell. Compare with `utf-8` in place of `cp1252`.

```sh
PYTHONIOENCODING=cp1252 python3 -B experiments/catalog/check.py > /dev/null
PYTHONIOENCODING=cp1252 python3 -B experiments/alignment/impact.py > /dev/null
PYTHONIOENCODING=cp1252 python3 -B experiments/alignment/replay.py > /dev/null
PYTHONIOENCODING=cp1252 python3 -B experiments/alignment/replay.py --diff > /dev/null
```

In the disposable copy, forcing UTF-8 for redirected output in the checker alone left both JSON commands failing. Applying it at all three entry points made the captured outputs match the UTF-8 controls byte for byte. The repository commands and historical fixtures remain unchanged.

## One decision for review

When a finding challenges one command, how far should the reviewer follow it?

**Proposal.** Follow the specific cause to other consumers and check one nearby case expected to be unaffected. Here that means checking each report that prints the answer and keeping the patch as a control. A narrow fix to the named command misses two failures. A blanket warning on every command would include a working one.

Keep this as a manual investigation for now. We already knew the defect and its affected commands before this replay. A fresh case should test whether following the cause changes an action that ordinary review misses and how much effort it costs. Reconsider the practice if it adds work without improving a decision.
