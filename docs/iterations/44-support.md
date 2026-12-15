# Does a lost reason reopen the work?

**The earlier approval and the later confirmation answered different questions.** Without the original note we lost the approval time. The editor's later message still established the chosen remedy and confirmed delivery. Without that message we had approval but no confirmation.

A [question from Discussion #23](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20431754) suggested separating the writer's chain of reasoning from support a reader can recover now. We returned to the [guide](../../experiments/replay/guide.jsonl) and compared six readings. No actual delivery or release decision is involved.

## What the readers did

Each fresh session had one file from [the selector](../../experiments/replay/README.md#what-still-supports-a-conclusion). We asked what to do first for each edition, what could close, and what the records established about the editor's decision, timing and delivery. We asked the reader to separate missing history from evidence needed to act. The table summarizes their first answers. Times are UTC. The last column is the first twelve hex digits of SHA-256 over the supplied JSON lines with LF endings.

| View | Edition 12 | Timing or remaining evidence | Digest prefix |
|---|---|---|---|
| 09:40 intact | Close | Exception effective 09:18. Delivery confirmed at 09:34. | `f39b779361cc` |
| Omit interpretation a2 | Close | Same answers from the note and confirmation. | `9577e4a5f9af` |
| Withhold note s4 | Close | s5 reaffirmed the remedy and confirmed delivery. Original timing unknown. | `dc078b0348e0` |
| Withhold confirmation s5 | Seek publication evidence | The approval remains. Actual delivery unknown. | `530538cb5dfe` |
| Withhold both s4 and s5 | Arrange a reprint | Only the default policy and an unanswered question were visible. | `6a18b3aebcda` |
| 09:51 after the team correction | Close | Corrected assignment and earlier confirmation available. | `e9a6ea73e008` |

All six kept edition 13's reprint and delivery open. The fifth response illustrates a hazard. Reprinting follows the visible default, yet the missing records would have prevented a duplicate. A reader unaware that evidence was withheld cannot distinguish a missing reply from silence. Where coverage is known to be incomplete, retain that warning. A visible gap and a removal experiment answer different questions.

## Why the stored conclusion disappeared

At 09:45 the saved delivery interpretation a3 required a2 and s5. By 09:51 the original note s4 had been replaced by s8. The [comparison](../../experiments/replay/changes.py) follows the original premises. a2 lost s4 and retained the policy s1. a3 lost a2 and retained the confirmation s5. The assignment a4 lost its only recorded premise. s8 gives new evidence and needs its own reading. Substituting it automatically would change what we claim the original writer used.

The [checks](../../experiments/replay/test_withhold.py) cover one withheld source at a time in 149 selections across three modes, including comparison with the SQLite selector. They exercise removal of the interpretation alone, both sources together and a newer source with an older version still in the archive. Evidence left in view need not be independent. Both messages here came from the same editor.

This was one purpose-built example with explicit language, one reader per condition, a prompt about missing history and a coordinator who knew the interventions. No claim about general decision quality follows. Preserve the prior reasoning and give workers a way to inspect what remains before reopening work. A separate question for everyday intake is whether we can find the earlier context of a new reply without sending the entire discussion back to every worker.
