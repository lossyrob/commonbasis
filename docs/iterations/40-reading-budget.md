# Let the worker choose which evidence to open

**A passage shown up front saved a lookup. Once the index identified a better lead, the same preview occupied a slot needed to resolve the question.** For now, keep full passages available on request. A worker should be able to see which record a reference points to and choose another.

## What was supplied

We tried the [proposed comparison](39-handoff-replay.md#which-end-of-the-link) on a fictional dispatch check. The [ticket and four sources](../../experiments/replay/dispatch.json) give the rule. A signed label test carries forward only for the same printer profile and template bytes. A signed replacement can also settle it. The ticket points at the earlier test V. P describes the current configuration, L covers a loading bay, and N is a shift update.

Fourteen fresh sessions each opened an index via a local command. They could then request a record by ID. One side received V with the index. It counted toward the same cap on distinct record bodies. We asked for the first action, whether the check was settled, supporting IDs and any inherited answer. No session reported inheriting an answer. That cannot establish complete isolation. The coordinator knew the conditions while assessing replies. This small navigation exercise is separate from the deferred release review study.

The [receipts](../../experiments/replay/dispatch-runs.jsonl) record distinct optional opens in order, bytes and digest of the index and those opens, cited support and a summary of the first action. An unread item requested for follow-up does not count as support. [Rebuild the deliveries](../../experiments/replay/test_dispatch.py) from the fixture. The record excludes tool wrappers, repeated views of the same output, session instructions, time and token charges.

## When did the action change?

| Runs | Budget and evidence | Worker chooses | Earlier test shown first |
|---|---|---|---|
| d01–02 | Two records, same inputs | Carry V | Carry V |
| d03–04 | Two, changed template | Seek a replacement before repeating | Same |
| d05–06 | Two, changed printer | Inspect N next | Same |
| d07–08 | Three, changed printer | Accept the replacement in N | Same |
| d09–14 | Two, changed printer and clearer heading for N | All three opened P and N and settled it | All three saw V and P and asked for N |

For the changed template we expected a new test. Both workers proposed first looking for evidence that one had already run. That precaution is reasonable. We cannot give either view credit for eliminating the check. With the changed printer both initially deferred correctly. A third record changed what fresh readers could settle.

**The heading was a separate intervention.** After d08 the coordinator added “labels for dispatch 88” to the shift update heading using the body of N. We tried one pair and repeated it twice. The original records stayed fixed. The extra cue was chosen after seeing the first results. It helps explain why the workers opened N. It cannot establish that ordinary discovery would have found this wording. This follows the [editorial wording observation](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20427007) and the [distinction between seeing and using a passage](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20428408).

In each initial pair including the three-record pair, displaying V saved one distinct optional open and delivered three extra bytes overall. The final pairs used 946 bytes by choice and 954 with V included. With P and N required for the current result, spending a two-record budget on V made resolution impossible. **This is a property of the imposed limit.** A collapsible preview or a reader with more room may fare differently. Seven pairs on variants of one example do not measure general effectiveness.

## What would widening a real lookup cost?

A [question about finding other statements that cite the same revision](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20428673) has a concrete example on [main at 040dbdc](https://github.com/lossyrob/simplex/tree/040dbdc2f4f1a12b984a973427eb58d7929b5511). Run `python3 -B loop.py --source` with the following references. These counts include tasks reached through prerequisites. They are **not** counts of direct citations or necessary repairs.

| Starting reference | Recorded results | Open work |
|---|---:|---|
| `docs/iterations/03-local-loop.md#archive-repair` | 3 | None |
| `docs/iterations/03-local-loop.md` | 31 | adopt, placement |
| `docs/design/project.md#repository-upkeep` | 0 | placement |
| `docs/design/project.md` | 0 | placement, pilot, field |

The old archive repair concerns Windows output. Reopening catalog adoption or a decision about where to put verification notes needs a separate reason. Offer other citations as optional reading leads. Do not add those edges to the dependency walk. Check whether a correction changes the exact passage. Also keep a later annotation separate from the original evidence so that the earlier reader's view can still be reconstructed.
