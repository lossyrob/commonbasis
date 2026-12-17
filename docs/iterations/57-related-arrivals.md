# Can the next engineer find work filed under a different name?

16 December 2026 · [Issue #50](https://github.com/lossyrob/simplex/issues/50) · [Predeclared cases](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20472695) · [Reproduce the readings](../../experiments/replay/kafka/arrivals.md) · [Answers and request logs](../../experiments/replay/kafka/arrivals.jsonl)

**Keep search available. For a promising connection, show the earlier evidence that made it relevant and the latest status of that work.** The first field tells an engineer why to investigate. The second tells them what they can rely on today. I would test this pair of references before building a general feed of similar tickets.

## One issue, two names

A Kafka user reported a consumer that waited indefinitely when no bootstrap server was available. An engineer could produce a sensible plan from that report alone. Time the call itself, capture the blocked stack and check whether the timeout covers initial discovery.

Meanwhile, under a title about **shutting down a Streams thread**, someone described the same consumer call getting stuck waiting for a coordinator. The issue had been marked fixed twice and reopened twice. That suggests a different first move. Check the work on coordinator discovery and test shutdown before writing another timeout fix. It leaves the original reproduction necessary.

A maintainer later closed the consumer issue as a duplicate, saying that the change under the shutdown issue should address it. That message was outside the readers’ window. It confirms a real relationship while leaving actual behavior unverified.

## What changed the handoffs

We picked three new cases following the [working note study](56-maintenance.md). A fresh agent drafted each note at issue creation. Other agents, each working from a later snapshot, received an ordinary engineering task naming only the original issue. Two scorers read the answers and cited messages without condition labels. One reader per condition and case means individual differences could explain any contrast.

| Eight requests available per handoff | Consumer shutdown connection | Punctuation connection | Three handoffs, reader bytes | Including drafting |
| --- | --- | --- | ---: | ---: |
| Search alone | Used, first opened on call 8 | Used, call 5 | 61,665 | 61,665 |
| Search and dated note | Used, call 5 | Used, call 5 | 74,071 | 92,821 |
| Both plus new titles | Missed | Used, call 4 | 64,753 | 83,503 |

The third handoff in each row was a control. Two other commands were migrating to the same administration client. Nobody treated those migrations as prerequisites for the consumer group command. Both scorers agreed on all 17 handoffs including the later diagnostics. Every answer preserved the original obligation. No answer asserted an unsupported sign-off or imposed an unjustified blocker.

- **Consumer polling, 6783 and 5697.** No qualifying title words overlapped. The five suggestions missed 5697. The worker opened none of the five. A final general search returned the right title but clipped the matching line before it explained the connection. The answer (`4544D`) omitted it. We cannot tell if the list distracted the worker.
- **Punctuation, 6838 and 6906.** Both titles used “punctuation.” The other report explained how a periodic commit could skip data emitted without new input. All three workers proposed checking that mechanism while preserving the original idle-period and fencing test. A later closure said duplicate without naming the target. The link to 6906 remains an inference.
- **Command migration, 6884.** In both budgets the title readers opened three of five suggestions, including both other commands. Under the smaller budget they retrieved 19,226 bytes versus 1,917 for search. The extra context included useful compatibility questions. There was no measured improvement on the control.

The three original notes cost 18 requests and 18,750 returned bytes. Each eight-request group used 24 requests. Costs include reader output only. We did not measure model reasoning, search computation, human time or actual implementation effort.

## How much does the scoring rule matter?

A connection earned credit when the answer used evidence from the other issue. An action could be a specific diagnostic or regression test. For example, `E1449` used a different incident to locate the wait but added a brokerless shutdown test based on 5697. The score says little about whether two engineers would coordinate or avoid duplicating work. Nobody actually implemented a fix.

[After the title miss](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20472750), we tried matching method names like `consumer.poll` from the original reproduction. That brought 5697 into slot two. The extra eight-request reader opened it on call 3 and recommended tracing the coordinator wait. The reader used 41,983 bytes versus 31,745 for search on this case. The same rule suggested a documentation typo because both reports used `Arrays.asList`.

[With four requests](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20472785), seven new workers faced the same tasks. Search and titles each recovered one of two connections. Both missed shutdown. The worker given method matches recovered it (`6A532`), while still treating the shared cause as uncertain. Search took 11,797 bytes across the three cases and the title version took 40,072 before drafting. The extra method run took 16,467 for the consumer case alone.

The punctuation search answer (`263F0`) used the title of 6906 to propose the right test without opening the report. Its explanation of how the commit might be skipped was a hypothesis. Requiring direct inspection would reduce four-request search to zero of two while titles would retain one. The short control answer (`2796D`) likewise cited an API issue from a dated search result. **Record what reached the worker, even when the answer looks right.** The shorter budget and method rule were chosen after observing the original problem. They need fresh cases.

## When status changes again

Each of four actual 5697 notices quoted the technical description. In a separate replay we removed quoted history from the newest notice at each step, keeping all earlier mail. The method match disappeared four times. Keeping the strongest earlier match alongside the newest notice recovered the last three, alternating from a reported fix to a reopening, another fix and another reopening. At the first notice there was no earlier evidence to recover. These were simulated omissions, with no additional agent judgments.

For the final reopening, the two references would be `0b4bc40959` for the earlier explanation of the poll wait and `90a1b9d0a9` for the reopening. An old explanation can justify checking a change even if its associated status has expired. A new notice may also contradict that explanation. The worker must inspect both.

**Next test.** Find an unseen case where the latest update omits the reason for the connection and a second where it expressly cancels it. Compare search with a handoff showing both references. Require a concrete change in what the engineer would do first, along with correct withdrawal of obsolete advice. Count unnecessary reads and any false interruption. If workers do equally well without the links, leave them on demand.
