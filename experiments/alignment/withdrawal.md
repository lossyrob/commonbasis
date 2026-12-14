# What survives a withdrawn proposal?

**Withhold the [draft's claim about the trial](https://github.com/lossyrob/simplex/blob/a505977f8656c3770e2b1e6534703eb4d2e7d4db/experiments/alignment/proposed.patch#L21) in all three histories.** Only one requires a replacement demonstration now. The decision that separates them is what the owner agreed the release must show.

## One fixed copy

I reconstructed just the [withdrawn projection](pending.md#observations) in a disposable directory. Using [the probe's snapshot function](probe_pending.py), I took `de3c164`, changed all six `bundle` workload values to `packaged` in the catalog and omitted the trial. Its linked directory was absent. I left the draft unapplied.

All 13 archived catalog tests passed. In one run of `python3 -B experiments/catalog/check.py` the [four preview questions](https://github.com/lossyrob/simplex/blob/de3c164c46fd3d70bb014980df03afe9a650f17d/experiments/catalog/catalog.json#L53-L56) gave different answers.

- `today` stayed open. B's earlier result came from r6.
- **Assuming B passes on r7**, `pair` was established and `fleet` stayed open. An extra server could still fail.
- Adding a hypothetical complete inventory established fleet coverage in `closed`.

## Three hypothetical histories

Suppose the owner initially required this release to demonstrate automatic detection of conflicting inventories while preserving the result for A and B. The author withdrew the trial in every history. Only the owner's decision varies.

| Owner's decision | Remaining work and proof |
|---|---|
| Keep the original commitment for this release. | Find or build another demonstration. Before calling the outcome met, show the matching audit exposing the conflict and the pair still established [in one run](condition-review.md#one-condition-three-runs) on the target workload. |
| Defer that outcome beyond this release. No date agreed. | The agreement removes this release's dependency. Keep the demonstration outstanding. The same joint proof is due on the eventual target. No next-release deadline follows. |
| Replace that outcome with showing why even a passing pair can leave fleet coverage open. | Cite `pair` and `fleet` above together with the hypothetical B premise. The existing example meets the replacement. No automatic detection work remains under this decision. |

The [actual endorsement](../../docs/intent/conversation.md#u11) covers working toward README alignment. It supplies no release commitment to this example. On the simulated withdrawal alone, I would [stop relying on the branch](../../docs/iterations/01-pending-work.md#how-the-projection-changes-the-design) and keep reviewing the README against what readers can run.

The reconstruction, suite and report took 0.085 seconds in total on the first attempt. One agent supplied and interpreted the three histories. This checks what the existing evidence can support. Independent discovery and human review cost remain unmeasured.
