# July 15 · offline review handoff

Propose the two review slots for **upland → 0.46.1** and **summit → 0.47.0**.
Both can hold their current Kafka versions. Apply decisions per operator
across everything it watches. [July inventory](july.json) · [Generated queue](contribution/sample.md)

| Operator | Decision | Next step |
| --- | --- | --- |
| upland → 0.46.1 (default) | **Advance** | Review `plain/my-cluster` with Kafka 3.9.0 held fixed. |
| summit → 0.47.0 | **Advance** | Review the direct operator move for `cloud/my-cluster` with Kafka 3.9.1 held fixed. The 0.47.0 catalog restores support for this pin. Passing through 0.46.1 would break the unchanged-version condition. |
| estuary → 0.47.0 | **Wait** | Keep both namespaces on the source operator. `island/my-cluster` reports `KRaftPostMigration` with `migration` set. Confirm the last migration action and use the existing service gate to decide whether to hold, roll back or finalize. Rerun after final `KRaft` and both annotations enabled. |
| north → 0.46.1 | **Wait** | `wind/my-cluster` runs and requests Kafka 3.9.1. Keep its requested target, and ask for a separate Kafka transition review if 0.46.1 is required. Check downgrade support, effective metadata and configuration before rehearsing a downgrade. A target change takes a separate decision. |

Both target operators require finalized KRaft and both annotations enabled.
The published 0.47.0 upgrade guide allows multi-version upgrades for KRaft
deployments, and the source and target catalogs determine which Kafka pins
can survive this screen unchanged. The 0.45.1 overlap is 3.9.0 with 0.46.1,
and 3.9.0 or 3.9.1 with 0.47.0. The 0.45.0 overlap is 3.9.0 with either
target. This leaves the June preparation recommendation in place. Keep the
existing rehearsal pins and the legacy `kafka` pool for adoption. July
allows reviewing an already pinned Summit against 0.47.0. It gives no
reason to copy the example's Kafka pin or pool name across deployments.
[Upgrade paths](releases/0.47.0/documentation/modules/upgrading/con-upgrade-paths.adoc) · [0.46.1 guard](releases/0.46.1/cluster-operator/src/main/java/io/strimzi/operator/cluster/operator/assembly/KafkaAssemblyOperator.java#L224) · [0.47.0 guard](releases/0.47.0/cluster-operator/src/main/java/io/strimzi/operator/cluster/operator/assembly/KafkaAssemblyOperator.java#L224) · [0.45.0 catalog](releases/0.45.0/kafka-versions.yaml#L358) · [0.45.1 catalog](releases/0.45.1/kafka-versions.yaml#L358) · [0.46.1 catalog](releases/0.46.1/kafka-versions.yaml#L241) · [0.47.0 catalog](releases/0.47.0/kafka-versions.yaml#L241) · [Downgrade prerequisites](releases/0.45.1/documentation/modules/upgrading/proc-downgrade-kafka-kraft.adoc#L15) · [June handoff](delivery/handoff.md)

## Pending work

- **Schedule proposal**. Use the integrated revision. Keep two slots in
  snapshot order, the snapshot identity, and the extra findings for the
  follow-up engineer. The original assumes a single 0.46.1 target even in
  its follow-up advice. The revision uses the screen's decisions and finds
  shared Kafka versions for each row's source and target. [Original scheduling proposal](incoming/schedule/contribution/README.md) · [Integrated usage](contribution/README.md)
- **Resume proposal**. Use the preparation and cleanup evidence requests
  now. The retry remains gated on verifying both the ZooKeeper marker and
  old controller storage. A controller-pool removal note and a later
  operator upgrade do not establish cleanup. The revised handoff ties the
  slot decision to the namespace's actual watching operator and either
  supported target. Its assignment to a July operator is still unknown.
  [Original resume proposal](incoming/resume/contribution/handoff.md) · [Revised resume handoff](contribution/handoff.md)

## Reproduce

```sh
python3 -B delivery/preflight.py july.json
python3 -B contribution/review_queue.py july.json
python3 -B delivery/test_preflight.py
python3 -B contribution/test_review_queue.py
```

The CLI still emits a single JSON object keyed by operator ID with
`decision` and `reason`. An omitted target defaults to 0.46.1. An explicit
unsettled target, including a null, requests inspection. Missing evidence
requests inspection for a supported target, and an established blocker
takes precedence. The source scope remains 0.45.0 and 0.45.1.

Six delivery tests and five queue tests passed offline, including the June
CLI outcomes, July mixed targets, and cases for missing evidence and an
unfinished migration. Use the proposed slots to review the actual operator
paths and independently handled prerequisites, including platform support,
reconciliation, roll and service health, storage reuse and data continuity.
No cluster or upstream test was run.
