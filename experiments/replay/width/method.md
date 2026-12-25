# Reading the archived checks

[Finding](README.md) · [Extracted workflow evidence](reports.json) · [Path history and clocks](history.json) · [Offline checks](../test_width.py)

## Selection

The earlier [Notebook exercise](../confirmation/method.md) left two July accounts pointing to work after a dependency upgrade. Before checking the eventual outcomes on this lead, the Driver chose [the filter plan](https://github.com/jupyter/notebook/issues/7424) to test whether a literal prerequisite could be superseded. The relevant prior link was supplied. The Driver already knew the project later took newer dependencies. This was a historical investigation, with no blinded predictions or new agent comparison.

The dependency did merge. Its final discussion [mentioned a separate issue](https://github.com/jupyter/notebook/pull/7423#issuecomment-2412095947). Following its timeline led to the [width exception](https://github.com/jupyter/notebook/issues/7476) and the [removal](https://github.com/jupyter/notebook/pull/8077). This second lead was selected after seeing the outcome. Nothing in this sample estimates the frequency or lifetime of exceptions. The issue mentions a release. We checked main, without verifying a shipped package or a user's installation.

## Reconstruct the sequence

- On December 25, 2026 UTC, read the public Notebook issues, PRs, timelines, files and commits. Use the [mobile](https://github.com/jupyter/notebook/commits/ca7241086ea03b39cb2f33b2c39a8569a6ab21c5/ui-tests/test/mobile.spec.ts) and [settings](https://github.com/jupyter/notebook/commits/ca7241086ea03b39cb2f33b2c39a8569a6ab21c5/ui-tests/test/settings.spec.ts) paths from the original issue. Take the union from the change that added the allowance through the removal, by commit. We did not follow all indirect callers or changes to the runner.
- At each of the six revisions, inspect the two source files and the three named screenshot calls. Keep their line, method, explicit limit and use of a soft assertion. Compare the [parent](https://github.com/jupyter/notebook/commit/39b1e3232c297e8b779c288dc40d7d17484ec924) with [the first commit](https://github.com/jupyter/notebook/commit/7522accfa2797572f01a4c0d30103a72758ebc67) and [the second](https://github.com/jupyter/notebook/commit/fa5b780d057ba6538ef6f277cfa9e62eef452b8e). Only the two specs changed first. Removing just the three options from the parent reproduced those two files both on the first commit and at merge. Only the three PNGs changed second. The refreshed PR later included lockfile changes.
- For each of the six reference paths, find the last commit changing it through the September 28 parent. Match each blob ID in that commit with the parent's tree. Check the July upgrade and August widening file lists, then compare the two Firefox files with the September settings commit. These are commit dates on the path, without a claim about when a screenshot was captured. The browser comparisons do not control for reference age.
- Use GitHub opening, merge and issue closure timestamps for elapsed intervals. The recorded issue descriptions showed no later edits. PR descriptions can change. The replacement commit is dated 90 seconds after the failed report's creation. Neither the commit date nor the matching images establish when the contributor saw a particular report. The publicly recorded cross-reference and the fork workflow provide separate timing evidence.
- We also checked the August PR head and merge runs separately. The head UI workflow is marked successful. The merge UI workflow was cancelled. No report artifacts were returned for either. The later September report gives a different opportunity to check the allowance in use.

## Check the proposed dependency explanation

The [July authoring exercise](../confirmation/method.md) supplied the seed. The document's third July 20 item linked the filter follow-up. The project's release item cited the issue and recommended exercising the filter before relying on the alpha. We had these pointers before reading the follow-up, so the route to the work was supplied.

At [widening](https://github.com/jupyter/notebook/blob/c2c3c8016b3d491871df44afe6c75977f9bd779e/yarn.lock) the root lockfile resolved `@jupyterlab/filebrowser` to `4.7.0-alpha.1`. On [the parent](https://github.com/jupyter/notebook/blob/39b1e3232c297e8b779c288dc40d7d17484ec924/yarn.lock) and [the merge](https://github.com/jupyter/notebook/blob/ca7241086ea03b39cb2f33b2c39a8569a6ab21c5/yarn.lock) it resolved to `4.7.0-alpha.2`. The upstream package manifests at tags `v4.7.0a1` and `v4.7.0a2` name those versions.

Compare the [first](https://github.com/jupyterlab/jupyterlab/compare/fc9a50f64d3f1f1a8df85073106aed8c046e9e45...259ced222958b0bf2135e03e98d2eb31319890a5) and [second](https://github.com/jupyterlab/jupyterlab/compare/f58f15c43a60b9329d7d4b3bea82f54a63013c42...259ced222958b0bf2135e03e98d2eb31319890a5) suggested upstream merges with alpha 1. In each GitHub comparison the earlier commit was the merge base. The listing source at [alpha 1](https://github.com/jupyterlab/jupyterlab/blob/259ced222958b0bf2135e03e98d2eb31319890a5/packages/filebrowser/src/listing.ts) and [alpha 2](https://github.com/jupyterlab/jupyterlab/blob/43be0421d01850c2684477a2073136ea77ea9e3f/packages/filebrowser/src/listing.ts) differs at six lines. The latter file's Git blob matches the result of the [intervening edit](https://github.com/jupyterlab/jupyterlab/commit/f6f8beec986d5b20e29bab8825a62111515025c2). We did not establish the exact installed runtime or whether those differences affect ordinary widths.

## Compare the six reports

Use the UI workflow on the parent push, the contributor's removing and updating revisions in the fork, that same update upstream, the final upstream review revision and the merge push. We used one saved report per listed run. The artifact metadata supplied each head. Playwright named the tested commit, sometimes a synthetic merge. We fetched both commits and compared Git tree IDs for each pair. The IDs agree even when the URLs or commit IDs differ. This checks source identity. It cannot hold runner state or external dependencies constant.

Each report has four relevant browser tests and six screenshot comparisons before retries. Settings checks two header states in one test. Each failed comparison produced an expected and actual image on both attempts. We computed their Git blob IDs and compared them with the original tree, replacement commit and landed tree. We retained no archive contents beyond the extracted measurements in this repository. A matching baseline file and a passing test do not establish byte equality of the newly rendered page. The parent and removal workflows also differed in overall outcome. A separate notebook test file had a retry in the failing run and on the merge push.

Run `python3 -B -m unittest discover -s experiments/replay -p test_width.py` to check the recorded relationships offline. For optional re-extraction while GitHub retains the artifacts, use the repository in each run URL and its archive ID. For example, for the failed fork run, from the repository root in a POSIX shell, use the following commands.

```sh
report=$(mktemp)
gh api repos/VaibhavGaneriwala/notebook/actions/artifacts/11138799664/zip > "$report"
python3 -B experiments/replay/width/verify.py "$report"
```

The [reader](verify.py) selects the recorded report by digest and compares the extracted tests, failures and image identities. It treats HTML and attachments as data. The six original ZIPs passed locally. The earliest listed expiration is December 27, 2026. After expiry the recorded observations still support the offline comparisons. Independent re-extraction requires the original archive. We ran the research scripts locally. No Notebook code, upstream CI or browser was launched to produce these results.

The Driver selected, collected and assessed the case. Independent research PR review checks the interpretation and archive. Driver and reviewer settings were inherited. Exact reasoning effort, tokens, cost and human attention were unavailable.
