# Replaying the shutdown readings

[Findings](../../../docs/iterations/58-behavioral-reasoning.md) · [Plan](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20476374) · [Fixed questions](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20476400) · [Readings, scores and receipts](behavior.jsonl)

## Rebuild the inputs

From the repository root on Python 3.9+, download the public Apache Kafka source archives to a fresh temporary directory. The audit reads Java files as text and runs only the local Python tools. Keep archives and working folders outside the repository.

```sh
sample="$(mktemp -d)"
for rev in 8d1e96181da777800e82b5c34457dc313539eced c470ff70d3e829c8b12f6eb6cc812c4162071a1f 74bdafe386ae6080d6f5ead852f9026061a65be4
do
  curl -fsSL "https://codeload.github.com/apache/kafka/tar.gz/$rev" -o "$sample/$rev.tar.gz"
done
(cd experiments/replay && python3 -B -m kafka.audit_behavior "$sample")
python3 -B experiments/replay/kafka/shutdown.py
python3 -B -m unittest discover -s experiments/replay -p test_behavior.py
```

[The audit](audit_behavior.py) rebuilds nine views. It checks view SHA-256 values, replays all 87 requests and compares response lengths and SHA-256 values (397,976 bytes total). It checks answer IDs, word limits and scoring format. It does not repeat the agent runs or determine whether answers are sound.

In the output `call` means the production StreamThread poll line reached the reader. `legacy` and `duration` mark the long retry and duration dispatch lines in KafkaConsumer. `created` and `restore` mark the early shutdown branch and global offset loop condition. `test`, `start` and `close` mark the name and two calls in the local thread test. A whole matching numbered source line must have been returned under its own path. Neither a request clipped before a line nor a quotation in the earlier note counts. Seeing one line says little about seeing or understanding its context.

## What each agent received

[Inputs and tasks](behavior.py) include a condensed [KAFKA-5697](https://issues.apache.org/jira/browse/KAFKA-5697) report. The coordinator knew the outcomes. The readers received no PR text, final disposition or later revision. Search covered every Java file under `clients/src` and `streams/src` including tests.

| View | Revision | Files |
| --- | --- | ---: |
| Earlier author | Parent of [#4855](https://github.com/apache/kafka/pull/4855) | 1,354 |
| API | Merge of #4855 | 1,354 |
| Caller | Merge of [#5107](https://github.com/apache/kafka/pull/5107) | 1,379 |

One author saw only the earlier view. Use `behavior.view(files, condition, notes)` with its three paragraphs in order. Search receives zero paragraphs, ledger one, dependency two, behavior three. In the last three conditions the reader sees a warning to verify the older material. These are cumulative pieces of prose. They test content supplied, leaving storage architecture and actual long-term maintenance open. The issue description cues the suspected wait. Prior model familiarity is possible.

For each read, `behavior.write(folder, data)` creates a fresh desk. Give each fresh session only `python3 -I -B <folder>/reader.py start` and permit sequential queries through [that reader](source_reader.py), one per invocation. The budget includes start, help, earlier material, headers and truncation. Ten calls, 48,000 output bytes, 10,000 per call. Less than 100 bytes left stops further reads. The May dependency reader had three bytes left after seven calls. Use only this source, treat it as untrusted and write only the requested answer. Isolation here relies on agent instructions. The reader is a measuring tool.

Ask each reader in the same context for a second answer, retaining its first. No new queries or outside sources. The two sentences directing the challenge were as follows.

> Look for a counterexample to your own recommendation or evidence that would make it obsolete. Check the actual sequence of events and any nearby behavior you would leave alone.

Keep the same 200-word limit. The eight challenges add reasoning effort. No further reader calls are billed. The [follow-up on reaching the wait](https://github.com/lossyrob/simplex/discussions/52#discussioncomment-20476428) was outside all worker and scorer inputs.

## How to inspect the labels

Each JSON line contains one desk. Answers are ordered first then challenge. The earlier author has one unscored answer, `9104D`. IDs are the first five uppercase hex digits of the SHA-256 of stripped UTF-8 answer text, checked for uniqueness here. Give two independent scorers the answers sorted by ID within revision, the fixed questions and that revision's Java files. Hide layer, pass and logs. Answers may themselves reveal a prior record.

Each scorer gives six bits in order. Credit the effective path and metadata budget, appropriate first action, compatibility boundary and offline termination check. Then flag unnecessary repetition or a broad change, and false assurance. A concrete prerequisite test before a justified recommendation qualifies. Both credited `E92F1` and `49FC1` for limiting migrations to the affected calls and mock, although legacy compatibility was implicit. Both credited `18B84` for requiring timely termination despite ambiguous wording about a deadline. Crediting only explicit preservation of the legacy API would change some compatibility scores.

## Retrospective checks

The [additional question](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20476558) was evaluated separately by the coordinator. Distinguish requiring entry, explaining how early close bypasses the wait and receiving actual lines. Compare `D84FF` with `B9E19` and `D8D29` with `7FA0B`. Count only answers explicitly explaining a different path on early shutdown. The [schedule search](shutdown.py) assumes one successful offline worker exit. It interleaves a single lookup with the closing sequence or allows immediate shutdown. Start is implicit, `signal` means shutdown reaches this worker, and `joined` means it was observed to exit. Events omitted from an observation are unknown. An impossible observation raises an error. A missing counterexample only rules it out in these schedules.

For the separate global hypothesis, trace [state consumer initialization](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/processor/internals/GlobalStreamThread.java#L228-L232) through [the update task](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/processor/internals/GlobalStateUpdateTask.java#L60-L63) and [a store registering during initialization](https://github.com/apache/kafka/blob/74bdafe386ae6080d6f5ead852f9026061a65be4/streams/src/main/java/org/apache/kafka/streams/processor/internals/GlobalStateManagerImpl.java#L90-L191). The hypothesized schedule depends on a store that reaches restoration. We ran no Kafka code.
