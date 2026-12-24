# Two versions of “off by default” required different follow-up

**Which prior checks could we keep using?** In a Kubernetes scheduler replay, an early proposal for 1.37 kept one queue optimization working with the beta test settings. The merged change stopped exercising it under those same settings. Both said off by default. Both passed the same focused tests in our initial runs. [One later run failed](method.md#what-repeated) in one of those ten tests, the metrics test. The separate behavioral probe reproduced.

[How to reproduce](method.md) · [Six independent assessments](readers.md) · [Original release question](../freeze/README.md)

## What changed during review

When something changes in a cluster, the scheduler can reconsider pods it previously couldn't schedule. A plugin can suggest which pods matter. We used a real [queue test](https://github.com/kubernetes/kubernetes/blob/752b88759ecfcbbd9de1c30e94a7bdcde992cb17/pkg/scheduler/backend/queue/scheduling_queue_test.go#L9517-L9541) that supplies a hint naming just the first of three pods. We counted which pods left the unschedulable set after a node was added. One means the hint narrowed the work. Three means it didn't.

On July 27, 2026, a [reviewer proposed changing the stage too](https://github.com/kubernetes/kubernetes/pull/140959#discussion_r3656210260). The [same reviewer later raised the issue of test jobs](https://github.com/kubernetes/kubernetes/pull/140959#discussion_r3656422051). We replayed the actual earlier review head, the merge and their common parent. The parent and the review head both used a beta feature called `SchedulerPreQueueingHints`. The merge made it alpha.

| Scheduler source | Stock | Beta settings | Alpha and beta settings | Explicit on only |
|---|---|---|---|---|
| [Parent](https://github.com/kubernetes/kubernetes/blob/752b88759ecfcbbd9de1c30e94a7bdcde992cb17/pkg/features/kube_features.go#L2121-L2123) · beta on | 1 | 1 | 3 | 1 |
| [Reviewed proposal](https://github.com/kubernetes/kubernetes/blob/8aa0ddd0f623ecef36769d5ac2682c66b47a4d25/pkg/features/kube_features.go#L2121-L2123) · beta off | 3 | 1 | 3 | 1 |
| [Merged](https://github.com/kubernetes/kubernetes/blob/8739a1e42445c03d10d9d97e65681d9f5db90913/pkg/features/kube_features.go#L2121-L2123) · alpha off | 3 | 3 | 3 | 1 |

The two middle test configurations come from the [hourly beta job](https://github.com/kubernetes/test-infra/blob/1430c85cfa00eafce3fc89306a50fb59ff24500c/config/jobs/kubernetes/sig-testing/kubernetes-kind-ci.yaml#L103-L138) and [two-hourly combined job](https://github.com/kubernetes/test-infra/blob/1430c85cfa00eafce3fc89306a50fb59ff24500c/config/jobs/kubernetes/sig-testing/kubernetes-kind-ci.yaml#L250-L285). The first appears on the master blocking dashboard and the second on the informing dashboard. We applied their gate values in a local Go process. No actual job run, release block, historical loss of coverage, performance change or deployed impact is established.

**Why didn't the combined settings recover coverage?** They enable the optimization on every version. They also enable CompositePodGroup. The [queue explicitly skips narrowing](https://github.com/kubernetes/kubernetes/blob/8739a1e42445c03d10d9d97e65681d9f5db90913/pkg/scheduler/backend/queue/scheduling_queue.go#L1824-L1832) in that case. Turning off only CompositePodGroup moved the count from three to one on all three builds. The [existing focused test](https://github.com/kubernetes/kubernetes/blob/8739a1e42445c03d10d9d97e65681d9f5db90913/pkg/scheduler/backend/queue/scheduling_queue_test.go#L10125-L10139) already documents this interaction. Our question concerned which plans could rely on a given configuration.

## What should be reopened?

Suppose a team had verified **“this beta job setup exercises narrowing”** against the earlier proposal. After the stage change, repeat the demonstration with a suitable configuration. Explicit enablement alone worked in this harness. Retain the stock run if its purpose was to describe out-of-the-box behavior, but refresh that observation on the chosen build. Keep a frozen example of the old result as history.

That distinction depends on the purpose of the run. A list of affected files or a flag value alone wouldn't tell a maintainer which action to take. When reading a new decision, ask **which observation should still be reproducible, under which settings, on what version?** Try to disprove the most consequential assumption before issuing replacement work.

This is a proposed practice. The jobs' owners did not ask us to change their configurations. The [reader comparison](readers.md) exposed the difficulty of making the connection without supplying the job. It provides no clear advantage for giving analysts a previously maintained reading.
