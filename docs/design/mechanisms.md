# When do two paths share a failure mechanism?

13 December 2026 · [Iteration 2](../iterations/02-relevance.md#what-the-wider-search-changed) · Exploration for review

**Decision.** Would removing the arrows in the catalog checker fix the [reported failures](https://github.com/lossyrob/simplex/issues/2)? If the arrow itself explains all the failures, changing those two characters should be enough.

## A counterexample

In a disposable copy of [the original checker](https://github.com/lossyrob/simplex/blob/d752abf1d741b48cba77dee5379e548d550252ac/experiments/catalog/check.py#L92) I replaced both `→` characters with `->`. The checker exited successfully. **Its output still failed to decode as UTF-8.** A check of the exit status would have cleared this repair.

| Intervention at `d752abf` | Observed with redirected cp1252 output | Implication |
|---|---|---|
| Change only the arrows | Both current JSON reports matched the UTF-8 controls. The catalog report failed UTF-8 decoding at byte 511. | The writer can succeed while the reader fails. |
| Keep that edit and run both historical probes | Both still failed in their archived children. | A shared filename can point at a different implementation revision. The caller can control how the old writer runs. |
| Also append ` δ` to the proposed opening in `edits.json` | Replay JSON passed. The previously passing `--diff` failed. | A different source and character activated the same mechanism in another output mode. |

The distinction explains a detail in [#2](https://github.com/lossyrob/simplex/issues/2). Python's cp1252 codec rejects `→` and `δ`. It **can** encode `—` and `·` as bytes `97` and `b7` in hex. The latter caused the decoding failure above.

To repeat, extract `README.md` and `experiments/` from each revision into a temporary directory. Run the [commands and probes](../iterations/02-relevance.md#what-the-wider-search-changed) by absolute path from the Git checkout so the probes can retrieve their pinned revisions. At each step compare captured bytes under `PYTHONIOENCODING=cp1252` and `utf-8` for the same inputs. On [the repaired revision](https://github.com/lossyrob/simplex/commit/07e4cf5c751303510edb39178191fd5eba0b669f) the tested outputs matched across encodings, including after both edits. Python 3.9.6 on macOS. This was a directed challenge with known failures.

## What to remember

**Candidate explanation.** A writer inherits an encoding from its environment while a reader expects UTF-8. If the writer cannot encode a character, the write can fail. If it can encode the character using different bytes, the read can fail or silently change the text.

That explanation suggests a search for other writer–reader pairs. A search for `check.py` alone misses the [pending-work probe](https://github.com/lossyrob/simplex/blob/d752abf1d741b48cba77dee5379e548d550252ac/experiments/alignment/probe_pending.py#L69-L80). Following imports alone includes [propagation](../../experiments/catalog/test_propagation.py), which prints only fixed identifiers and statuses. Either search can supply leads. Testing the proposed explanation decides which actions follow.

Two paths can depend on the same implementation or independently repeat the same assumption. The first suggests checking how far a common fix reaches. The second suggests reusing the test on each implementation. Here the current reports share a repair, while the historical probes need their own changes.

**Design proposal.** Give the explanation a reference when another investigation can use it. Attach a prediction to each candidate path, with evidence for or against it at a revision. A change to that path can reopen just its assessment. A challenge to the explanation can reopen every assessment that relied on it, including dismissals. Keep the underlying observations.

Try a sentence, a source and a distinguishing test before adding a new graph type. Revisit the representation if a later investigator has to reconstruct this explanation or misses a decision that depended on it.

The [next experiments](../../experiments/alignment/mechanisms/) apply this explanation to a new reader and investigate a separate failure in how findings reach decisions.
