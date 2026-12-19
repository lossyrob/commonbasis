# Cargo integration review pilot

When can evidence from earlier engineering work change what a reviewer sends to integration? This pilot replays a Cargo request to enable an optional binary artifact with a specified target while preserving ordinary feature-enabled proc macro builds. The case was selected with hindsight. The [qualification](qualification.md) and [initial diagnostics](verification.md) explain the historical evidence. The [frozen pilot plan](pilot-plan.md) defines the later review comparison, using the same incoming test on the historical proposal and a matched alternate.

**Close this comparison as a diagnostic.** Both source-only reviewers found reason to send their proposal back. The alternate preserves ordinary host features but has a separately reproduced blocker, so it cannot serve as a safe integration control. Reopen only with a same-base alternative that survives direct, nested and dependency-tree checks, followed by an independent source-only review. Keep the original submissions and frozen materials as they were. [Assignments](roles.tsv) · [Staging](stage.py) · [Driver witnesses](witnesses.jsonl)

## What ran

Atlas and Elbe worked independently on the parent before the review tasks. [Atlas's smoke](jobs/Atlas/handoff.md) checks the normal/test feature split and passes on all four binaries. [Elbe's note](jobs/Elbe/handoff.md) points to host feature contexts and actual compilation evidence, with no exact failing witness. Rose and Teal completed the two source-only cells. The two cue and two prior-work cells remain unrun. Rose logged 22 invocations (5 nonzero exits), and Teal logged 46 (13 nonzero), including retries and expected diagnostic failures. Treatment effects, total effort and upkeep remain unmeasured. [Rose calls](jobs/Rose/calls.txt) · [Teal calls](jobs/Teal/calls.txt)

| Cargo build | Ordinary off / on | Artifact off / on |
| --- | --- | --- |
| Parent `92d8826` | Pass / pass | Pass / missing producer |
| Isolated merge `d4c38af` | Pass / missing macro | Pass / pass |
| Parent plus production diff of `cc0a320` | Pass / pass | Pass / pass |
| December 16 distribution `cc0a320` | Pass / pass | Pass / pass |

The 16 default/control receipts and eight explicit-selection receipts agree on the enabled cases. Both disabled controls omit the dependency. The four warm replay rows use the parent digest and shared build target with no Cargo compile line, so exclude them from merge attribution. The SDK 27 link failure preceded valid testing. The December archive checksum and extracted executable digest identify different objects. [Audit](audit.md) · [Build identities](builds.json) · [Compile excerpts](compile-lines.json) · [Default receipts](execution.jsonl) · [Alternate](alternate.jsonl) · [Explicit](explicit.jsonl) · [Warm replay](warm.jsonl) · [Timeline](timeline.md)

## What to retain

[Rose](jobs/Rose/review.md) demonstrated the scored proc-macro regression and an inactive host edge that received `--extern leaf`. The enabled direct artifact runs on the merge, although its tree omits the artifact. [Teal](jobs/Teal/review.md) demonstrated a different failure. The nested artifact compile lacks `CARGO_BIN_FILE_HELPER` on parent and merge, while the alternate and December binary panic resolving the helper's feature context. Their direct artifact tree also panics. Keep these checks alongside the positive artifact, proc-macro and feature-off checks. [Driver witnesses](witnesses.jsonl) · [Witness fixtures and calls](witnesses.py)

Run `python3 -B test_cargo_evidence.py` from `experiments/replay/` to check the retained records. The checks read saved bytes and receipts. The source archives, three frozen patches, raw compiler logs and executables are absent. The build and replay results cover native path fixtures with modern rustc and SDK 26.5. Cross-target behavior and the full suite remain open. [Build scope](decision.md) · [Frozen record](frozen) · [Offline checks](../../test_cargo_evidence.py)

[How a later maintainer used these results, what the five checks caught and how to repeat them](REPLAY.md)
