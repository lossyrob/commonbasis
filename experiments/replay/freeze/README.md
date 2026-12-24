# After the code merges, what should maintenance do?

**Keep checking consequential assumptions. Check whether someone is already following up before sending another request.** We saw both patterns in Kubernetes. A feature default changed after implementation and before release. In other cases the team restored a milestone hours after the linked work merged. These are useful opportunities to test coordination. The records cannot tell us how many interruptions a new service would prevent.

[Reproduce the counts](method.md) · [What seven readers would ask](reading.md) · [Controlled timing comparison](../cove/booking.md) · [Period 10](../../factory/periods/10.md)

## A plan based on the merged feature would have been wrong

Suppose a team wants a scheduler benchmark to exercise a new optimization on a stock cluster. Can it rely on the default? This consumer is hypothetical. The changes are real.

| What a reader could see, UTC in 2026 | What a planner could rely on |
| --- | --- |
| July 25 at 06:43:51, [#138916](https://github.com/kubernetes/kubernetes/pull/138916) merges | The [merged gate](https://github.com/kubernetes/kubernetes/blob/0f317be40dfb054367e4f126845c91ffdd22cdb8/pkg/features/kube_features.go#L2094-L2096) is beta and enabled by default. The PR description and its release note disagree. Pin the tested revision. |
| July 27 at 09:59:46, the original PR receives a [reference](references.csv) from [#140959](https://github.com/kubernetes/kubernetes/pull/140959) | The first version of the proposal already calls for disabling the feature. The shipping assumption is at risk. The merged setting has yet to change. |
| July 27 at 12:15:59, the change merges | [Alpha, off by default](https://github.com/kubernetes/kubernetes/blob/8739a1e42445c03d10d9d97e65681d9f5db90913/pkg/features/kube_features.go#L2121-L2123). Reconsider the benchmark configuration. The enhancement description first mentions #140959 in a recovered edit on August 21. |
| At the tagged releases | The [1.37.0 source](https://github.com/kubernetes/kubernetes/blob/v1.37.0/pkg/features/kube_features.go#L2122-L2124) has the feature off. Its changelog contains [the original on-by-default entry](https://github.com/kubernetes/kubernetes/blob/v1.37.0/CHANGELOG/CHANGELOG-1.37.md#L279) and [the later downgrade](https://github.com/kubernetes/kubernetes/blob/v1.37.0/CHANGELOG/CHANGELOG-1.37.md#L342). [1.38.0](https://github.com/kubernetes/kubernetes/blob/v1.38.0/pkg/features/kube_features.go#L2133-L2136) promotes it again. |

A project that checked the feature once at the original review could silently test the wrong thing. A project that checks the selected build before a benchmark could catch this without a message. **The useful question is when the consumer loses the ability to change course.** If the team needs to reserve a special environment earlier, it might need warning while the PR is open.

We chose a reference check after seeing the reversal. Following new same-repository PR references to the merged implementation PRs in the sample below exposed **17 candidate pairs across eight cases**. One was the reversal, 2 hours 16 minutes 13 seconds before its merge. That interval measures opportunity. We saw no real consumer, delivery or avoided mistake. Other references could matter too. A change that never names an earlier PR could escape the check entirely.

## Why an apparent deadline miss changed our assessment

The [tracking issue](https://github.com/kubernetes/enhancements/issues/5359) for Workload Controlled Swap still lacked its code links at merge. The [active owner had reported being unable to edit it](https://github.com/kubernetes/enhancements/issues/5359#issuecomment-6842947097). After [temporary removal](https://github.com/kubernetes/enhancements/issues/5359#issuecomment-7008551709) and the code merge, a contributor [asked the owner which PRs were required](https://github.com/kubernetes/enhancements/issues/5359#issuecomment-7033497057) at 07:38 UTC on November 20. At 12:24 the [owner reported](https://github.com/kubernetes/enhancements/issues/5359#issuecomment-7039479950) that three PRs had landed before cutoff. Two landed after [the general November 17 freeze](https://github.com/kubernetes/sig-release/blob/d7ce6d7278ed1315ea20253b8dd016d410bbe4e2/releases/release-1.38/README.md#summary).

* **First check.** The [rule](https://github.com/kubernetes/sig-release/blob/d7ce6d7278ed1315ea20253b8dd016d410bbe4e2/releases/release_phases.md#code-freeze) allows ready work to merge later. [#142885](https://github.com/kubernetes/kubernetes/pull/142885) had LGTM at the general freeze. The approved label first appears November 19 at 06:52:55 UTC, before the 17:48:14 merge. [Presubmits](https://github.com/kubernetes/test-infra/pull/38218) landed November 3. [Periodic jobs](https://github.com/kubernetes/test-infra/pull/38242) landed November 19 at 19:30:32.
* **Independent challenge.** The issue's [own board item](https://api.github.com/orgs/kubernetes/projectsV2/269/items/251738855?fields=407210249,407210271) covers an earlier phase. A [separate item](https://api.github.com/orgs/kubernetes/projectsV2/269/items/306921809?fields=407210229,407210249,407210271,407210274,407210275,407210277,407210278) records an approved code and test exception naming #142885. The [handbook](https://github.com/kubernetes/sig-release/blob/d7ce6d7278ed1315ea20253b8dd016d410bbe4e2/release-team/role-handbooks/enhancements/README.md#handling-multiple-exceptions-for-the-same-kep) explains why later exceptions can be on drafts.
* **Consequence.** The owner [asked for help updating the issue](https://github.com/kubernetes/enhancements/issues/5359#issuecomment-7039498160) at 12:25 on November 20. The issue body gained the code link at 13:02:46. The team [restored tracking](https://github.com/kubernetes/enhancements/issues/5359#issuecomment-7040251591) at 13:04 and the milestone returned at 13:04:34. Ordinary tracking is settled. Do not ask the owner to prove the exception again. For a historical audit, five days is the time *requested*. The decision date field is blank. Exact grant terms and coverage of the periodic jobs remain unverified. Current fields do not establish precisely when approval was visible.

## How far does that lookup problem extend?

Across [1.36](https://github.com/orgs/kubernetes/projects/241), [1.37](https://github.com/orgs/kubernetes/projects/264) and [1.38](https://github.com/orgs/kubernetes/projects/269), 35 of 322 returned board items record approved code and test exceptions. This is one project's workflow across three releases.

| Lookup in the [December 24 snapshot](items.csv) | Approved items reached |
| --- | ---: |
| Only actual enhancement issue items | 30 |
| Only items listing a kubernetes/kubernetes PR in the exception field | 30 |
| Either route | 34 |
| Also inspect draft items for the specific phase | 35 |

The two sets of five misses overlap only once. [#5758's draft](https://api.github.com/orgs/kubernetes/projectsV2/269/items/310679833?fields=407210229,407210249,407210271,407210278) lists no related PR. Its [return to the milestone](https://github.com/kubernetes/enhancements/issues/5758#issuecomment-7008384099) is separate evidence. Four of five approved drafts have a same-board enhancement matching both number and title. The fifth names [an issue in the main code repository](https://github.com/kubernetes/kubernetes/issues/138314), also referenced by [its PR](https://github.com/kubernetes/kubernetes/pull/138198). Leave that enhancement link open.

Approval alone cannot answer a release question. [#139277](https://github.com/kubernetes/kubernetes/pull/139277) has an approved exception in two cycles. In [1.37](https://github.com/kubernetes/enhancements/issues/6063#issuecomment-5104654698) the effort missed the extended deadline. In [1.38](https://github.com/kubernetes/enhancements/issues/6063#issuecomment-7054232110) the milestone came back after merge.

## When is a mismatch worth interrupting someone?

We could connect 29 approved items to both an enhancement and at least one listed code PR. In 25 cases all the listed code PRs merged in the study window. At the last of those merges, 19 enhancements were off that release's milestone. In 18 of those 19 the issue already mentioned every listed code PR. A fully linked plan can still have a pending decision.

| Of those 19, still waiting for the next milestone addition | Count |
| --- | ---: |
| Immediately | 19 |
| One hour later | 16 |
| Six hours later | 9 |
| Twelve hours later | 5 |
| One day later | 1 |

Eighteen returned between 18 minutes 13 seconds and 19 hours 16 minutes 20 seconds later. The longest interval includes the explicit request and response on #5359. We did not classify every intervention. The elapsed times establish neither a safe grace period nor what would have happened without contact. The one without a return in the window was the scheduler case above. It also lacked the tracking label at merge. Yet the feature was present in the release, with changed behavior.

There are traps in both directions. [#5607](https://github.com/kubernetes/enhancements/issues/5607#issuecomment-4139696756) returned, left and returned again. A release board still lists [#142006](https://github.com/kubernetes/kubernetes/pull/142006#issuecomment-6988249216), closed in favor of [#144298](https://github.com/kubernetes/kubernetes/pull/144298), which merged. The [enhancement returned](https://github.com/kubernetes/enhancements/issues/2837#issuecomment-7007934841). Waiting for every referenced PR to merge would keep waiting forever.

**Next test.** Give a receiving team an actual planned use and a scheduled review. Can maintenance notice a changed premise in time to revise that use, without duplicating a request already being handled? Count the work of identifying who still relies on it. No result here requires changing the product or adopting a new notification rule.
