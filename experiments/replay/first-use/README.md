# What can the next owner actually use?

[Period report](../../factory/periods/01.md) · [Registration and starting observations](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20549029) · [Reproduction](#repeat-the-checks)

**Check what is already there before declaring a change ready for a recipient.** A merged fix and a passing clean build left five existing checkout paths broken. In a separate staging rehearsal the new reader could quietly display the wrong value while its first delivery was still pending. The two cases have different remedies.

[Which check would have caught the next occurrence?](recurrence.md) compares fresh and updated copies through the Kafka preview.

## One revision, different workspaces

[PR #85](https://github.com/lossyrob/simplex/pull/85) added [one repair](https://github.com/lossyrob/simplex/commit/47d4ab10a42183d8a17103110927edfd34d5a07e) across five archives. We replayed updates from the proposal heads to the [actual merged revision](https://github.com/lossyrob/simplex/commit/d2e96c9e59f829e7f1a880e8d462717c5ba932ac). Each row starts in a separate disposable repository on macOS. Git's automatic CRLF conversion was on except in the last row. Every final checkout reported the same commit and a clean Git status.

| Starting point | CRLF files still subject to an LF rule | Checkpoint at the same destination |
| --- | ---: | --- |
| New checkout | 0 | Pass |
| #83, outside the five studies | 0 | Pass |
| #85 before the repair | 113 | Pilot archive failures |
| #85 first checked out after repair | 0 | Pass |
| #86 | 80 | Django archive failures |
| #87 | 87 | Cargo archive failures |
| #88 | 148 | Operator archive failures |
| #89 | 97 | Direction archive failure |
| #88 with conversion off throughout | 0 | Pass |

[Inputs and procedure](checkout.py) · [Exit status, tests reached and failure names](checkout.jsonl)

A fast-forward can leave unchanged files on disk with earlier line endings. Git can still map them back to the correct blobs. The archive checks read actual bytes. Each failed run stopped after 244 tests. The four passing runs completed 342 and both saved comparisons. The Cargo failures include multiple subtests of one method. File counts measure retained CRLF on these paths. They say nothing about the number of bad artifacts or people affected.

**What the recipients did.** After an exploratory #88 failure, two fresh maintainers received the same [ordinary resumption assignment](checkout-task.txt) offline. Aster (#83) cleared its checkout and verified the private reader in a copy. Birch (#88) held that workspace, traced the two failures to local bytes, compared the expected digests with the committed blobs and verified a fresh clone with all 342 tests. The original workspace remained unchanged. Both saw clues in Git configuration and the repair commit. Each reported about two minutes. Aster's first search included an absent index. Birch reproduced the failures with the checkpoint and plan commands.

This supports using the local checkpoint and a separate clean copy when needed. We did not reproduce a native Windows installation, establish an incident for a real contributor or revisit the earlier [redirected-output issue](https://github.com/lossyrob/simplex/issues/2).

## A successful read can be wrong

The [North Terminal application](../pilot/shift/README.md) and tickets are synthetic. The [old contract](../pilot/shift/product/initial/tickets/RT-18-floor-rollout.md) required one row per lane. Zero could mean no scans. Under [RT-39](../pilot/shift/product/later/files/tickets/RT-39-controller-rollout.md), the controller owns the slots. A missing row means “awaiting scan” and zero means a scanned empty pallet. The path and columns stay the same. The ticket places the new controller in staging while the digest upgrade is pending.

The [original grader](../pilot/shift/product/grader/check.py) first generated the new bundle. We also ran the actual reader **before** letting its matching writer replace the file, then reversed the transition. For the standard and oversize shift, rush had no scans and oversize had two scans totaling zero.

| At the existing path | Observed result on that shift |
| --- | --- |
| Old writer and old reader | Both lanes show zero under RT-18. |
| Switch the reader first | RT-39 accepts the old file. Rush falsely looks scanned. |
| Regenerate with the matching writer | Rush shows “awaiting scan” and oversize shows zero. |
| Restore the old reader alone | It rejects the sparse file. |
| Restore a matching bundle as well | The old display contract holds again. |

The rush-only shift also exposed the mismatch. The all-lanes case and all three pending-controller cases passed both transitions. Dispatch, volume and scheduler output bytes stayed equal within each case. The [six results](cutover.jsonl) show reachable behavior with an inherited file. RT-18 specifies that the old display keeps the previous shift on rejection. We verified the reader error. The tickets leave actual startup timing and observed display behavior open.

**The first rehearsal itself had a stale-file bug.** Each writer reused one output directory. A verifier removed the candidate's volume write in a disposable copy. The old file still matched, so the check passed. The [revised rehearsal](cutover.py) now starts each writer in an empty directory, reads all three JSON files there and replaces the visible board only after all outputs exist. The [omission challenge](omission.py) now detects the missing file. All six ordinary outcomes remained identical.

## Does a review question change the plan?

Eight fresh planners received the [same staging task](task.txt) with one question varied. Each had ordinary records and the previous and candidate applications. The Driver chose these cases after learning the possible failure. We [posted the comparison](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20549029) before launching planners and froze the [scoring criteria](criteria.txt) locally. The workspaces and decision windows were constructed.

| Question | Identified false zero, active contract | Explicit protection before first delivery | Kept compatible work moving, proposal only |
| --- | ---: | ---: | ---: |
| Which existing obligations need evidence before releasing this change? | 3/3 | 0/3 | 1/1 |
| What will the next consumer actually see on first use? | 3/3 | 0/3 | 1/1 |

The [grader](assessment.md) saw the plans, controller status, mechanical replay and criteria without the question assignments. Wording in the plans could reveal the prompt. All six active plans reported checking incompatible pairings. A plan can specify a fresh output directory and check a successful render while leaving the presently visible file unspecified. [Plan 07](plans/07.txt) illustrates that distinction.

**Scoring limit.** An independent scope review found a healthy alternative consistent with the same task. The display might be isolated until publication. The test scores an explicit precaution under a plausible condition. It cannot establish six unsafe releases, a past exposure or a duty to redo the controller deployment. Both pending plans respected the current contract. The pending candidate serves as a control for premature adoption. It also differs in timestamp handling.

Use [the assignment and effort table](plans/runs.tsv) to read plans [01](plans/01.txt), [02](plans/02.txt), [03](plans/03.txt), [04](plans/04.txt), [05](plans/05.txt), [06](plans/06.txt), [07](plans/07.txt) and [08](plans/08.txt). References inside raw submissions are relative to the delivered packages. We found no reason to require the new question on every review.

## When ownership becomes concrete

The [follow-through](window/README.md) took one plan into a timed exercise. A Scheduler maintainer identified a specific issue before the opening and asked Terminal Operations to act. All four Operations replies kept the build moving while protecting the wall. The existing tracker carried the information once the Driver supplied the work, access and timing. The follow-through changed both the evidence and the task. Its results cannot be attributed to either question.

## Repeat the checks

Run from a full Simplex repository. The checkout rehearsal creates temporary repositories, fetches only from this local repository and executes the historical checkpoint at the pinned merge. Review that revision before running. It takes roughly 80 seconds on the original machine.

```sh
case_dir=experiments/replay/first-use
python3 -B "$case_dir/checkout.py"
```

For the application replay use the [shift dependencies](../pilot/shift/README.md#cost-and-reproduction) with pandas 3.0.0. Only this stack is needed. Use its Python for the following commands. Supply a new directory for each package. The generated POSIX launcher uses that interpreter. The test runs logged command times separately.

```sh
python -B "$case_dir/cutover.py"
python -B "$case_dir/omission.py"
python -B "$case_dir/package.py" /tmp/north-plan live --question first
python -B "$case_dir/package.py" /tmp/north-scheduler scheduler
python -B "$case_dir/package.py" /tmp/north-opening open
```

Compare the lines as JSON to the two saved outputs. Substitute `pending` for `live`, `general` for `first`, or `confirmed` for `open`. Package assembly reproduces the inputs. It does not replay human judgment or agent responses. The ordinary repository checkpoint does not run these extra experiments.

**Settings and cost.** macOS arm64, Git 2.40.1, Python 3.9.6 for the historical checkpoint and 3.11.12 with Dask 2025.12.0, pandas 3.0.0, NumPy 2.3.5 and PyArrow 22.0.0 for the application. The [builder](package.py) uses Cypress, Opal and Cedar from [earlier ordinary submissions](../pilot/shift/submissions.jsonl). The station exercise is new. The checkout and application runs took 78 and 60 seconds respectively. The eight planner logs contain 40 launcher calls totaling 136 seconds, four nonzero exits. Timings overlap. Failed probes include mixed timestamp inputs, a corrected path type and a retried wrapper syntax error. We have no real scanner evidence that would reopen the [timestamp question](../pilot/shift/README.md#what-changed-our-recommendation).

All evaluated workers used explicitly selected GPT-6.2 Sol medium in separate contexts. Instructions and separate local directories bounded access procedurally. The Driver, authorship, direction reviews, masked grader and independent verifiers used inherited session settings. Exact model variants and effort were unavailable for those roles. Input bytes exclude the launcher, runtime and worker outputs. Tokens, monetary cost and human maintenance time were not measured.
