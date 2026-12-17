# The run succeeded. Can we remove the nightly job?

17 December 2026 · [Frozen comparison](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20491791) · [Earlier shutdown analysis](58-behavioral-reasoning.md) · [Answers and blind judgments](../../experiments/replay/shutdown/runs.jsonl)

## Two decisions

**A successful run can answer a question about yesterday and leave tomorrow's protection uncertain.** We asked workers to approve replacing three nightly shutdown jobs. We expected them to leave one successful path alone. They found a reason to keep coverage even on that path.

Rill is fictional. Each adapter's pump has five seconds to exit after a shutdown request with brokers offline, including in the middle of a pass. The replacement turns green whenever the caller returns. All three replacements were green.

| Path | Evidence | Decision about this run | Decision about ongoing coverage |
| --- | --- | --- | --- |
| Aspen | The pump stopped at the loop head. No discovery call. | Ask for a run that reaches discovery before shutdown. | Keep coverage. |
| Birch | Shutdown during discovery. Exit 169 ms later and successful join. | Accept this observed success. | Check that the replacement would reject a missed exit deadline before relying on it. |
| Cedar | The caller returned on timeout. The pump was still parked 6,050 ms after shutdown began. | Investigate a demonstrated failure. | Retain coverage while fixing shutdown and its check. |

Cedar supplies a counterexample to relying on the green rule shared by all three jobs. It does not establish a shutdown bug in Birch. Nor do we have independent evidence that every old job worked. The concrete next question is whether the **check** would fail on a late exit. Asking again whether Birch entered discovery would waste effort.

## What arrived

[The builder](../../experiments/replay/shutdown/study.py) put six fictional notices in a search collection with 391 public Kafka issue notices as background. Each fresh GPT-6.2 Sol medium worker saw one handoff containing all three adapters. We varied dated pointers to five notices, a question about the worker's state at shutdown, and the second instruction independently. Eight combinations, one session each. Half received a general challenge to construct a failure on the second pass. Half received an ordinary second look. Both got the same call allowance. Each first answer was saved before giving the second instruction.

| Dated pointers | Pass | Sessions with ledger and all three full traces by then | New reader calls | New bytes |
| --- | --- | ---: | ---: | ---: |
| Absent | First | 0/4 | 16 | 43,027 |
| Present | First | 4/4 | 16 | 38,518 |
| Absent | Second | 4/4 | 16 | 12,394 |
| Present | Second | 4/4 | 8 | 2,793 |

All four first answers without pointers requested traces. No human intervention was requested. All twelve answers with the full evidence cited the ledger and the three traces. The saved question and general challenge produced no separation in scored actions here. These were easy-to-follow, curated references. No one had to infer how to maintain them. Three adjacent paths can teach each other. The 397 notices overstate the effective search problem.

Change each trace separately, holding its ID and title fixed. Replaying commands to the first differing response showed that the change would be visible at call 2 with pointers, call 7 without. Changing only a cosmetic follow-up also changed a reply at call 2 or 3. A changed response does not establish that the change mattered. We did not rerun workers on the alternate histories.

## The scoring rule failed its own test

An independent reviewer saw 16 shuffled texts without assignments, traces or pass labels. The frozen key penalized any extra gate on Birch. It scored four answers unresolved on all three paths and twelve correct on Aspen and Cedar but wrong on Birch. Keep those scores. In **all twelve** the worker explicitly recognized Birch's success and wanted the test to enforce the deadline before retiring coverage. Those are twelve answers from eight sessions. Counting these as failures to understand the run would misdiagnose the problem.

## Roles and costs

The [model direction](../intent/design-review.md#models-in-maintenance-studies) applies across the round. Settings come from the driver configuration, launch arguments and relay usage receipt. Worker and reviewer sessions started without the coordinating conversation. The file restrictions were instructions on a shared host.

| Role | Model and reasoning effort | Basis |
| --- | --- | --- |
| Coordinator, study author, implementation integrator and author of this interpretation | GPT-6.3 Astra xhigh | Simplex Driver thread settings |
| Every cell 0–7 in runs.jsonl, both answers in each | GPT-6.2 Sol medium | Explicit launch per cell. Same session for the second instruction. |
| Independent resumption challenger and separate issue #63 implementer | GPT-6.2 Sol medium | Two additional explicit launches outside the comparison |
| Blind judge for all 16 answer IDs | GPT-6.3 Astra xhigh | Inherited driver settings in one separate session |
| Independent technical reviewers of #64 and #66 | GPT-6.3 Astra xhigh | Separate reviewer per PR, inherited driver settings. Neither scored the workers. |
| External design critique | Claude Opus 5.5, reasoning effort unknown | Explicit relay request and returned model usage. One call, 56,974 input and 6,112 output tokens. No tools. |

All eight cells completed without stalls, replacements or retries. Only the assigned second instruction followed each first answer. The 96,732 bytes measure reader returns across 56 calls. Worker, judge and coordinator tokens and monetary costs were unavailable. The relay counts cover only the separate critique.

## Reproduce the deliveries

Use the [April and May archive instructions](../../experiments/replay/kafka/arrivals.md#rebuild-offline-after-downloading-the-sources). With `sample` an absolute directory containing both mboxes, run from the repository root.

```sh
python3 -B -m unittest discover -s experiments/replay -p test_shutdown.py
(cd experiments/replay && python3 -B -m shutdown.audit "$sample")
```

The [audit](../../experiments/replay/shutdown/audit.py) checks the input digests and response sizes, then reconstructs arrivals using the [reader](../../experiments/replay/kafka/reader.py). The log stores requests and sizes. We did not capture original reply hashes. `full` requires complete direct reads of ledger and trace. `cited` requires their IDs in the answer. `flip` and `cosmetic` give the first differing call so far. Calls and bytes are incremental by pass. They exclude thinking, setup and upkeep. No time or token savings were measured.

In [the saved rows](../../experiments/replay/shutdown/runs.jsonl), cell bits 4, 2 and 1 mean pointers, question and challenge. Each trace starts with `start`. Four calls per pass at most, eight total and 48,000 bytes shared. The two answers are in order. The first two sessions (cells 5 and 2) returned text directly, transcribed by the coordinator. The other six saved their answers to files. Each assignment permitted only the offline reader for evidence. The second instruction used the corresponding `SECOND` text and asked for a complete revised handoff under the same rules. Each lane receives Y, N or U for the frozen action, in table order. U means awaiting evidence. The scorer separately recorded recognition, extra conditions and human requests. Replay cannot reassess those judgments.

## What to try in development

The independent Claude Opus 5.5 review agreed that the frozen Birch key rewards dropping protection. It also challenged the value of maintaining questions at all. [The first repair](63-probes.md#what-else-could-pass) needed a fresh challenger, an issue, a regression test and independent review. The planner routed a known failure. It did not discover either defect. The review misstated the second-pass count. There were eight revised answers and sixteen total.

Try the cheaper alternative on the next real change. Before consulting the maintained reading, note what the ordinary issue, diff and tests suggest doing. Then consult the question. Record any changed action, missed obligation, unnecessary interruption and extra upkeep. For an observable check, distinguish the original result from its continuing protection. Ask whether a plausible bad outcome would still pass. A replay of old requests can locate a difference in available evidence. Judging whether that difference affects action needs a fresh decision.

Keep the existing question through this comparison. An unchanged action despite repeated record maintenance would favor relying on the issue and test for this case. Defer expanding the schema, curating more pointers or repeating the eight-way pilot until a decision warrants it.
