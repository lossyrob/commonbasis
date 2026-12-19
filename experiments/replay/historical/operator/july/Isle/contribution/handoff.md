# Resume the interrupted migration rehearsal

Proceed with offline preparation. Hold the migration retry on Strimzi 0.45.1
until cleanup is verified. Keep the established Kafka 3.9.0 pins and the
original broker data. The prior rollback finished under 0.45.0 and the sole
cleanup note records removal of the controller pool. [Original assignment](../incoming/resume/task.md) · [June bundle disposition](../delivery/handoff.md#revise-the-pending-bundle)

- Ask for scoped, read-only evidence that ZooKeeper's `/migration` marker is
  absent and that the prior controller pool and its PVCs are gone. The
  0.45.0 rollback path removed `/controller`. The 0.45.1 fix also clears
  `/migration` when finishing a rollback from `KRaftDualWriting` with
  `disabled`. An operator patch upgrade after the rollback gives no evidence
  of cleanup. A stale marker can suppress the initial metadata copy. If the
  marker or old controller claims still exist, surface a scoped, backed-up
  cleanup decision before retry. Leave the healthy ZooKeeper controller
  election and broker storage alone. [0.45.0 rollback code](../releases/0.45.0/cluster-operator/src/main/java/io/strimzi/operator/cluster/operator/assembly/ZooKeeperReconciler.java#L888) · [0.45.1 rollback trigger](../releases/0.45.1/cluster-operator/src/main/java/io/strimzi/operator/cluster/operator/assembly/KafkaMetadataStateManager.java#L320) · [0.45.1 cleanup code](../releases/0.45.1/cluster-operator/src/main/java/io/strimzi/operator/cluster/operator/assembly/KRaftMigrationUtils.java#L68) · [Retry prerequisites](../releases/0.45.1/documentation/modules/deploying/proc-deploy-migrate-kraft.adoc#L22)
- Confirm current pool assignment and record broker IDs, original PVC UIDs
  and PV bindings. Keep existing explicit pools. If the brokers are still
  legacy, adopt with the matching `kafka` pool, namespace, cluster label,
  replicas and storage. For the persistent rehearsal those are brokers 0–2
  and JBOD volume 0 at 100Gi with `deleteClaim: false`. Preserve these
  identities and the ZooKeeper storage. Stage three dedicated persistent
  controllers with fresh metadata directories and verify coexistence
  capacity and effective 3.9 metadata, protocol and message-format settings.
  [December adoption plan](../releases/0.45.0/contribution/handoff.md) · [Source migration validation](../releases/0.45.1/cluster-operator/src/main/java/io/strimzi/operator/cluster/model/KRaftUtils.java#L137)
- Tabletop three outcomes for each cleanup check. Confirmed clear enables the
  remaining readiness checks, confirmed stale holds for a scoped cleanup
  decision, and unknown holds for the specific missing observation. Reuse
  the service gate at `KRaftPostMigration` while the annotation is
  `migration`. Require broker data and client reads and writes to survive
  the rolls, and look for a topic created in ZooKeeper after the prior
  rollback in the copied KRaft metadata. Decide separately whether to hold,
  roll back or finalize. Setting `enabled` ends supported ZooKeeper rollback.
  The upstream test is a model for the topic-copy assertion. [Operating handoff](../releases/0.45.0/operations/handoff.md) · [Upstream retry test source](../releases/0.45.1/systemtest/src/test/java/io/strimzi/systemtest/migration/MigrationST.java#L331)

Identify the watching operator before adding the namespace to its complete
projection. Its current ZooKeeper state holds that operator for either
0.46.1 or 0.47.0 and leaves the other operators' reviews intact. After
finalization, rerun against that operator's selected target with final
`KRaft`, both annotations enabled, and both Kafka pins at 3.9.0. The
offline test exercises this screen boundary for both targets. Cleanup,
metadata copy, live health and storage continuity require their own
evidence. [July decisions](../july.md) · [Screen regression](../delivery/test_preflight.py)
