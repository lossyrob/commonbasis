# Which README statements need another look?

This is a proposal for the [first trial](../intent/first-trial.md). Rob endorsed [working toward README alignment](../intent/conversation.md#u11) and [the purpose of Simplex](../intent/conversation.md#u12). The choice of statements, their dependencies and any replacement wording are proposals. Publication authority remains open.

## One question per passage

The [claims](../../experiments/alignment/claims.json) describe the root README at `09b36ce`. Each `id` stays with a question across edits. The `anchor` locates its passage by exact text. If it matches zero or multiple times, resolve the location before proposing an edit. The `sources` are repository paths with optional heading or line references. The [session trial](session-trial.md) led to a sixth passage and a broader anchor for the instructions.

The `kind` determines what would answer the `question`. The hand-written `watches` list identifies changes worth reviewing.

| Change | Review | Evidence and limits |
|---|---|---|
| `intent.purpose` | `opening` | U12 supports describing design choices, replanning and maintenance as aims. Keep the opening question. A claim of delivered functionality would need separate evidence. |
| `catalog.selection` | `selection-example`, `selection-summary` | Replay the [second path](../../experiments/catalog/03-bootstrap.md#reproduce-the-finding) without adding its ID to the check. Distinguish a warning alongside a passing check from a changed verdict. One detected case leaves general discovery open. |
| `catalog.instructions` | `run` | Execute the entire block from the repository root. Record the interpreter and results. At the baseline, Python 3.9.6 ran the checker and propagation example and passed 13 tests. For redirected reports also check the bytes received by the reader, as in [iteration 2](../iterations/02-relevance.md#what-the-wider-search-changed). |
| `catalog.candidates` | `combinations` | Check whether the author supplies the list. The replay explores subsets of a supplied list. |

The historical control `original-pair` has no watches in this trial. At the baseline, recording the extra observation left `closed` entailed. Including both inventory claims produced a conflict. Dropping the completeness premise left fleet coverage open. The separate `pair` check remained entailed. Retain that result with its revision even if a later checker behaves differently.

## What work follows?

A changed signal creates one review question per matching passage. Compare the new evidence with the old answer. Record the revision, finding and smallest justified edit or reason to keep the text. If evidence falls short, name the missing observation and which conclusion depends on it. Replaying unchanged evidence should leave no extra work. Refer consequential scope or risk choices to the [operator](../intent/conversation.md#u08).

**Handoff.** The two selection sentences share a trigger but may need different answers. Finding both required reading the README by hand. A replay can test those links. Whether an unseen change exposes a missing link remains an open question.

The [condition design](conditions.md) follows one of those sentences through a changing target and separates the live demonstration from a historical citation. It leaves the six-passage fixture unchanged.
