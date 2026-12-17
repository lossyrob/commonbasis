# Can the test pass without reaching the failure?

17 December 2026 · [Research objective](../intent/design-review.md#behavioral-reasoning) · [Issue #53](https://github.com/lossyrob/simplex/issues/53) · [Method and replay](../../experiments/replay/kafka/behavior.md) · [Readings](../../experiments/replay/kafka/behavior.jsonl)

**Ask what happened between operations. Keep the explanation open to revision.** In this example a new API changed the reason to investigate shutdown. A later change removed the reason to migrate the caller. Neither established that a worker stuck waiting for a broker could stop.

Ordinary search gave as good a next action as any of the three earlier records. My recommendation is to try reasoning through the sequence when a decision depends on it. The benefit of maintaining that reasoning across sessions is still open.

## What the next engineer should do

[Kafka reported](https://issues.apache.org/jira/browse/KAFKA-5697) that a Streams worker could get stuck inside an iteration and miss shutdown. Suppose the brokers stay offline. What evidence would let us move on?

| What changed | What still needs checking |
| --- | --- |
| **Before the API change.** An earlier reader traced the [call without a discovery budget](https://github.com/apache/kafka/blob/8d1e96181da777800e82b5c34457dc313539eced/clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerCoordinator.java#L274-L291). | Confirm where the worker is waiting, request shutdown and verify actual termination without broker recovery. |
| **May 26.** Discovery [now receives the budget](https://github.com/apache/kafka/blob/c470ff70d3e829c8b12f6eb6cc812c4162071a1f/clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerCoordinator.java#L304-L316). But the [caller still passes a long](https://github.com/apache/kafka/blob/c470ff70d3e829c8b12f6eb6cc812c4162071a1f/streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java#L781-L837). | Retire the old explanation. The [legacy overload](https://github.com/apache/kafka/blob/c470ff70d3e829c8b12f6eb6cc812c4162071a1f/clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java#L1109-L1178) still retries metadata with `Long.MAX_VALUE`. Test and migrate the affected call. Preserve existing clients’ semantics. |
| **June 8.** The [caller uses Duration](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java#L803-L856), which [counts metadata time](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/clients/src/main/java/org/apache/kafka/clients/consumer/KafkaConsumer.java#L1150-L1183). | Retire the migration advice for this path. Check the actual shutdown sequence. Investigate a different blocker if polling returns and the worker hangs. |

This revises our interpretation of the [earlier mail experiment](57-related-arrivals.md). Contributors [discussed the overlap](https://github.com/apache/kafka/pull/4861#issuecomment-381756287) on April 16. The [punctuation case](https://github.com/lossyrob/simplex/discussions/52) also had a Jira relation before our cutoff. Recovery from a limited corpus says little about what the whole project knew.

## The missing observation

A [follow-up on #52](https://github.com/lossyrob/simplex/discussions/52#discussioncomment-20476428) asks whether the regression even reached the state under investigation. The [ignored May test](https://github.com/apache/kafka/blob/c470ff70d3e829c8b12f6eb6cc812c4162071a1f/streams/src/test/java/org/apache/kafka/streams/KafkaStreamsTest.java#L256-L273) and the [enabled June test](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/test/java/org/apache/kafka/streams/KafkaStreamsTest.java#L268-L284) both call start and immediately close. Shutdown can [handle a worker still in CREATED](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/processor/internals/StreamThread.java#L1149-L1156). Keep that coverage.

Even if we observe a successful join, three sequences are worth distinguishing.

1. Close happens before the worker polls. This exercises early shutdown.
2. The worker enters discovery, returns, then close starts. An entry log alone admits this sequence.
3. Close starts during the wait. The worker returns from discovery **before the shutdown signal arrives**. This is possible in the model because [close starts a separate thread to signal and join workers](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java#L839-L893).

The third sequence matters if the claim concerns how a worker responds to a pending shutdown inside discovery. For a narrower claim about the public call, it may suffice to know that close began during discovery. Choose the claim first. For the stronger test, trace one worker and lookup through entry, shutdown pending and return in order. Observe cleanup and termination by an independent deadline with brokers continuously offline. A timed close returning false gives no evidence of termination on its own.

The [small executable model](../../experiments/replay/kafka/shutdown.py) looks for successful schedules that miss each trigger. It assumes eventual exit and a successful join to isolate what even that evidence leaves open. It cannot establish reachability in Kafka, real timing or the absence of other schedules.

## Did earlier reasoning help?

One earlier author wrote three cumulative paragraphs. Eight independent readers answered the same question, then challenged their own answer once without new sources. Two scorers, blind to condition and pass labels, agreed on all 16 answers. Everyone traced the relevant call, recommended the appropriate next move, limited the change and required bounded offline exit. Neither scorer found needless repeat work or an unsupported claim of success.

| Prior material | May and June reader calls | Returned bytes | Including the full author session once per alternative |
| --- | ---: | ---: | ---: |
| Search alone | 20 | 82,737 | 82,737 |
| Add dated evidence | 20 | 95,604 | 129,668 |
| Also explain the dependency | 17 | 92,615 | 126,679 |
| Also propose a failure sequence and test | 20 | 92,956 | 127,020 |

The author received 34,064 bytes over ten calls to produce one 1,523-byte draft. The last column charges that full reading cost once to each alternative that uses the draft across two handoffs. A shorter record might cost less to write. We measured returned bytes and calls, leaving thinking, upkeep over time and human effort unpriced.

**What the scores missed.** Following the new question, I checked the original answers and exact returned lines. These are retrospective observations.

- All eight initial answers sought entry into discovery before shutdown. The richest record suggests this explicitly. The question already describes a stuck poll. No May reader saw the named regression. Two May readers (`B9E19` and `7FA0B`) added an explicit explanation of the early shutdown path on the second pass. The latter had received the dependency explanation without the proposed test. Neither needed another search to explain the bypass.
- All four June readers raised early close immediately. Three saw both calls. Search alone returned the test name and close line, plus the separate CREATED branch elsewhere. That reader asked to check coverage. It could infer a risk without having seen the exact start sequence.
- All four readers given the earlier dependency revised the diagnosis on the first pass. The second pass changed no primary scores. It added narrower hypotheses, including [repeated discovery of an unavailable coordinator](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/clients/src/main/java/org/apache/kafka/clients/consumer/internals/AbstractCoordinator.java#L209-L242) (`C47DA`) and [reusing a metadata timeout in a loop](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/clients/src/main/java/org/apache/kafka/clients/consumer/internals/ConsumerNetworkClient.java#L151-L160) (`3451A`). Neither is a reproduced hang.

## Follow the wait beyond the original caller

The May search reader (`E92F1`) also asked about shutdown during global restoration. Two other May readers flagged the same loop. I traced it at the June revision. This is a separate case from the local worker test.

1. Suppose initialization has already fetched a high watermark above the starting offset. Brokers then disappear. Each [global poll](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/processor/internals/GlobalStateManagerImpl.java#L241-L289) returns empty, callbacks return and no exception intervenes. The loop updates the local offset only while visiting records. Its condition remains true.
2. [Global initialization precedes RUNNING](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/processor/internals/GlobalStreamThread.java#L268-L370). Global start waits for that state or a startup failure. The [synchronized Streams start](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java#L777-L789) can therefore retain the instance lock. A concurrent [timed close](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/KafkaStreams.java#L829-L836) needs that [same lock to enter](https://docs.oracle.com/javase/specs/jls/se8/html/jls-8.html#jls-8.4.3.6). Its internal timeout cannot cover that wait.
3. Test broker loss **after** the offset and watermark are known. Observe the restoring worker, the lock owner and the closing thread from outside both calls. A startup exception, another exit or enough offset progress would break this sequence. Losing brokers from the outset can instead exercise [earlier retries](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/processor/internals/GlobalStateManagerImpl.java#L163-L191). This is a conditional hypothesis at a historical revision.

## What would change the recommendation?

Use fresh histories with ordinary tasks that leave the triggering situation unnamed. Include passing tests that reach the condition and ones that bypass it. Compare search plus a challenge against reuse of a prior reason under equal budgets. Score the exact missing observation, contrary evidence, needless changes and cost before revealing later outcomes. Prefer a maintained explanation if it repeatedly changes warranted actions enough to pay for upkeep. This single exposed case, one reader per condition per revision, cannot establish that advantage or rule it out.
