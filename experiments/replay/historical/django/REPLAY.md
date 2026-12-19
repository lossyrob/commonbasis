# Rechecking the Django observations

## What we retained

The [implementation inputs](frozen) hash to `bdcee38dadb9537816624bc5310829202ab489937f8b1e0207dab1cfa9ec8f38`. The [maintenance inputs](carry-frozen) hash to `24800ee84ee464b05b3b7f9793759a5e4d5296f99b86a65b44d0e82e322a6071`. The latter include all six immutable implementation submissions. These are local freezes with a [publicly sourced study log in the private repo](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20539509). They do not supply independent timestamps for each file.

The per-person JSON stores insertions and replacements, hashes of the before and after files, launcher calls, the natural-language handoff and test outcomes. References inside handoffs point into the worker's original checkout. The Markdown here preserves what was actually written. The [Django license](DJANGO-LICENSE) applies to upstream material. No full source snapshots, Git histories, virtual environments or machine-specific launchers are included.

## Offline review

From the Simplex root run `python3 -B -m unittest discover -s experiments/replay -p test_historical_work.py`. This checks the frozen manifests, comparisons and recorded outcomes. It does not execute upstream software. The pilot used Python 3.13.14, SQLite 3.53.1 with JSON support, asgiref 3.8.1 and sqlparse 0.5.3 on macOS arm64.

## Optional historical execution

Inspect the old software and contributions before running them. Use a disposable environment outside any checkout with no credentials. Copy this directory to the environment. While preparing it, create a Python environment at `venv` with the versions above. Prepare a bare Git repository named `evidence.git` with full ancestry and no checkout. Use the public [Django repository](https://github.com/django/django) and the three exact commit IDs in [pins.json](pins.json) under local heads `before`, `change` and `repair`. Verify the fourth value is `repair^` and that `before^` is `136a1e89278070fd100f27d9519529be8a8a8c10`. For example, in a fresh copy with network access for setup only, run the following commands.

```sh
git init --bare evidence.git
git --git-dir=evidence.git fetch --no-tags https://github.com/django/django.git \
  a76035e925ff4e6d8676c65cb135c74b993b1039:refs/heads/before \
  00c690efbc0b10f67924687f24a7b30397bf47d9:refs/heads/change \
  c1fa3fdd040718356e5a3b9a0fe699d73f47a940:refs/heads/repair
git --git-dir=evidence.git rev-parse repair^ before^
```

After disconnecting, run these in that directory. Each command expects its output directory to be absent. The first three runs leave logs to compare with [receipts.json](receipts.json). The last checks all submitted changes. Some historical tests are **expected to fail**. Check the failing assertion and the evidence for its scope.

```sh
python3 -B measure.py pass1
python3 -B sidecuts.py
python3 -B check_condition.py comparison
python3 -B rerun.py
```

The [grader](judge.py) applies each implementation to the original parent and runs its test modules, the focused composite and bulk suites, and the isolated probes. It then takes the same parent and submitted tests, substitutes the historical production file and removes the independent additions from that comparison. All six historical runs executed 61 tests each. No claim about an entire release suite follows.

The [maintenance grader](keep.py) identifies changed test methods by syntax, then runs only those methods in five contexts. Each time it uses the test file from the submission. This does not run that historical revision's whole native suite. The [replay](rerun.py) recreates files by their edit hashes and compares test counts, identities of failing methods, key database observations and summary statuses. Inspect individual test code and log details to distinguish mechanisms. A changed environment can require requalification.

## Boundaries, failed attempts and cost

- The [working-agent setup](stage.py) used a bundle containing only the ancestors of `before`, a single branch, no remote and a per-worker virtual environment launcher. The [maintenance setup](carry-stage.py) cloned that state using macOS copy-on-write and applied the archived delivery. These scripts document setup for new sessions, not steps required by the replay. Each checkout exposed 33,283 commits and 6,878 tracked files totaling 44,599,798 source bytes. File sizes are availability, not measured reading.
- The first five exploratory runs omitted registration of the composite test app. All five failed at setup. Adding its test selector made the comparison executable. The failed receipts remain beside the successful ones.
- Juniper's earlier report was 1,816 bytes. Rowan and Aspen referred to it. Their successors saw the handoff alone where assigned. The linked report was unavailable. Zinc explicitly recorded that gap. No regrading with a repaired packet.
- The second static grader got an export that still contained our additional historical canary. The grader identified it and excluded it. We found that file in the grader's source copy only, absent from all seven original and twelve maintenance worktrees. The assignment and outcomes were withheld from this grader. This is imperfect masking. The independent executions and source cutoffs carry the behavioral claims.
- All engineer, maintenance and prior-review runs and the historical scout used explicitly assigned `gpt-6.2-sol` medium in separate contexts. Both static readers used explicit `gpt-6.3-astra` xhigh. The driver used the inherited GPT-6 family session, specific effort unreported. The launchers recorded 47 invocations including 12 nonzero for the six deliveries, 83 including 25 nonzero for maintenance, and two successful calls for Juniper. The sums of integer-second launcher spans were 25, 51 and 2 seconds respectively. These include intentional failing probes. They exclude model deliberation, search, staging and independent adjudication. We have no reliable per-worker token or dollar cost.
- Six paired observations in a deliberately selected failure give a lead for comparison. No one was tasked with building the deployed shared service. No conclusion here requires a new storage field or operator gate.

## What if we just kept the tests?

The second independent direction review asked whether ordinary failures would have made the second behavior obvious. We tried carrying each unchanged addition forward to the immediate repair parent and the repair itself. This differs from the historical test replay above, which substituted the earlier test file to isolate its assertion.

[Replay script](compare-repairs.py) · [Every application attempt and result](comparison-cuts.jsonl)

There were 323 commits reachable from the repair parent beyond the implementation starting point. Seven of the twelve isolated test additions applied on both sides as three-line-context diffs. The four deferred-rejection checks and one JSON test did not apply on either side. That is ten patch failures across the two revisions. They indicate a maintenance cost. These tests came from hypothetical alternative histories, so a failure to apply is not evidence of a defect. The 14 successful applications took about 8.7 summed seconds to test, excluding staging.

Four checks went from failing to passing. The three still failing tell different stories.

| Check | At the repair parent | At repair |
|---|---|---|
| Beryl, field hook and predicate | Stored 10 and 20 | Stored −20 and −20. Preparation changed and both rows now took the same branch. |
| Truffle, JSON selection and result | No row matched the expected SQL NULL | Identical assertion and observed empty result. A single red check can hide a different failure. |
| Zinc, internal flags | False where true was expected | True where false was expected |

Beryl's ordinary failure report contains evidence sufficient to prompt a new investigation. Truffle's first assertion does not distinguish the explanations. Comparing names and pass/fail alone misses both distinctions. Keep a focused executable check when cheap and split the observable effects if the same outcome admits different causes. We did not ask a third Django team to work from an archive of twelve artificial predecessor reviews.

To repeat this exploratory check in the disposable environment, run `python3 -B compare-repairs.py` without a pre-existing `compare-output` directory. The new result is written to `compare-output/observations.jsonl`. The script checks only direct applicability and never rebases, edits or commits the contributions.
