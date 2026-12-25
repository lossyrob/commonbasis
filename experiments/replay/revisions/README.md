# What should cause a reviewer to look again?

[Study plan recorded before collection](https://github.com/lossyrob/commonbasis/discussions/40#discussioncomment-20713152) · [Why we asked](../november/timing.md) · [Scope and replay](#replay)

**Check the dependency that justified the decision, even if the product version stayed put.** For these narrow checks the cheapest successful comparison was one look at the last PR commit. The hard part is knowing when that is, getting a result in time and knowing whether it still applies to the combined change.

## Two edits in opposite directions

In [JupyterLab 453](https://github.com/conda-forge/jupyterlab-feedstock/pull/453) the [version update](https://github.com/conda-forge/jupyterlab-feedstock/blob/81e222b340a6a44665d85f64d80f57d3496fc000/recipe/meta.yaml) allowed setuptools 40.1.0. The [Python release](https://pypi.org/pypi/jupyterlab/4.3.2/json) required at least 40.8.0. A [later edit](https://github.com/conda-forge/jupyterlab-feedstock/blob/7c89ab7761776d4cb783f4fb175307e011c76f21/recipe/meta.yaml) raised the minimum. A reviewer returning only for a version change could keep warning about a problem the project had fixed.

We found the opposite in **an exploratory extension** of the study. The [first 4.2.0 recipe](https://github.com/conda-forge/jupyterlab-feedstock/blob/ecf7dc7fd3be542173703ec10cf3800088a2b5c2/recipe/meta.yaml) agreed with the [Python release](https://pypi.org/pypi/jupyterlab/4.2.0/json) on the supported range of jupyterlab_server. The [last change](https://github.com/conda-forge/jupyterlab-feedstock/commit/2ea0c7cc18174bbe46da7800a62e7b70a91059c3) kept 4.2.0 and lowered the minimum from 2.27.1 to 2.19.0. The upper limit stayed below 3. This time a version-only check could leave an obsolete clearance.

The [PR](https://github.com/conda-forge/jupyterlab-feedstock/pull/432) merged on May 6, 2024. Its merge bot reported successful linter and Azure checks. We did not recover an explicit reviewer judgment on the change in requirements. The [May 10 report](https://github.com/jupyterlab/jupyterlab/issues/16317) described a startup failure with 2.25.1. The [packaging issue](https://github.com/conda-forge/jupyterlab-feedstock/issues/433) links that report to the discrepancy. The project [repaired the recipe](https://github.com/conda-forge/jupyterlab-feedstock/pull/434) and [separately changed the index rule for older builds](https://github.com/conda-forge/conda-forge-repodata-patches-feedstock/pull/726). This does not establish the reporter's installation channel, whether a particular reviewer saw the old clearance, or when the corrected index reached users.

## How often did the distinction matter?

We enumerated 109 merged PRs with 283 listed commits across eight conda-forge repositories in calendar 2024 UTC. Each check below compares a selected recipe to the requirements of the corresponding Python release. For each PR we compare the last selection with what actually merged.

**Original question.** Restrict both sides to a simple numeric minimum such as `>=1.2`. Across 79 comparable merges we found 362 paired requirements. Only [JupyterLab 457](https://github.com/conda-forge/jupyterlab-feedstock/pull/457), on an alpha branch, had unequal minima at merge. The version rule would catch that difference. It would also carry the stale warning for 453. There were **no missed disagreements at merge** under that rule in the original scope.

**Extension.** An independent verifier initially read “lower bound” more broadly. We tested one extra form with the same explicit numeric upper limit on both sides. That gave 513 pairs at the same 79 merges. Six PRs had differences, five on prerelease branches. Only the extension includes the 4.2.0 example. We selected this extension after seeing the results. It is a counterexample to relying on versions, with no independent estimate of its frequency.

| Selection within each PR | Checks attempted across 109 | Same comparisons at merge, original / extended, out of 79 | Missed / obsolete warnings, extended |
| --- | ---: | ---: | ---: |
| First listed commit | 109 | 71 / 69 | 1 / 0 |
| First, then version changes | 126 | 72 / 70 | 1 / 2 |
| Also source digest changes | 130 | 76 / 74 | 1 / 2 |
| Also changes to run dependencies | 151 | 79 / 79 | 0 / 0 |
| First and every recipe change | 180 | 79 / 79 | 0 / 0 |
| Every listed commit | 283 | 79 / 79 | 0 / 0 |
| Last listed commit alone | 109 | 79 / 79 | 0 / 0 |

“Same comparisons” requires the same dependency names and bounds, including matching values. It does not require identical source code or an identical product version. A warning is one PR with a differing minimum. A missed or obsolete warning compares the names with unequal minima. When there was no eligible pair in the last selection we count neither a match nor a verdict. This happened five times for first-only and four for version-only. The digest and run comparisons are exploratory. We fall back to checking the file on split outputs, which the comparison still cannot judge.

**Thirty merges remain outside the comparison.** Twenty-one had multiple outputs, five lacked a matching source digest and four had no simple paired dependency. Only 74 PRs were comparable throughout. Matching a subset cannot establish that the package is compatible.

**A last check has an important advantage here.** We grant it knowledge of the final commit. A real team would need a check tied to the candidate it actually integrates, and another look if it changes. The merge recipes for [JupyterLab 392](https://github.com/conda-forge/jupyterlab-feedstock/pull/392) and [Notebook 159](https://github.com/conda-forge/notebook-feedstock/pull/159) differed from their PR heads. One changed version and source, the other added a maintainer. Neither changed these matched comparisons.

The simulation does not measure reviewer effort, savings or notifications. It counts evaluations, assuming changes have already been noticed. A commit is not necessarily a separately visible head. In 59 PRs more than one commit was dated at or before opening. In two none was. The public record showed 19 review submissions across ten PRs, including a submission after merge. We cannot infer review or CI coverage from the rest.

## Replay

From the repository root, run `python3 -B experiments/replay/revisions/replay.py`. It reads only [pulls](pulls.jsonl) and [recipe observations](recipes.jsonl). Run `python3 -B -m unittest discover -s experiments/replay -p test_revisions.py` for the checks. The results are reconstructed from public history, with no installations and no new upstream review.

- We paged all merged PRs by creation time to the end of each history. We filtered on merge time, across all branches. The repository name is the feed followed by `-feedstock` in conda-forge. The feeds are jupyterlab, notebook, jupyterlab_server, jupytext, nbconvert, jupyter_client, nbformat and traitlets. Abandoned work is outside the sample.
- Each row gives GitHub's listed commits in order as commit ID, recipe blob ID and commit time. The last commit matched the PR head in all 109. Landing gives the merge commit and its recipe blob. Review rows give the submission ID, recorded state, submission time and associated commit. We did not reconstruct replaced commits or earlier states of reviews.
- To verify a row, read `recipe/meta.yaml` at that exact commit and the PyPI release JSON for the feed and the literal version. Run `python3 -B experiments/replay/revisions/extract.py FEED RECIPE RELEASE_JSON`. Compare its output with that blob in the recipe file. For missing metadata omit the last argument. The digest in the recipe must match a source distribution on PyPI. Notebook's version ending in rc is reported there with rc0. A currently missing release cannot tell us what was available at the time.
- We normalize name case and runs of hyphens, underscores and dots. We exclude conditional, duplicate, templated and unsupported clauses from matching. The run fingerprint covers the listed run items before term filtering. Lower bounds ignore trailing numeric zeroes. We did not model aliases, transitive requirements, platform variants, different build policies, the full solver or whether a looser bound admits a usable combination.
- The independent check used its own parser on the same saved public sources. It reproduced the counts of paired minima and discrepancies. Its initial broad rule also accepted unequal caps and exclusions. Those are outside both reported rules. A first attempt to check the separate 2023 example encountered a comment-only line. The extractor now skips such lines.

The next check is what someone actually does with this evidence after a package is in use. An integration check alone cannot follow up on an earlier distribution.
