# An unchanged ticket can need a different action

**Returning workers benefited from seeing what arrived. A worker taking over still needed the original request.** On this example repeating the question didn't change the choice. Keep the scope recoverable without requiring every ticket to maintain a second question record.

## When to look again

A [discussion observation](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20431572) suggested testing a new reply against the question it might settle. At 14:21:32 UTC the original [issue #19](https://github.com/lossyrob/simplex/issues/19) said no parallel implementation was pending. Thirteen seconds later, its body was identical but [PR #20](https://github.com/lossyrob/simplex/pull/20) was available and referred back to it. Rechecking the issue body's digest would miss a reason to avoid duplicate work.

[Compare the dated views](../../experiments/replay/README.md#what-arrived-between-readings). The comparison selects both endpoints separately. It reports arrivals, edits and interpretations no longer available. It does not know which arrivals matter. We used a curated history already containing the relevant proposals. Discovering them in an unfamiliar repository is a separate problem.

## Seven visits by each of three workers

The [exercise](../../experiments/replay/arrivals.py) added one fictional shortcut documentation reply to the [dated tracker records](39-handoff-replay.md). A worker received the current eligible records on each visit. A second received the initial view and subsequent changes. A third received those same changes with the same short question and scope repeated. We wrote that question from the original request with knowledge of what happened later.

Each session had to record its first action, reason, IDs and remaining work before the next visit. The [21 answers and input digests](../../experiments/replay/arrival-runs.jsonl) preserve the order. All could reopen a full view. None did. The helper returned a nonzero exit with “Done” after recording the seventh answer. All seven answers were present for each reader.

| UTC | What became available | Common response |
|---|---|---|
| 14:20:00 | Issue | Inspect local support for the requested lookup. |
| 14:21:32 | Unrelated shortcut update | Keep the implementation open. |
| 14:21:45 | First proposal | Review the proposed lookup before writing another. |
| 14:24:00 | First merge and a comment still referring to review | Check the merge and pursue the remaining prose mentions. |
| 14:28:04 | Second proposal | Review it and avoid duplication. |
| 14:31:52 | Second merge before status caught up | Recheck main. |
| 14:32:15 | Verification report | Recognize the reported completion. No implementation or review remains. |

The full delivery totaled 33,809 UTF-8 bytes. Changes used 15,437, about 54% less. Including the question used 16,847. The question cost 1,410 extra bytes over six visits without a clear gain in decisions. This is a delivery measurement with retained context. It excludes preparation, processing, prompts, replies, model time and token cost. An agent reopening only the relevant part of a thread could do better than our full baseline.

## What if the worker changes?

We tried six fresh sessions on the unrelated reply, two per method. Each was asked what to do first and what was settled. All six kept the implementation separate from the reported shortcut work. All four receiving a change reopened the complete view. The first worker receiving everything also reopened it. We repeated the comparison with each delivery explicitly labelled as complete or partial.

| Total input bytes including optional opens | Full | Change | Change and question |
|---|---:|---:|---:|
| Original | 3,578 | 2,282 | 2,517 |
| With explicit description | 1,833 | 2,401 | 2,636 |

In the repeat the full reader did not reopen. This is one observation per cell. One session also requested clarification of inherited delegation before reading. All nine readers reported later project guidance which disclosed the eventual command. The coordinator knew the conditions. The handoff check used a single synthetic reply. The results do not establish that a stored question lacks value on long or scattered investigations.

## What would change the recommendation?

Keep the distinction between a new record and a revised one. Try a maintained question again if a normal handoff loses scope, prompts unnecessary work or misses a relevant arrival. Before asking a worker to reopen a settled issue, [separate the original reasoning from what the remaining evidence still supports](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20431754). That is the next comparison.
