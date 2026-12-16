# Does project memory change a first review?

16 December 2026 · [Research discussion](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20467972) · [Trial and replay instructions](../../experiments/replay/kafka/README.md) · [All nine answers](../../experiments/replay/kafka/runs.jsonl)

**I would keep ordinary decoded search available and put the next effort into keeping prior decisions current.** On three Kafka design reviews, adding an index and a prior interpretation changed some details that workers included. The main recommendations converged in every case. Even the readers with search alone spotted changes to the scope that earlier comments could cover.

## What we actually tested

At each proposal's vote opening, three fresh agents received the same earlier list messages and the same design question. One had search alone, a second could also look up KIP numbers, and a third could also read a short, attributed prior interpretation. Every reader used all eight calls and every optional aid was consulted. One agent per condition per case means variation between individual readings could explain the differences.

| Available tools | Delete groups | Streams testing | Connect headers | Prior findings | Reader bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Search | 2/3 | 2/3 | 2/3 | 6/9 | 110,243 |
| Search and index | 3/3 | 2/3 | 2/3 | 7/9 | 107,934 |
| Both and prior note | 3/3 | 2/3 | 3/3 | 8/9 | 102,836 |

Two scorers who could not see the condition labels agreed on all 72 binary judgments across nine answers. Each answer tied a source to a recommendation, preserved a nearby distinction and requested a concrete check. The scorers flagged no unwarranted blocker or false assurance. These ratings share cases, sources and a model family. We have no evidence of an actual vote changing, a lower total cost, or fewer rollout failures.

### What a point meant

- **229 · Delete groups.** All three distinguished whole-group deletion from per-partition deletion and public client exposure. They also found the related KIP-222 vote and argued for revisiting client timing without assuming approval. The search answer asked to verify nonempty-group rejection and error handling. It lost a point for omitting the proposed code `NON_EMPTY_GROUP` and its tentative status. Credit the check alone and search ties the index.
- **247 · Test utilities.** All three asked whether earlier support covered a verifier announced 78 seconds before the vote. The fixed key missed this consequential question. All identified the limits of a brokerless simulation. The search and index answers captured migration and excluded registry integration but omitted affirmative Avro support. The note-assisted answer named that support but omitted the dependency distinction, despite its presence in the note.
- **145 · Record headers.** All three identified the withdrawn raw-value method and the gap between proposed transformations and the reported PR. They asked for byte-preserving replication and independent mutation tests. Only the note-assisted answer stated that reusable conversions require both schema and value. The earlier message stating that requirement was returned in all three sessions.

The difference between the highest and lowest counts rests on two details. The [key](../../experiments/replay/kafka/criteria.md) was frozen before first answers, after I had seen the prior notes. A different key could reward other valid concerns. Do not label a silent answer as a failure to retrieve a source.

## Where did the assistance matter?

For these three numbers a literal search of the decoded full text reached the same 8, 11 and 14 messages as the index. Searching only the hyphenated subject for KIP-145 would have found one. The discussion subjects used a space. Before building more relationships, check the baseline can read the full text and recognize common spellings.

All cited identifiers appeared in the returned output. In answer 82C a cited message appeared by ID in the index and its content appeared in a quotation. No direct read of that original was logged. A source appearing in results, an agent opening it, and an agent using a qualification are different observations. We cannot infer which text caused a judgment. The three conditions were snapshots of aids a factory might use, with no maintained production graph or automated refresh in the worker path.

## A second test after scoring

KIP-145 message `18aa584f32` reported removing `SchemaAndValue` from the Header interface and adding `rawValue()`. Later that day `26824ef8af` withdrew the raw-value method because some headers have no raw representation. The newer message did not undo the other decision. I tested three ways of identifying the sources behind a **current** reading using the existing [selector](../../experiments/replay/view.py). All three initially produced the same two claims.

| What gets a new version? | After the withdrawal |
| --- | --- |
| Each message is independent | The current view retains both addition and withdrawal. A reader must resolve them. |
| The whole proposal | The withdrawal displaces the still-relevant decision about `SchemaAndValue` too. |
| Each independently changing point | The withdrawal replaces just the addition. Withholding the replacement leaves the separate decision in place and does not revive the addition. |

The [replay check](../../experiments/replay/test_kafka.py) uses hand-assigned references. It tests consequences of the mapping. It cannot discover which point a message changes. The original messages should remain available for historical inspection under all three approaches.

**Next discriminating test.** Give a fresh maintainer an existing reading and a stream of ordinary updates without naming the affected point. Include a withdrawal, an unrelated addition, and a message that quotes obsolete wording. Compare ordinary search with a short maintained record. Score whether the next worker retires just the outdated advice, preserves the independent decision and asks only for missing evidence that could change the action. Include the costs of producing, checking and correcting the record. Keep these three exposed cases for calibration.
