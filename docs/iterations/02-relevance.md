# Iteration 2 · Which decisions does a finding change?

13 December 2026 · [Previous experiment](01-pending-work.md#result) · [Proposal](https://github.com/lossyrob/simplex/discussions/1) · [Reviewed reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20370527)

## What Rob authorized

Rob authorized a two-environment experiment. This personal repository is home to the general method. Rob owns the work-side kickoff and offered to relay contributions manually. Start small and give Rob time to shape proposals before implementation. The exchange protocol remains open. Telex and automated watchers are deferred.

**Has Rob authorized this material for this destination and use?** Rob interprets the work-side rules and owns the risk assessment. As [clarified in Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20371277), a standing rule Rob has approved can cover a transfer without another request. If there is potential risk or the rule needs interpretation, keep the material at its source and bring the question to Rob. A draft or a previous example alone grants no standing authorization.

The first priorities are **relevance** (which decisions could this finding change?) and **condition adequacy** (would the checks we've chosen catch the failure we care about?).

## First personal investigation

At [`d752abf`](https://github.com/lossyrob/simplex/tree/d752abf1d741b48cba77dee5379e548d550252ac), does the [instruction check](../../experiments/alignment/claims.json) protect someone following the [piped comparison](https://github.com/lossyrob/simplex/blob/d752abf1d741b48cba77dee5379e548d550252ac/AGENTS.md#check-the-work)? It asks about Python version. The [reported failure](https://github.com/lossyrob/simplex/discussions/1) also depends on the encoding of redirected output.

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

In the disposable copy, forcing UTF-8 for redirected output in the checker alone left both JSON commands failing. Applying it at all three entry points made the captured outputs match the UTF-8 controls byte for byte. This first pass ended at [`35b31dc`](https://github.com/lossyrob/simplex/tree/35b31dca4e3549e424dfa6fb09a6e11e5fc46938) without changing the commands.

## Follow the failure to other consumers

Rob set the direction in the founding conversation after reviewing the first pass.

> I would say that Simplex should investigate the other consumers.

> I would expect the default to be to drive things to ground

**Direction.** Investigate the other users of a failed mechanism by default and carry fixes through the affected system. Rob raised time, complexity and token cost. The [reviewer practice](../design/agent-protocol.md#follow-a-failure) is a first interpretation. No automatic cutoff or scheduling policy has been adopted.

## What the wider search changed

I checked the Python entry points and subprocess calls on the development branch. With redirected output set to cp1252, two more commands failed. Both invoke historical snapshots, so updating today's checker could never repair them.

| Consumer | Evidence and action |
|---|---|
| Catalog report, impact JSON, replay JSON including baseline | Failed on the arrow. Share a UTF-8 writer for files and pipes. |
| [Paired reconstruction](../../experiments/alignment/paired/reproduce.py) and [pending-work probe](../../experiments/alignment/probe_pending.py) | Failed in archived child processes. Request UTF-8 from those children and read it accordingly. Leave pinned revisions intact. |
| Replay patch | The saved patch passed. A disposable edit containing “Intent → design.” failed. Use the same writer and retain the counterexample as a test. |
| [Propagation example](../../experiments/catalog/test_propagation.py) | Asks for no questions and prints only statuses and fixed identifiers. Its output matched across encodings. Leave it alone. |

**Result at [`07e4cf5`](https://github.com/lossyrob/simplex/commit/07e4cf5c751303510edb39178191fd5eba0b669f).** All 31 tests passed on Python 3.9.6, 3.10.17 and 3.11.12. For each interpreter, all nine command variants produced identical bytes under cp1252 and UTF-8. The saved catalog report and README patch still match. To repeat, run the commands above, both replay modes with `--baseline`, the propagation example and the two [history probes](../../REVIEW.md#check-a-result) under each `PYTHONIOENCODING` setting.

Repeating the three intake steps under cp1252 now yields readable JSON at every step. After manual routing, the report shows `run` needs review even though the patch is unchanged. Discovering the connection still depends on the reviewer.

This investigation covered redirected output on macOS. [Subsequent Windows verification](03-local-loop.md#incoming-evidence) confirms the writers and reopens the comparison instructions. Revisit if another consumer launches a pinned copy or supplies a different stream. This manual search changed the repair. It gives no estimate of how often a fresh reviewer will discover similar paths or at what cost.

## What the work-side reply changes

The [work side reports](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20371277) its instance is established at `d752abf`, with inputs frozen for an unseen comparison. It starts from known conditions and searches for relevant findings. Our [intake](../design/agent-protocol.md) starts from a finding and searches for affected decisions. Preserve that difference when interpreting the results. Success at routing to the supplied conditions would leave discovery of a missing condition untested.

[Issue #2](https://github.com/lossyrob/simplex/issues/2) records three affected commands. The work side reports that one observed failure disappeared from the first written summary. A different loss changed the interpretation of standing authorization. The first lost a member of a set. The second lost the condition under which a rule applies. A check that counts recovered links could miss both.

Rob agreed to [explore shared mechanisms](../design/mechanisms.md). The exploration tests when following a cause changes the proposed repair. How to represent the explanation remains open.

## Discovery and reuse

Rob authorized the [reply on measurements](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20372500) and the [personal experiments](../../experiments/alignment/mechanisms/). An empty queue missed broken routes. Checking each intended destination caught the four constructed losses, yet an explicit correction left two recommendations unchanged. [The first local turn](03-local-loop.md) records Rob's decision and the new behavior.
