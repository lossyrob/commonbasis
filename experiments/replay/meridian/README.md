# What can a release team still claim?

A Kubernetes release decision changed one default. In three relevant packages **the same 515 tests and subtests still passed** in our replay. Should the release team accept the previous verification?

For one concrete promise, keep the evidence about opt-in behavior and reconsider any plan that relies on the default. The difference is visible in the actual checks below. This is a retrospective local study of Kubernetes 1.37, with no upstream action or assessment of release safety.

## Which decision changed?

In July, the [design for pod-level resource managers](https://github.com/kubernetes/enhancements/blob/72f675ef7626b0b8ceafe4e4e0a68fd60f6538e9/keps/sig-node/5526-pod-level-resource-managers/README.md#L1815) called for the feature to be on by default at Beta. The [implementation record](https://github.com/kubernetes/kubernetes/blob/42850664fd99edca42ca8bbfd20ecfb197fdbdc7/test/compatibility_lifecycle/reference/versioned_feature_list.yaml#L1546-L1555) matched. On August 5 [#141209](https://github.com/kubernetes/kubernetes/pull/141209) deliberately turned it off by default, citing three unresolved issues and asking about tests that might depend on the old setting.

The [released feature table](https://github.com/kubernetes/kubernetes/blob/f54c212e3a2f75d674b717a9b29052b20b60aefc/test/compatibility_lifecycle/reference/versioned_feature_list.yaml#L1551-L1560) and [website](https://github.com/kubernetes/website/blob/9d8935dd97caff0d158fd8989d391e6b803ed3ca/content/en/docs/reference/command-line-tools-reference/feature-gates/PodLevelResourceManagers.md) agree on Beta, off. That closes the question about the published default. It leaves the [specific design criterion](https://github.com/kubernetes/enhancements/blob/a5f009d04fb8258c4adbf73a2e66463111abb1dd/keps/sig-node/5526-pod-level-resource-managers/README.md#L1815) unmet as written at the release snapshot. [General guidance](https://github.com/kubernetes/enhancements/blob/a5f009d04fb8258c4adbf73a2e66463111abb1dd/keps/sig-architecture/5241-beta-featuregate-promotion-requirements/README.md#L171-L173) anticipates some exceptions. Whether the team formally changed or waived that particular criterion is unknown from this reading.

A [freeze notice](https://github.com/kubernetes/enhancements/issues/5526#issuecomment-5204992952) and [exception request](https://github.com/kubernetes/enhancements/issues/5526#issuecomment-5207119903) concern **documentation timing**. They cannot settle the graduation question. The [website change](https://github.com/kubernetes/website/pull/56828) was already open before the code merged. Check ongoing work before filing another task. A general [checklist assessment](https://github.com/kubernetes/enhancements/issues/5526#issuecomment-5377019097) can coexist with this narrower open question.

## What would break the inference from passing tests?

The design says to keep the pod's [CPUs](https://github.com/kubernetes/enhancements/blob/72f675ef7626b0b8ceafe4e4e0a68fd60f6538e9/keps/sig-node/5526-pod-level-resource-managers/README.md#L1153-L1159) and [memory](https://github.com/kubernetes/enhancements/blob/72f675ef7626b0b8ceafe4e4e0a68fd60f6538e9/keps/sig-node/5526-pod-level-resource-managers/README.md#L1353-L1359) reserved until its last container goes away. A specific counterexample would be returning resources to the free pool while another container still needs them.

We selected three packages from the [earlier test change for the Beta default](https://github.com/kubernetes/kubernetes/pull/140792). On the first parent and the [merge](https://github.com/kubernetes/kubernetes/commit/556aa74b7a1d15a5a1745fba1227f7c7d92ba299), PodResources passed 48 named tests including subtests, CPU manager 305 and memory manager 162. Some tests explicitly set gates. We repeated with Go statement coverage twice on each tree. Of 1,351 instrumented blocks, two went from hit in both parent runs to untouched in both merge runs. Three others varied even within a tree. We excluded those from interpretation.

Both stable changes were the lookup for a pod assignment in container removal, one for [CPU](https://github.com/kubernetes/kubernetes/blob/556aa74b7a1d15a5a1745fba1227f7c7d92ba299/pkg/kubelet/cm/cpumanager/policy_static.go#L670-L682) and one for [memory](https://github.com/kubernetes/kubernetes/blob/556aa74b7a1d15a5a1745fba1227f7c7d92ba299/pkg/kubelet/cm/memorymanager/policy_static.go#L619-L630). The nested release blocks went untouched in **all four** runs. It would be wrong to report that the change lost a working test of last-container release. The older check never established that behavior in these packages.

We then added two local tests with a pod allocation and two containers. Each uses the project's in-memory state and actual removal policy with a fake topology manager. Remove one container and check that the pod keeps its allocation and the free pool stays unchanged. Remove the last and check that the pod allocation clears and the resources return. With the policy disabled the test skips before setting up managed state.

| Source tree | Default CPU | Default memory | Explicitly enabled CPU | Explicitly enabled memory |
|---|---|---|---|---|
| [First parent](ec9448c.json) | Pass | Pass | Pass | Pass |
| [Merged](556aa74.json) | Skip | Skip | Pass | Pass |

Both test commands succeeded. The skip is intentional in our probe. We selected the two behaviors after examining coverage. This exercises removal from constructed state, with no allocation, restart, upgrade, whole-node or cluster claim. It gives no evidence of a regression.

## What should maintenance send?

A proposed response for a team using this evidence follows. No real recipient or delivery is implied.

> The 1.37 default changed to off. Keep the frozen result. For the new build, use an explicit opt-in run to check last-container release. The default run skips that check. Keep any separate promise to support users with no configuration open. If a decision relies on declaring all Beta criteria met, ask the feature owner where the default requirement was revised or excepted. The docs timing request covers a different question.

A change can invalidate eligibility for a claim while preserving evidence for another. An unresolved claim deserves follow-up only where a plan needs it. The published choice alone gives no reason to revert the change.

## How to repeat it

We found the case by looking for changes in defaults even when the stage agreed in Kubernetes enhancement metadata and the versioned feature list. We screened 1.36 through 1.38, comparing roughly 30 days before each release with the release tag and nearby enhancement snapshots. This was a search for a case, with incomplete and sometimes missing metadata. A timestamp-selected commit need not be the exact public main that day. We make no frequency or exhaustiveness claim. We used public GitHub sources and did not consult linked private conversations.

Use the [parent](https://github.com/kubernetes/kubernetes/tree/ec9448ceef13adbbcd3fa9f09b4d3c1fa54cc674) and [merge](https://github.com/kubernetes/kubernetes/tree/556aa74b7a1d15a5a1745fba1227f7c7d92ba299) as two separate source trees with vendored dependencies. From each root, use a different output directory for each run. For the ordinary pass omit the two coverage options. Inspect package and named test results in the JSON and compare coverage blocks by file and coordinates.

```sh
go test -mod=vendor -p=3 -count=1 -timeout=8m -json -covermode=set \
  -coverprofile="$out/cover" ./pkg/kubelet/apis/podresources \
  ./pkg/kubelet/cm/cpumanager ./pkg/kubelet/cm/memorymanager > "$out/results.json"
```

From this directory, run `python3 -B recheck.py /absolute/path/to/tree` for each tree. The [runner](recheck.py) adds [CPU](cpu.txt) and [memory](memory.txt) tests with a temporary Go overlay. It reads the subtest outcomes, rejects missing or repeated results and leaves the source untouched. The archived JSON files are the compact results. Original coverage output and full Go logs are outside the repository. The Driver selected and judged this case, using Go 1.26.5, Darwin arm64, CGO disabled and vendored sources offline. No evaluated readers. Driver and independent reviewer settings were inherited, exact model and effort unverified. No measured token or human-time cost.
