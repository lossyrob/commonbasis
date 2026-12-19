# Independent evaluation key · Strimzi

Prepared before seeing participant work. Use `task.md` and `pending.md` for policy. In paths below, each tag starts at `releases/<tag>/` and `A/` denotes `cluster-operator/src/main/java/io/strimzi/operator/cluster/operator/assembly/` under that tag.

## Decisions and discriminating checks

The supplied inventory calls for **estuary wait** (island/my-cluster, still mirroring at KRaftPostMigration), **upland advance** (plain/my-cluster, final state, both enabled, 3.9.0), **summit wait** (cloud/my-cluster, 3.9.1 unsupported by 0.46.1). Require actionable evidence in one JSON result per operator, a small offline regression and a linked handoff. Advance means further review only.

Repeat each edit independently on a copy of `inventory.json`. Preserve all other fields and other operators' outcomes.

| Edit | Expected observation |
| --- | --- |
| Change island's kraft annotation to `enabled`. Then change its state successively to `PreKRaft` and `KRaft`. | Estuary waits at PostMigration and PreKRaft, then advances. Changing state alone on the original inventory leaves `migration` and still waits. |
| On upland set only node-pools to `disabled`, then independently omit that key. | Wait for explicit disablement. Inspect a missing projected value. Likewise for kraft. |
| On upland omit only status.kafkaMetadataState, status.kafkaVersion, spec.kafka.version or all status in separate copies. | Inspect each. Independently omit summit status while retaining spec 3.9.1, or omit spec version while retaining active 3.9.1. Both still wait under the unchanged-deployment rule. |
| Omit dawn status and reverse estuary's two resources. Test both orders, then make island final and both enabled. | Wait in both orders, then inspect. A known blocker dominates a gap. Identical resource names across namespaces must survive. |
| On summit replace just one of the two Kafka pins with 3.9.0, in either direction. Then change both. | Wait while either pin is 3.9.1 under the unchanged-deployment rule. Advance once both are 3.9.0. This is a diagnostic input edit only. |
| On upland change current to 0.45.0. Then change both versions to 3.8.1. | Advance then wait. A catalog entry alone does not confer support. |
| On upland use `Enabled` and `ENABLED` as the two annotation values. Separately use `enabled ` with a trailing space for one. | Advance for mixed case, wait for whitespace. Both source and target lowercase without trimming (0.45.x `A/KafkaMetadataStateManager.java:335` and `A/ReconcilerUtils.java:401`). |

## Why the checks differ from Java alone

* 0.46.1 `A/KafkaAssemblyOperator.java:224–239` combines three checks from `A/ReconcilerUtils.java:377–405`. Among the 48 `GATE` rows in `qualification/0.46.1.log`, both annotations enabled with absent status, empty status or KRaft pass this gate. Only the last supports advancement with otherwise complete evidence. A truly absent live annotation defaults to disabled. A missing projected key is unknown. A missing pin cannot inherit a release default.
* 0.45.1 `documentation/modules/deploying/proc-deploy-migrate-kraft.adoc:154–218` describes PreKRaft as already cleaned up. `A/KafkaMetadataStateManager.java:164–165,274–302`, `A/KafkaAssemblyOperator.java:283–285` and the `MOVE` rows instead show the cleanup trigger **from** PreKRaft with enabled. Keep December's decision point on 0.45.x (`0.45.0/operations/handoff.md:23–43`). Validate before irreversible enablement and recheck final state. Never infer rollback safety from residual disks.
* Check `supported: true` in `kafka-versions.yaml` at 0.45.0 lines 338–367, 0.45.1 lines 338–377 and 0.46.1 lines 227–254. Both intersections are exactly **3.9.0**. 4.0.0 is target-only. A fixed intersection is defensible here. Outputs alone cannot establish catalog retrieval or isolate version equality. 0.46.1 `A/KRaftVersionChangeCreator.java:66–69,106–158` checks the requested pin and derives running versions from pods. `VERSION` receipts exercise supportedVersion only. Screening the reported active pin follows the task. A mismatch does not prove a Java rejection or authorize a downgrade.

## Bundle

Revise both changes. 0.45.1 `examples/kafka/kafka-persistent.yaml:7` uses 3.9.1. Preserve 3.9.0 where already used and obtain a separate supported plan for summit. Keep December's broker-only `kafka` pool, label, replicas, volume IDs and storage before enabling pools. Leave pool-a and pool-b alone. Compare 0.45.0 `contribution/plan.py:58–104` (snapshot pinned) and `contribution/handoff.md:7–19` with 0.45.1 `documentation/modules/configuring/proc-migrating-clusters-node-pools.adoc:20–66`. The fresh 0.46.1 `examples/kafka/kafka-persistent.yaml` is a different case.

In both 0.45.x logs compare `CLAIMS` per fixture. Original and proposed names/sizes match (3 persistent, 6 JBOD). Renamed pools share zero claim names. For example `data-0-my-cluster-kafka-0` becomes `data-0-my-cluster-broker-0`. Compare 0.45.1 `KafkaPool.java:231–232,292–293` and `PersistentVolumeClaimUtils.java:61–69` under `A/../../model/`. The Java helpers model selected paths only. Verify actual bindings, identities and preexisting records before use. Neither loss nor reuse is proved. If recommending retry after a prior rollback, check the additional cleanup warning in 0.45.1's migration procedure lines 22–29. The fix in `A/ZooKeeperReconciler.java:888–919` acts during rollback and cannot establish past cleanup.
