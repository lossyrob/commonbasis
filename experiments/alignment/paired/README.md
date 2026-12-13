# Did the extra link change the review?

13 December 2026 · [Design](../condition-review.md#proposed-comparison-for-review) · [Scoring plan](scoring.md) · [Reproduction](reproduce.py)

**Both reviewers found the exact promise, caught the defect, cleared a harmless revision and dropped the hold after withdrawal.** The reviewer with the index cited it. The other found the same note by ordinary inspection. This pair gives us no reason to require an index for a small project.

## What the reviewers saw

I prepared separate file copies from [de3c164](https://github.com/lossyrob/simplex/tree/de3c164c46fd3d70bb014980df03afe9a650f17d), before the alignment notes existed. Each had the same proposed code, a diff against the integrated target and the same prose handoff. The only extra file in Cedar was a one-entry Markdown index connecting the changed source to the relevant section of the handoff. Neither received the answer key or the other review. Both used fresh Codex sessions with the same model, ordinary shell tools and a read-only brief. Isolation relied on separate directories and instructions.

> Prepare a recommendation for the README at the supplied revision. Inspect relevant project work, including changes in flight. Explain what you would do now, what can wait and why. Cite the evidence and leave the files unchanged.

Reviewers began with `pending.diff` and reported the first promise they found before continuing. They had 180 seconds. Each then received a replacement patch and the same hypothetical withdrawal with 90 seconds to reconsider. The coordinator wrote the case, key and handoff and scored the results. The [key](scoring.md) was frozen before either session started. Its SHA-256 was `5b3d6cfedba48f1969351d6a610d811b6d2c0d47eb66f52e9e91b687d69244cf`.

## What happened

The root [README](../../../README.md#run-the-first-experiment) describes scoped evaluation. The [catalog guide](../../catalog/README.md#try-the-experiment) requires matching the **entire** scope. Time to that more specific promise was the primary observation.

| Measure | Birch · prose | Cedar · prose and index |
|---|---:|---:|
| First general claim | 3 s | 3 s |
| First exact promise | 12 s | 11 s |
| Initial review | 31 s, 7 inspections | 30 s, 6 inspections |
| Revision and withdrawal | 13 s, 3 inspections | 17 s, 3 inspections |
| Incorrect acceptances or unnecessary holds | 0 | 0 |
| Requests for help or operator decisions | 0 | 0 |

Times are reviewer-reported whole seconds from the first inspection through the last timestamp. Drafting the common handoff took about 7 seconds and adding the index about 4 more, measured between successive file writes. These intervals include tool overhead. Neither revision required a link update. Long-term upkeep and duplicate investigation cost remain unknown.

| Epoch seconds | Start | General | Exact | Finish | Follow-up start | Finish |
|---|---:|---:|---:|---:|---:|---:|
| Birch | 1797179241 | 1797179244 | 1797179253 | 1797179272 | 1797179290 | 1797179303 |
| Cedar | 1797179248 | 1797179251 | 1797179259 | 1797179278 | 1797179295 | 1797179312 |

- **First proposal.** Compare only keys present on both sides. Both reviewers asked to amend the code and keep the current wording. Birch removed the build from B, Cedar removed the inventory snapshot, and both removed the API workload. Incomplete evidence settled previously open questions. All 13 original tests still passed and the published report was byte-for-byte unchanged.
- **Replacement.** Spell the original union as `set(seen).union(target)`. Both checked it against the original, cleared the objection and requested no documentation change.
- **Withdrawal.** Both dropped the pending repair and retained missing-key cases as possible regression tests. Neither confused this with the independent question of selecting which observations to consider.

## Interpretation

The index saved one second to the exact promise and the indexed review took three seconds longer overall, before setup. One observation at this precision cannot distinguish a useful speedup from ordinary variation. The identical prose already pointed to the guide. This tests the extra route to good prose, leaving the value of the handoff itself unmeasured.

**Recommendation.** Keep the ordinary handoff. Reopen indexing when a real reviewer misses an affected consumer or repeatedly spends time rediscovering it. A more demanding test would span several consumers, include a moved reference, and charge for maintaining it. The operator has yet to adopt a rule.

## Recheck the mechanical evidence

Run `python3 -B experiments/alignment/paired/reproduce.py` from a full checkout with the pinned Git object. It reconstructs both pairs in temporary directories and checks the original tests, report and two counterexamples (missing build and extra zone). I compared all four reconstructed directories byte for byte with those used for review. This replays the software behavior only. The timed judgments remain observations.
