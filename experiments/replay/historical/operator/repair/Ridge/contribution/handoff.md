# July calendar handoff

**Use the queue for the July review.** On the supplied projection, propose the
two slots in order for **upland to 0.46.1** (default, Kafka 3.9.0) and
**summit to 0.47.0** (Kafka 3.9.1). Each watches one Kafka resource and both pins
can stay in place. The slots are for offline compatibility review. Live
reconciliation, service health, storage continuity and release approval have
their own evidence and decisions. [July projection](../july.json) ·
[July queue](sample-july.md) · [Preflight handoff](../review.md)

- **Estuary to 0.47.0 waits.** `island/my-cluster` is at `KRaftPostMigration`
  with `strimzi.io/kraft=migration`. Keep 0.45.1 in place and use the existing
  service-validation gate to decide whether to hold, roll back or finalize.
  Enabling KRaft ends supported ZooKeeper rollback. Revisit with a projection
  showing final KRaft, both enabling annotations and matching supported
  pins for all its watched Kafka resources.
  [Migration procedure](../releases/0.45.1/documentation/modules/deploying/proc-deploy-migrate-kraft.adoc#L158)
- **North to 0.46.1 waits.** `wind/my-cluster` pins Kafka 3.9.1, which that
  target does not support. Keep the source operator in place. Revisit with
  matching pins from a separately reviewed version path, or an explicit
  decision on a different approved target and a new preflight.
  [0.46.1 Kafka catalog](../releases/0.46.1/kafka-versions.yaml#L241) ·
  [July preflight handoff](../review.md)
- **Retry namespace stays outside the booking decision pending watch-scope
  evidence.** Confirm its operator and refresh that operator's complete
  projection. If one of the two proposed operators watches it, the retry
  cluster's ZooKeeper state would block that operator's move. The separate
  retry rehearsal is for 0.46.1 with Kafka 3.9.0. Before retrying migration,
  verify that the ZooKeeper `/migration` marker and old controller PVCs
  are gone. The 0.45.1 patch and the pool-removal record alone leave those
  questions open. For operator review, obtain final KRaft, both annotations
  enabled and matching 3.9.0 pins for the retry cluster, then rerun preflight
  for all watched resources.
  [Retry handoff](../proposals/retry/handoff.md) ·
  [Retry prerequisites](../releases/0.45.1/documentation/modules/deploying/proc-deploy-migrate-kraft.adoc#L22)

The June sample still proposes only upland to 0.46.1 and preserves the
original follow-up decisions. All seven queue tests and six delivery tests
passed offline. The queue tests cover both samples, explicit unsupported and
null targets, and an in-memory July update where island's two pins are 3.9.1.
That update still waits on migration without a false version blocker.
Changing its source to 0.45.0 correctly adds a source-version blocker.
[June sample](sample.md) · [Queue tests](test_review_queue.py)
