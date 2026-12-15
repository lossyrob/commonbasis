# When two changes work separately

13 December 2026 · [Iteration 1 exploration](../../docs/iterations/01-pending-work.md#exploration-review) · Conducted by the coordinating session. All changes below were made in disposable copies.

**Finding.** The saved README patch applied in every copy. Two changes that passed separately lost the promised demonstration when combined. Amending one restored the demonstration and broke the connection between an older note and its examples.

## Reproduce

From the repository root with Python 3.9+ and the two commits available locally, run

```sh
python3 -B experiments/alignment/probe_pending.py
```

The [probe](probe_pending.py) uses [main at de3c164](https://github.com/lossyrob/simplex/tree/de3c164c46fd3d70bb014980df03afe9a650f17d) and the [pending trial at a505977](https://github.com/lossyrob/simplex/tree/a505977f8656c3770e2b1e6534703eb4d2e7d4db). Both have the same root README and catalog. I first reproduced the [four historical targets](targets.md). Here I varied one input while keeping the proposed edit fixed.

- **Real pending work.** The branch adds an alignment trial. The [draft](proposed.patch) says the trial detects a conflict between two inventories while preserving the finding about servers A and B.
- **Hypothetical concurrent change.** The catalog switches its preview workload key from `bundle` to `packaged`, including the catalog's own preview observations. This changes a file untouched by the trial branch. The incoming audit samples still refer to `bundle`.

## Observations

All seven projections passed the 13 catalog tests. The six failures in the deliberately incompatible projection are expected. The probe produced identical reports on Python 3.9.6, 3.10.17 and 3.11.12. No live branch was merged or withdrawn.

| Contents of the copy | Result after applying the saved README patch |
|---|---|
| Main alone | Link has no destination. |
| Catalog change alone | Same missing destination. |
| Pending trial alone | 15 alignment tests pass. The example detects the conflict. |
| Both changes | Six alignment tests fail. Both audit samples fall outside the target scope. A and B still pass. |
| Both, with fresh synthetic samples for `packaged` | All 15 pass. Only the earlier snapshot is excluded. Two references in the design note lose their examples. |
| Trial plus an unrelated wording edit in the same catalog file | All 15 pass. The conflict and the old references survive. |
| Trial withdrawn, catalog change retained | Same tree as catalog change alone. The saved draft still applies and its link still fails. |

Three details matter for the next review.

1. **A clean diff is ambiguous.** After applying the patch, `replay.py --diff` prints nothing in every copy with the trial. The [full report](replay.py) marks two passages for review in the incompatible copy. One describes the original failure, which is still historical evidence. The other describes the current demonstration, which no longer works with those samples. The scope filter correctly excluded evidence from a different workload.
2. **A working revision can strand earlier evidence.** The [design note](../../docs/design/reconsideration.md#keep-three-things-distinct) names `enrollment-audit` and `earlier-enrollment`. Its relative link still resolves after the amendment but points to different examples. A reviewer following the note would need [the original inputs](https://github.com/lossyrob/simplex/blob/a505977f8656c3770e2b1e6534703eb4d2e7d4db/experiments/alignment/arrivals.ndjson). This dependency lies outside the six tracked README passages.
3. **The target alone cannot tell us what was abandoned.** Withdrawal was simulated by omitting the branch. The resulting files cannot distinguish an abandoned approach from work nobody proposed. An independent commitment to the outcome would still require attention.

The same session chose the workload change, wrote the new synthetic inputs and examined the results. This demonstrates a specific interaction. Independent discovery, comparative cost and real PR monitoring remain untested.
