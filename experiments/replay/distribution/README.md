# The file never changed. What a client can choose did.

[Earlier change](../revisions/README.md) · [Observed files](observations.json) · [Question](https://github.com/lossyrob/commonbasis/discussions/40#discussioncomment-20714045)

**Checking the old package can still send someone to fix a problem the distribution already addressed.** First check which source the affected client uses. A new build improved future packages. A separate correction changed what the index said about the first build.

## Check the same file in two places

We inspected four public conda-forge files offline and matched their digests with a later [noarch index](https://conda.anaconda.org/conda-forge/noarch/repodata.json.zst). These are individual dependency clauses in JupyterLab 4.2.0. A package manager has other constraints to solve.

| Lab build | Server range inside package | Index read 25 Dec 2026 UTC | Would this clause admit 2.25.1? |
| --- | --- | --- | --- |
| [0](https://conda.anaconda.org/conda-forge/noarch/jupyterlab-4.2.0-pyhd8ed1ab_0.conda) | ≥2.19.0 and <3 | ≥2.27.1 and <3 | Inside package only |
| [1](https://conda.anaconda.org/conda-forge/noarch/jupyterlab-4.2.0-pyhd8ed1ab_1.conda) | ≥2.27.1 and <3 | ≥2.27.1 and <3 | Neither |

Both builds have byte-identical `commands.py`. Both import `get_allowed_levels` from `jupyterlab_server.config` at module scope. The [2.25.1 file](https://conda.anaconda.org/conda-forge/noarch/jupyterlab_server-2.25.1-pyhd8ed1ab_0.conda) lacks a top-level definition. [2.27.1](https://conda.anaconda.org/conda-forge/noarch/jupyterlab_server-2.27.1-pyhd8ed1ab_0.conda) defines it and satisfies all four clauses. We inspected Python syntax without importing the packages.

**Age alone would pick both builds.** The [index patch](https://github.com/conda-forge/conda-forge-repodata-patches-feedstock/blob/502a3805332bdb95923bbf553ab37467a761b474/recipe/patch_yaml/jupyterlab.yaml) has a cutoff of 1715435708000 milliseconds. Even build 1's internal timestamp precedes it by 13,705 milliseconds. Its upload came later. Only build 0 has the old dependency string the patch replaces.

## The ordinary response was already in motion

All times are UTC in May 2024. Public records establish actions and their order. Reading times and the exact trigger are unknown.

| When | Public action | What to check before alerting someone |
| --- | --- | --- |
| 10th 20:38 | The [reporter](https://github.com/jupyterlab/jupyterlab/issues/16317#issuecomment-2105242520) installed an update and closed the thread. | Did the package still allow the older server? Successful startup was unconfirmed. |
| 11th 13:27–13:29 | The [responding member](https://github.com/jupyterlab/jupyterlab/issues/16317#issuecomment-2105122705) filed [433](https://github.com/conda-forge/jupyterlab-feedstock/issues/433) and opened [434](https://github.com/conda-forge/jupyterlab-feedstock/pull/434). | Check the proposed scope. |
| 13:51:39 | Another maintainer merged 434. The issue closed one second later. | A merged recipe leaves upload and the old build to check. |
| 13:57:05 | The person who merged the change opened [726](https://github.com/conda-forge/conda-forge-repodata-patches-feedstock/pull/726), 326 seconds later. | The older build had someone working on it. |
| 13:57:51 | [Build 1 uploaded](https://api.anaconda.org/release/conda-forge/jupyterlab/4.2.0). | The index proposal was already open. |
| 13:58:43 | The [issue timeline](https://api.github.com/repos/conda-forge/jupyterlab-feedstock/issues/433/timeline) shows the cross-reference from 726. | Following only that issue can leave 98 seconds of apparent silence after action. |
| 11th 14:30 to 13th 21:06 | Issue 433 reopened. The index change merged on the 13th at 19:02. The issue closed again that evening. | Check the served result. A later match cannot date first propagation. |

This is ordinary recovery. An extra service could stop too soon at the first closure, or create duplicate work because a link has yet to arrive. We have no basis for claiming an earlier intervention would have helped.

## Who else would need to act?

A [Notebook PR](https://github.com/jupyter/notebook/pull/7357) also adopted JupyterLab 4.2.0. That warrants a look. In the [April stable recipe](https://github.com/conda-forge/notebook-feedstock/blob/f6147a16dd36b039f431252e729abe7d23829b4c/recipe/meta.yaml), Notebook 7.1.3 requires Lab below 4.2. In the [May release candidate](https://github.com/conda-forge/notebook-feedstock/blob/2d5edc64fa57bbe83bea8974dbd51d136706b7a5/recipe/meta.yaml), Notebook 7.2.0rc0 already requires server 2.27.1 or newer. Neither recipe admits the reported combination. These two recipes cannot establish what ran on Notebook main or elsewhere.

The [original report](https://github.com/jupyterlab/jupyterlab/issues/16317) lists server build `py311haa95532_0`. Our file is `pyhd8ed1ab_0`. We cannot assign the reporter to this channel, establish joint installability or infer that a client saw a particular index. Existing environments and offline users may have different evidence. This check does not execute an install or reconstruct the index served in May 2024.

## Recheck

Run `python3 -B experiments/replay/distribution/check.py` from the root for the four comparisons. The script evaluates only these exact clauses and versions. It compares the predicted replacement with the later observation. [Tests](../test_distribution.py) also try a wrong file identity and an unchanged old entry.

For a separate check, put the four linked files in a directory and run `python3 -B experiments/replay/distribution/verify_packages.py DIRECTORY` with `zstd` on PATH. It checks the pinned SHA-256 values before reading each archive in memory. Normal tests use no external tools here. The artifact check cannot verify a mutable index. To take a new reading, compare the exact filenames, SHA-256, timestamp and `depends` under `packages.conda` in the linked index. The [capture](observations.json) identifies the response by time, size and ETag. Preserve newer readings separately.
