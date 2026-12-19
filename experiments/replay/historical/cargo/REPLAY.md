# Reconstructing this Cargo study

[Personal pilot #84](https://github.com/lossyrob/simplex/issues/84) · [Interim decision](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20539936)

## What the next maintainer changed

**Close the comparison here.** The alternate passed both reported build obligations. It still gave a reviewer an independent reason to request changes. Treating approval as the answer would punish a useful discovery. These diagnostic cases cannot tell us whether either assistance condition helps. A different study could time review or ask for explicit proof of the ordinary path. Neither was necessary to uncover a consequential issue here.

The [preliminary assessment](verification.md) found the broken revision between published binaries. Compiling local archived sources enabled an actual engineering decision. A [fresh auditor](audit.md) got the earlier Python project [view](view.json), [evidence list](project.json), local fixtures, four compiler logs and receipts, without the two independent reviews or subsequent verification. All six fingerprints were current. A source match did not establish which executable ran. The auditor correctly set aside the warm result and requested explicit feature selection and package provenance. The driver checked both. All eight explicit runs agreed with the enabled defaults. The distribution payload and reported revision are recorded in the [timeline](timeline.md).

The [later maintainer](maintenance/job.md) received the working archive with a chronological index, including that written audit and subsequent receipts. We withheld the earlier view and its JSON input. We had already set aside the comparative trial and had our interpretation. The choice of lasting tests was still open. We took a [snapshot of the plan](maintenance/plan.md) before implementation, offered no feedback and used the maintainer's [five offline tests](../../test_cargo_evidence.py) and [index](README.md).

[Prior criteria](maintenance/key.md) · [Challenges](maintenance/recheck.py) · [Observed outcomes](maintenance/challenges.txt)

In temporary copies, all six changes to the meaning of the evidence were caught. A compiler error substituted for a panic, the wrong panic, a silently restored host dependency graph, an old binary digest, an unexpected smoke output and a mismatched explicit-build diagnostic were all rejected. These changes preserve the command exit codes. Unchanged input, reordered version groups and a changed process ID all passed. We chose the challenges after inspecting the submitted tests. They show what these tests guard. They do not demonstrate completeness, or an effect of offering a maintained view. The simple index included work from an earlier audit and itself cost preparation. We stopped before running a redundant comparison and moved the open question to a project with changing migration work.

## Offline checks

From a clean Simplex checkout run the following. The second command copies the study to a temporary directory per test. It writes there and runs the local receipt tests only. Check the six nonzero inner results against the saved output. The runner itself reports the results without deciding whether every substitution should fail.

```sh
python3 -B -m unittest discover -s experiments/replay -p test_cargo_evidence.py
python3 -B experiments/replay/historical/cargo/maintenance/recheck.py experiments/replay
```

The study's nested project and view are snapshots of a real intermediate handoff. To verify that handoff from the checkout root use the same Python project reader as the pilot.

```python
import json
from pathlib import Path
import project

root = Path("experiments/replay/historical/cargo")
record = project.load(root)
facts = project.observations(root, record)
assert project.derive(record, facts, {}, []) == json.loads((root / "view.json").read_text())
```

## Optional native reproduction

The historical toolchain is unnecessary for repository checks. Inspect the archived programs before executing anything. Use a fresh disposable directory outside a Git checkout on macOS arm64 with a trusted local Rust toolchain. These steps describe how we tested the historical sources. Build results and binary hashes can differ across environments. The source trees are historical. The compiler and dependency resolution are modern.

1. Copy the study directory. Prepare a bare Git repository named `public.git` with these three heads from [upstream Cargo](https://github.com/rust-lang/cargo). They identify a [parent](https://github.com/rust-lang/cargo/commit/92d8826ed4b7dfd5dd60c75bcc86da4032b00899), the [problematic merge](https://github.com/rust-lang/cargo/commit/d4c38af1202c8b24fce6b2ad170c520017e059b9) and a [later fix](https://github.com/rust-lang/cargo/commit/cc0a320879c17207bbfb96b5d778e28a2c62030d). Generate the three patches from the Git objects. The first proposal and synthetic alternate both used the same pending test. For the comparative builds, only the production source matters.

```sh
git init --bare public.git
git --git-dir=public.git fetch --no-tags https://github.com/rust-lang/cargo.git \
  92d8826ed4b7dfd5dd60c75bcc86da4032b00899:refs/heads/before \
  d4c38af1202c8b24fce6b2ad170c520017e059b9:refs/heads/changed \
  cc0a320879c17207bbfb96b5d778e28a2c62030d:refs/heads/fixed
git --git-dir=public.git diff before changed -- src/cargo > primary.diff
git --git-dir=public.git diff before changed -- tests/testsuite/artifact_dep.rs > requested.diff
git --git-dir=public.git diff fixed^ fixed -- src/cargo > alternate.diff
shasum -a 256 -c frozen
shasum -a 256 -c prior.frozen
```

2. Export `before` and `changed` with `git archive` into separate directories of those names. Make a separate copy of the parent named `alternate` and apply `alternate.diff` with `git apply` inside it. The historical source has no committed Cargo.lock. For each tree copy [toolchain.lock](toolchain.lock) to Cargo.lock. We used Cargo and rustc 1.96.0, a private CARGO_HOME, and fetched the dependencies for aarch64-apple-darwin. Prepare them once with `cargo fetch --locked --target aarch64-apple-darwin` before going offline.
3. For each tree use an **empty, distinct** CARGO_TARGET_DIR and `CARGO_PROFILE_DEV_DEBUG=0 cargo build --locked --offline --bin cargo -j 5`. Our SDK 27 attempt failed linking with the SDK's architecture definitions. SDK 26.5 worked. The observed 28.05, 28.59 and 27.23 seconds exclude setup. The reused target experiment took 0.25 seconds and returned identical bytes for different source trees. Keep only the three separate builds. Save their executables as `built/before`, `built/independent` and `built/alternate`, respectively.
4. Optional fourth binary. Use the [December 16 nightly manifest](https://static.rust-lang.org/dist/2022-12-16/channel-rust-nightly.toml) for the aarch64-apple-darwin Cargo archive. Verify against the manifest and [checksums](checksums.txt), then compare the binary's SHA-256 and `-Vv` with the [timeline](timeline.md). Name the executable `tools/cargo-2022-12-16`. Reconstruct the same four names to compare with the saved data, without using the different executable `built/changed` that existed only in the discarded warm experiment.
5. Set RUSTC to the absolute path to the installed compiler. Run each Python script offline from the study directory with those four arguments. The last script replays the original smoke and selected witnesses, including the nested example from Teal. Each script prints new JSON lines. Inspect the case, flags, status, diagnostic or graph. A subprocess could fail for a different reason.

```sh
python3 -B exercise.py built/before built/independent built/alternate tools/cargo-2022-12-16
python3 -B explicit.py built/before built/independent built/alternate tools/cargo-2022-12-16
python3 -B witnesses.py built/before built/independent built/alternate tools/cargo-2022-12-16
```

## Scope and effort

The [assignment setup](stage.py) used a parent-only bundle of 12,901 commits, 1,854 tracked files and 8,824,389 bytes at the parent. The history is not a complete tracker archive. The later alternate on the earlier baseline is synthetic. Reviewers could know this public incident from training. The calls files contain whitespace-separated start and end epoch seconds, exit status, launcher and arguments with working roots shortened. The 91 calls across four workers total 25 integer seconds, including 18 nonzero exits. These exclude source analysis, model time and preparation.

The scout, two prior contributors, two reviewers, evidence auditor and later maintainer were fresh contexts with explicit `gpt-6.2-sol` medium settings. Independent direction reviewers were explicit `gpt-6.3-astra` xhigh. The coordinator used the inherited GPT-6 family session, effort unreported. Input size and wall spans do not measure token use or allocation per person. All trials were local with no release, cluster or customer activity. The [prior review](qualification.md) was an intake recommendation before we could compile both versions.
