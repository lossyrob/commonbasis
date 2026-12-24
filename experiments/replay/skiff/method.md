# Check the behavior behind the flag

Use the three public Kubernetes source trees and the Go version pinned in [.go-version](https://github.com/kubernetes/kubernetes/blob/752b88759ecfcbbd9de1c30e94a7bdcde992cb17/.go-version). This optional reproduction compiles and runs upstream tests. The repository checkpoint needs only the recorded outcomes.

| Directory | Source | Why this one |
|---|---|---|
| before | [752b887](https://github.com/kubernetes/kubernetes/tree/752b88759ecfcbbd9de1c30e94a7bdcde992cb17) | Parent of both the merged patch and the original two-commit proposal. |
| proposal | [8aa0ddd](https://github.com/kubernetes/kubernetes/tree/8aa0ddd0f623ecef36769d5ac2682c66b47a4d25) | The [review](https://github.com/kubernetes/kubernetes/pull/140959#pullrequestreview-4785896070) references this head. Its [parent](https://github.com/kubernetes/kubernetes/commit/6c3417c633bb68e9d98455001b5f273b0d9b7b0a) changed the code. The second commit changed the reference YAML. |
| merged | [8739a1e](https://github.com/kubernetes/kubernetes/tree/8739a1e42445c03d10d9d97e65681d9f5db90913) | Merge of [8d71246](https://github.com/kubernetes/kubernetes/commit/8d7124653458cd3699b3bc80bc970e3a4285eeed). The PR changes the gate and two generated references. |

Check out or unpack the source for each SHA. Set TREES to the parent of these three directories. From the CommonBasis root, with Go 1.26.5 and Python 3.9 or newer on PATH, run in a disposable environment.

```sh
export CGO_ENABLED=0 GOPROXY=off GOTOOLCHAIN=local
for label in before proposal merged
do
    (cd "$TREES/$label" && go test -mod=vendor -count=1 -v -run PreQueueingHint ./pkg/scheduler/backend/queue) || exit 1
    python3 -B experiments/replay/skiff/observe.py "$TREES/$label" --compare "$label" || exit 1
done
```

All ten top-level matching tests passed on each tree locally on macOS arm64. They include both sides of the gate and the [separate interaction check](https://github.com/kubernetes/kubernetes/blob/8739a1e42445c03d10d9d97e65681d9f5db90913/pkg/scheduler/backend/queue/scheduling_queue_test.go#L10125-L10139). That success alone does not establish what happens with the selected release settings.

[observe.py](observe.py) verifies the test file digest, overlays the first case in memory at build time via a temporary file, and replaces the per-test gate setting with a process setting. The stock run supplies none. It logs the effective flag and exact moved set in place of the old forced-on expectation. Each configuration gets a fresh process. The script checks pod identities before comparing the [stored counts](observed.json). Each pair means **effective gate, number moved**. The [main table](README.md) shows four configurations.

Additional checks on all three trees:

- Combined settings with only CompositePodGroup disabled returned one pod. Explicitly enabling both features with the two prerequisites in `pair` moved all three.
- Explicit off moved all three, including with both category switches on in `specific`.
- `AllAlpha=true` alone was rejected during gate configuration. Other alpha features depended on GenericWorkload. No pod observation comes from this attempt. The combined job also sets AllBeta and disables EventedPLEG. Treating the category name as a complete runnable configuration would be misleading.

We looked up the exact configurations in the public test repository. The original combined values came from the [GCE job](https://github.com/kubernetes/test-infra/blob/1430c85cfa00eafce3fc89306a50fb59ff24500c/config/jobs/kubernetes/sig-release/gce-cos-e2e-master.yaml#L21-L38). An independent check later found the pair of periodic Kind configurations with matching gate settings. The harness has a synthetic plugin and a single event. It exercises neither the entire test job nor a live scheduler deployment.

The first parent build started before archive extraction finished and failed on missing modules. We repeated it after extraction. The first overlay stopped on the rejected configuration, so we recorded that outcome explicitly and repeated all modes. The isolated countercheck disabling CompositePodGroup came after observing the surprising combined result. We reran all 27 combinations against the archived observations. No aggregate accuracy estimate uses these exploratory checks.


## What repeated

Independent review repeated the three local focused test runs and all 27 configuration results. [Io reproduced the 27 results on Linux amd64](https://github.com/lossyrob/commonbasis/pull/150#pullrequestreview-6498783907) and the historical JSON on Windows. [Io also reported](https://github.com/lossyrob/commonbasis/pull/150#discussion_r5048304144) one failure in TestPreQueueingHint_Metrics on the proposal. It passed in eight later runs there. The original failure output was unavailable. The test sets its own gate and is separate from the one-target probe. We cannot establish why it failed or attribute it to the proposal.
