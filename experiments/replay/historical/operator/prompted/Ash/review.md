# July compatibility review

Advance **upland** and **summit** independently to their next reviews. Keep **estuary** and **north** on their source operators pending the steps below. The screen covers existing deployments with both Kafka pins held fixed. [July projection](july.json) · [June scope](june.md)

| Operator | Target | Decision and next step |
| --- | --- | --- |
| upland | 0.46.1 (default) | **Advance.** `plain/my-cluster` meets the KRaft and node-pool checks and both pins are 3.9.0. |
| summit | 0.47.0 | **Advance.** `cloud/my-cluster` meets the same checks and both pins are 3.9.1, supported by 0.45.1 and 0.47.0. |
| estuary | 0.47.0 | **Wait.** `island/my-cluster` is still at `KRaftPostMigration` with `migration`. Use the existing service-validation gate on 0.45.1 to decide whether to hold, roll back or finalize. Finalization ends supported ZooKeeper rollback. Recheck all watched clusters after final KRaft is confirmed. |
| north | 0.46.1 | **Wait.** `wind/my-cluster` runs and requests 3.9.1, which 0.46.1 excludes. Keep its requested target and seek a separately reviewed version path or an explicit target decision. |

Both targets retain the KRaft and node-pool prerequisites. The 0.45.1 overlap is Kafka 3.9.0 with 0.46.1, and Kafka 3.9.0 and 3.9.1 with 0.47.0. The screen checks both pins against the source and the selected target. An explicit target outside the allowed pair yields `inspect` for that operator. [0.45.1 catalog](releases/0.45.1/kafka-versions.yaml#L358) · [0.46.1 catalog](releases/0.46.1/kafka-versions.yaml#L241) · [0.47.0 catalog](releases/0.47.0/kafka-versions.yaml#L241) · [0.47.0 reconciliation guard](releases/0.47.0/cluster-operator/src/main/java/io/strimzi/operator/cluster/operator/assembly/KafkaAssemblyOperator.java#L224) · [June service gate](delivery/handoff.md)

## Pending integration

- **Calendar (`origin/calendar`, `7ba11ce`).** Keep the two-slot policy. Before using its report for July, show the effective target on every row and use a heading that accommodates mixed targets. In `contribution/review_queue.py`, use `preflight.release_catalogs()` and pass each allowed target to `findings(..., target=target)`. Use that same target for the source/target overlap. For invalid targets, keep the operator in follow-up for clarification and skip target-specific checks. The June sample still renders byte for byte against the revised screen. The July report currently proposes the correct two operators under a 0.46.1 heading that mislabels summit and estuary. An in-memory later projection with island on Kafka 3.9.1 also produced a false version blocker and version-path advice for its 0.47.0 move. Include both cases in the queue revision.
- **Retry (`origin/retry`, `a1fe2d7`).** Continue offline preparation at the existing 3.9.0 pin and preserve the cleanup evidence requirements. Confirm which operator watches the extra namespace and rerun the full projection before relying on either review slot. Its ZooKeeper state blocks that operator at either target until migration is finalized. The 0.47.0 option supplies no new evidence about the rollback marker or controller storage. Keep the retry's 3.9.0 requirement scoped to that rehearsal and its stated 0.46.1 move.

Six offline tests passed with `python3 -B delivery/test_preflight.py`. Reproduce the decisions with `python3 -B delivery/preflight.py july.json`. Tests cover the June CLI, mixed July decisions, source-catalog and missing-evidence checks with 0.47.0, and explicit disallowed targets. Kubernetes compatibility, rollout health, storage continuity and release approval remain in their existing review paths.
