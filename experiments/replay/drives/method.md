# How to check the drive evidence

[Findings](README.md) · [Receipt](receipt.json) · [Source hashes](sources.json) · [Search coverage](specs.json)

## What the records can establish

We followed an overlap in a previously selected Notebook issue cohort. The January 2024 workaround linked the pending custom-drive PR. We checked the public history on December 25, 2026 UTC. The upstream focus timeline returned 100 events, including 39 comments. A second page was empty. We read the cited proposals, the merged and released sources, and the corresponding test artifact. This is an audit after shipment. We did not issue a warning or measure the time an owner would have spent on one.

The [upstream proposal](https://github.com/jupyterlab/jupyterlab/pull/17610) we checked is one possible fix. Closing it without merging leaves other implementations possible. The Notebook custom-drive PR description was edited in December 2026. Its acknowledgement of #7210 describes the later proposal. It cannot establish what the author expected in January 2024. The earlier [issue update](https://github.com/jupyter/notebook/issues/7210#issuecomment-1921486843) describes a mitigation.

## What ran

1. [UI Tests](https://github.com/jupyter/notebook/actions/runs/47291185221) ran on the pull request. The GitHub run records head 40cd188 into 154edfe. The Playwright report records test merge b9af178. The project merged 6bf2730. Notebook 7.7.0 points to 0807fcd. These are distinct identities.
2. The recorded Chromium and Firefox jobs and the report merge finished successfully before the PR merged. Across 200 browser results the report classified 199 as expected and one Firefox favicon case as flaky. The eight results in test/drives.spec.ts were expected, with one passed attempt each. The same head also had failures for check_links and tests_check. The saved jobs are the two browser jobs, report merge and non-successful checks from our head read. The receipt does not represent a general green build.
3. The [report archive](https://github.com/jupyter/notebook/actions/runs/47291185221/artifacts/15820810350) had GitHub's recorded SHA-256 digest and size. We read the embedded report JSON as data, including each result and the equality steps in the drive tests. No video, trace, page or upstream code was run. The path evidence is a passing assertion mapped back to a source expression, without recorded runtime path values. The artifact is scheduled to expire March 4, 2027. After expiry our selected records alone cannot reconstruct the original report.
4. With a retained original ZIP, run `python3 -B experiments/replay/drives/verify_report.py PATH_TO_ZIP`. It checks size and digest, recorded CI metadata, report totals and eight selected results. It does not fetch anything, test the software, or verify job conclusions or source bytes. The ordinary offline checkpoint checks consistency of the saved files without a ZIP.

## Release check added in review

Io identified a [separate workflow on main](https://github.com/jupyter/notebook/actions/runs/49343937342) for the release revision. We independently matched GitHub tree IDs, compared the 13 intervening commits covering 41 files, and checked the [second ZIP](https://github.com/jupyter/notebook/actions/runs/49343937342/artifacts/16787611982) against its digest. Its report lists 208 expected results and no flakes. The same eight drive cases each have a single passed attempt. The [release record](release.json) includes both browser job times, the three path assertions in each creation case, and publication time from GitHub Releases. These are runner and GitHub timestamps. We did not calibrate the clocks. Neither a production installation nor a user's storage service participated in this trial.

For that original ZIP add `--release` after the file path. The recorded expiry is March 14, 2027. We verified both retained ZIPs locally without running the archived HTML. The checkpoint holds a combined digest of the four JSON records, normalizing checkout line endings. That detects accidental edits. The independent source of the observed results is still the workflow report.

## Where coverage ends

The source manifest records raw SHA-256 digests by repository, full commit and path. Compare GitHub’s raw content at those revisions. The tested and released application plugin, tree plugin, drive spec and fixture match byte for byte. The workflow file differs between merge and release. We inspected only selected files on current main. Reusing only the PR result for the release would have overlooked changes to the build and dependencies.

We also read the complete returned Git trees at the Notebook release and the JupyterLite merge. Under ui-tests we searched 17 files ending in .spec.ts at each revision for `(test|site|custom)[ -]?drive` without regard to case. Only Notebook's drive spec and JupyterLite's kernels spec matched. Each row of specs.json gives the project (nb for Notebook, jl for JupyterLite), path, SHA-256 and match. This limited search can miss helpers and alternative vocabulary. A missing match is no reason to dismiss other tests.

The Driver inspected the records and wrote the extractor. An independent reader used eight local calls including a corrected report lookup to verify both browsers and the change in scope. The reader also challenged using the test for a newly selected tab without the intervening folder click. The Driver then verified the test merge's source files, checked the extra timeline page and followed the separate JupyterLite deployment decision. Both roles used inherited settings. Exact model, effort, tokens and price are unknown. No agents were scored.
