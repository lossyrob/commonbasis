# Reading the archived checks

[Finding](README.md) · [Extracted workflow evidence](reports.json) · [Path history and clocks](history.json) · [Offline checks](../test_width.py)

## Selection

The earlier [Notebook exercise](../confirmation/method.md) left two July accounts pointing to work after a dependency upgrade. Before checking the eventual outcomes on this lead, the Driver chose [the filter plan](https://github.com/jupyter/notebook/issues/7424) to test whether a literal prerequisite could be superseded. The relevant prior link was supplied. The Driver already knew the project later took newer dependencies. This was a historical investigation, with no blinded predictions or new agent comparison.

The dependency did merge. Its final discussion [mentioned a separate issue](https://github.com/jupyter/notebook/pull/7423#issuecomment-2412095947). Following its timeline led to the [width exception](https://github.com/jupyter/notebook/issues/7476) and the [removal](https://github.com/jupyter/notebook/pull/8077). This second lead was selected after seeing the outcome. Nothing in this sample estimates the frequency or lifetime of exceptions. The issue mentions a release. We checked main, without verifying a shipped package or a user's installation.

## Reconstruct the sequence

- On December 25, 2026 UTC, read the public Notebook issues, PRs, timelines, files and commits. Use the [mobile](https://github.com/jupyter/notebook/commits/ca7241086ea03b39cb2f33b2c39a8569a6ab21c5/ui-tests/test/mobile.spec.ts) and [settings](https://github.com/jupyter/notebook/commits/ca7241086ea03b39cb2f33b2c39a8569a6ab21c5/ui-tests/test/settings.spec.ts) paths from the original issue. Take the union from the change that added the allowance through the removal, by commit. We did not follow all indirect callers or changes to the runner.
- At each of the six revisions, inspect the two source files and the three named screenshot calls. Keep their line, method, explicit limit and use of a soft assertion. Compare the [parent](https://github.com/jupyter/notebook/commit/39b1e3232c297e8b779c288dc40d7d17484ec924) with [the first commit](https://github.com/jupyter/notebook/commit/7522accfa2797572f01a4c0d30103a72758ebc67) and [the second](https://github.com/jupyter/notebook/commit/fa5b780d057ba6538ef6f277cfa9e62eef452b8e). Only the two specs changed first. Removing just the three options from the parent reproduced those two files both on the first commit and at merge. Only the three PNGs changed second. The refreshed PR later included lockfile changes.
- Use GitHub opening, merge and issue closure timestamps for elapsed intervals. The recorded issue descriptions showed no later edits. PR descriptions can change. The replacement commit is dated 90 seconds after the failed report's creation. Neither the commit date nor the matching images establish when the contributor saw a particular report. The publicly recorded cross-reference and the fork workflow provide separate timing evidence.
- We also checked the August PR head and merge runs separately. The head UI workflow is marked successful. The merge UI workflow was cancelled. No report artifacts were returned for either. The later September report gives a different opportunity to check the allowance in use.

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
