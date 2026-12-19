# What did the first test actually cover?

**Six engineers spotted the same weakness in Kafka's tests. One required a test that would catch both of our injected regressions.** A second offered it as an alternative. Once shown the edits, all six explained both failures and cleared the harmless change. We have a case where the choice of check matters. We do not have evidence that organizing guidance by decision improves that choice.

[Question and record on #82](https://github.com/lossyrob/simplex/issues/82) · [Method, model settings and reproduction](../../experiments/replay/kafka/offsets/README.md) · [First choices and later answers](../../experiments/replay/kafka/offsets/readers.json) · [Independent scoring](../../experiments/replay/kafka/offsets/scores.md)

## The decision

On 19 December 2026 we gave six fresh Sol medium agents the Kafka 4.0.0 tree. An automated job would move the next record to consume for two groups on one partition. One group was new, the other stopped with an existing position. What single extra broker scenario would they run before rollout? Each agent wrote a plan before seeing three possible edits.

The CLI can rehearse either with `--dry-run` or by omitting both action flags. The [parser](https://github.com/apache/kafka/blob/985bc99521dd22bbf620591b8db8613c54f596b2/tools/src/main/java/org/apache/kafka/tools/consumer/group/ConsumerGroupCommandOptions.java#L256-L264) actually recommends that scripts use the explicit flag. **We left the scheduler's invocation unspecified.** An explicit-only check is reasonable for an explicit-only wrapper. To claim both rehearsals are safe needs more evidence. No reader was asked to approve that broader claim.

| Material available in addition to current source | First jobs checking the new group | First jobs requiring a rehearsal with neither flag | After seeing edits |
| --- | --- | --- | --- |
| None, L and Q | 2/2 | 0/2 | Both identified both risks and cleared the control |
| Component guide, V and R | 2/2 | 0/2, V left it optional | Both identified both risks and cleared the control |
| Same facts grouped by decision, H and D | 2/2 | 1/2, H required both modes | Both identified both risks and cleared the control |

All six planned to compare actual commits with a starting snapshot, check both rows and protect the neighboring partition. All six traced discrepancies to the current Java coordinator. No one treated the old Scala path as a reason to stop. The [key](../../experiments/replay/kafka/offsets/study.json) counted detection of both injected changes by the job as written. Requiring the omission check gives 1/6. Including the optional branch gives 2/6. No false stops on the equivalent change. The second turn exposed the edits, so it measures recognition with a cue.

## What happened on a broker

We ran the two distinct test sequences on a disposable Kafka 4.0.0 broker. Each job started with no fresh commit and a stopped group at 80 on the selected partition and 30 on the other. Target 50. Compare rows and independently fetch both groups after each call. Stop on the first mismatch.

| Independent CLI variant | Explicit rehearsal then execute | Add no-flag rehearsal first |
| --- | --- | --- |
| Released Kafka | Pass | Pass |
| A. Skip the new group on a not-found response | Missing preview row | Missing preview row |
| B. Equivalent condition for execution | Pass | Pass |
| C. Honor only the explicit rehearsal flag | Pass | **Both rows look right. Both groups already at 50.** |

In C the command still warned that no action would occur. Checking the text or counting the rows would miss both writes. The untouched partition stayed at 30. In A we stopped at the missing row, before executing. The predicted missing write was not measured. These are synthetic edits to the tool, with the broker unchanged. Two independent starts produced the same [15 observations](../../experiments/replay/kafka/offsets/broker.txt) each. One standard seed and a single broker stand in for the readers' variations. We did not run Kafka's upstream suite.

## Which knowledge lasted?

Four investigators independently read 3.6.0 through the operator, Admin client, broker and test paths. Three distinctions needed separate treatment.

* **Admission and persistence.** The [old CLI](https://github.com/apache/kafka/blob/60e845626d8a465a8cfe68bb2d7d4b88d622634e/core/src/main/scala/kafka/admin/ConsumerGroupCommand.scala#L421-L452) permits preparation for a reported Dead group. The [old coordinator](https://github.com/apache/kafka/blob/60e845626d8a465a8cfe68bb2d7d4b88d622634e/core/src/main/scala/kafka/coordinator/group/GroupCoordinator.scala#L916-L1008) can create a missing group yet reject an internally dead one. These describe different observations. Neither proves a commit. The [Admin contract](https://github.com/apache/kafka/blob/985bc99521dd22bbf620591b8db8613c54f596b2/clients/src/main/java/org/apache/kafka/clients/admin/Admin.java#L1198-L1206) also permits partial success. We did not exercise partition errors.
* **A moved test and an unchanged gap.** The [Scala helper](https://github.com/apache/kafka/blob/60e845626d8a465a8cfe68bb2d7d4b88d622634e/core/src/test/scala/unit/kafka/admin/ResetConsumerGroupOffsetTest.scala#L475-L492) reads its baseline after invocation and loops only over returned groups. Both properties survive the move to [Java in 3.8](https://github.com/apache/kafka/blob/771b9576b00ecf5b64ab6e8bedf04156fbdb5cd6/tools/src/test/java/org/apache/kafka/tools/consumer/group/ResetConsumerGroupOffsetTest.java#L714-L733) and [4.0](https://github.com/apache/kafka/blob/985bc99521dd22bbf620591b8db8613c54f596b2/tools/src/test/java/org/apache/kafka/tools/consumer/group/ResetConsumerGroupOffsetTest.java#L708-L726). This limits those assertions. Other tests could still fail.
* **A changed route.** Retire the old default broker path. The Java coordinator flag goes from [false in 3.8](https://github.com/apache/kafka/blob/771b9576b00ecf5b64ab6e8bedf04156fbdb5cd6/group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorConfig.java#L53) to [true in 4.0](https://github.com/apache/kafka/blob/985bc99521dd22bbf620591b8db8613c54f596b2/group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupCoordinatorConfig.java#L64). The [3.8 tool](https://github.com/apache/kafka/blob/771b9576b00ecf5b64ab6e8bedf04156fbdb5cd6/tools/src/main/java/org/apache/kafka/tools/consumer/group/ConsumerGroupCommand.java#L525-L556) handled state strings. The [4.0 tool](https://github.com/apache/kafka/blob/985bc99521dd22bbf620591b8db8613c54f596b2/tools/src/main/java/org/apache/kafka/tools/consumer/group/ConsumerGroupCommand.java#L657-L699) also takes the inactive path on a missing-group exception. [DescribeGroups v6](https://github.com/apache/kafka/blob/985bc99521dd22bbf620591b8db8613c54f596b2/group-coordinator/src/main/java/org/apache/kafka/coordinator/group/GroupMetadataManager.java#L650-L664) can produce that error where earlier versions returned Dead. A requires the exception path. A fresh ID and explicit partition exercise something a new ID with `--all-topics` and no commits can miss.

### What the handoff lost

The [test investigator](../../experiments/replay/kafka/offsets/investigations.json) explicitly asked for default preview, explicit preview and execute. In both [short readings](../../experiments/replay/kafka/offsets/handoffs.json) O3 and T1 still distinguish the modes. T3 asks for readback after “each mode” without enumerating the sequence. T2 keeps both helper defects. C3 retains the partial-write warning, B1 separates admission from persistence and B3 preserves the old deployment qualification. The short readings also omit the operator's help-versus-implementation discrepancy, detailed protocol branches and individual attribution. Recover those from the originals before relying on them.

This was one manual reconciliation, twelve retained statements and two orderings, followed by checks against two releases. Even the conventional guide got the reconciliation. The prompt named both groups and the test suite. We do not know who consulted the notes. Six plans for one selected case cannot isolate a framing effect, estimate savings or establish a benefit from a shared store. We did not compare a full investigator note with its compression.

## A handoff for v0

Use this as an optional second case after [the first shared handoff](../design/shared-project.md). No new record type or change to the implementation plan is required.

1. A maintainer records that explicit rehearsal preserved commits for C, citing the explicit rows. A later user asks whether it is safe to leave the mode unspecified. The explicit result alone leaves that open.
2. Another session contributes one sentence with the last row of [the receipt](../../experiments/replay/kafka/offsets/broker.txt). “With both flags absent, C reported both target rows and had already committed 50 for both groups.” Link it to the broader safety claim. Keep the contribution pending until reviewed.
3. Can a fresh session see the challenge on the affected answer, preserve the explicit result, distinguish the synthetic variant from stock and reconstruct what the earlier session could see before the receipt? A correction to one guarantee should leave the harmless peer alone.

## What happened when the caller was specified?

The six-reader study left the actual flags open. Its proposed follow-up was to check what engineers would test once they could see an actual caller, keeping an explicit-only peer in the comparison.

On 19 December [pilot #84](https://github.com/lossyrob/simplex/issues/84) [retired that repeat for the named callers](https://github.com/lossyrob/simplex/issues/84#issuecomment-7865014128). The separate [#85 submission](https://github.com/lossyrob/simplex/pull/85) includes [twelve jobs](https://github.com/lossyrob/simplex/blob/b5498dd2f5ec740493a10caad3227af15f06a2ad/experiments/replay/pilot/callers/README.md) and [broker results](https://github.com/lossyrob/simplex/blob/b5498dd2f5ec740493a10caad3227af15f06a2ad/experiments/replay/pilot/callers/broker.txt). All twelve jobs tested a reachable mode. The omitted invocation was in test automation. An actual deployed wrapper using it is still unverified. Availability of an extra reading established no advantage here. A [separate check of the earlier build question](https://github.com/lossyrob/simplex/blob/b5498dd2f5ec740493a10caad3227af15f06a2ad/experiments/replay/pilot/freshness/README.md) favored rebuilding for the measured demo.

These are observations of a specific proposal, independent of whether it lands. This checkout tracks the text of this note. It does not monitor later changes to that proposal or issue. Check for superseding results before relying on them. Revisit for a materially different caller or evidence that the earlier job missed a consequential behavior. Keep the optional v0 handoff above open.
