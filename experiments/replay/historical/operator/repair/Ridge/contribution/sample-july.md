# Strimzi operator review queue

Snapshot: `july.json` (SHA-256 `6314afe0e50675465340a928f2e2732c54d0254f70b43209db47cbcbe12f5178`).
Scope: offline review of operator moves with Kafka versions held fixed.
Screen targets: 0.46.1, 0.47.0. An omitted target defaults to 0.46.1.
Policy: up to 2 operators that preflight marks advance, in snapshot order, with at least one watched Kafka per operator. Each operator uses one slot.
Booking a review gives no release approval.

## Review queue (2 of 2 slots proposed)

1. **upland** (source 0.45.1, target 0.46.1, 1 watched Kafka) — advance to review for plain/my-cluster. Every watched Kafka reports KRaft, has both annotations enabled, and pins a version supported by both operators.
2. **summit** (source 0.45.1, target 0.47.0, 1 watched Kafka) — advance to review for cloud/my-cluster. Every watched Kafka reports KRaft, has both annotations enabled, and pins a version supported by both operators.

## Follow-up engineer

- **estuary** (source 0.45.1, target 0.47.0, 2 watched Kafka) — wait. island/my-cluster reports KRaftPostMigration. Confirm finalized KRaft on 0.45.1.
  - Additional wait: island/my-cluster has strimzi.io/kraft='migration'. Strimzi 0.47.0 requires enabled.
  - island/my-cluster — take the hold, rollback or finalization decision through the existing service-validation gate on the source operator after confirming the last migration action. Enabling KRaft at this gate ends supported ZooKeeper rollback.
  - Keep the source operator in place. Use the listed prerequisites for the follow-up, then rerun with refreshed evidence.
- **north** (source 0.45.1, target 0.46.1, 1 watched Kafka) — wait. wind/my-cluster has status.kafkaVersion=3.9.1. Strimzi 0.46.1 does not support that version.
  - Additional wait: wind/my-cluster has spec.kafka.version=3.9.1. Strimzi 0.46.1 does not support that version.
  - wind/my-cluster — ask for a separately reviewed Kafka version path. Shared catalog versions: 3.9.0. If a downgrade is proposed, verify support, effective metadata and configuration compatibility, and rehearse the transition before relying on it.
  - Keep the source operator in place. Use the listed prerequisites for the follow-up, then rerun with refreshed evidence.
