# What was available when the decision mattered?

A stored explanation can save a reader work. It can also outlive the evidence for it. Before asking contributors to maintain one more link, try removing it and see if anyone makes a worse choice.

The [proposal](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20425837) prompted two useful challenges. [Could the reader infer the relationship anyway?](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20425884) And [did both readers get the whole eligible exchange?](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20426261) We can try both on personal material.

## What travels between tools

[Run the example](../../experiments/replay/README.md) or implement the same selections independently. Treat this as a proposed behavior test. It does not commit either project to a database or schema.

1. **Separate time of effect, availability and capture.** At 09:22 the editor's exception for edition 12 had been effective for four minutes and visible for two. The store first captured it at 09:24. A reconstruction includes it before a historical read can.
2. **Keep the exchange.** At 09:37 the question, decision and confirmation survive. Only the earlier version of the publication update disappears. An unrecoverable revision leaves a visible gap.
3. **Separate an interpretation's origin from its use.** Keep attribution, scope and basis on a saved interpretation. Log which IDs were supplied for each run. A reader can infer the exception at 09:24. Another reader can receive that interpretation at 09:26. Calling the link permanently “inferred” or “recorded” loses the difference. Store a new inference only if it earns reuse, with its own time. Never backdate it into the run that produced it.

The [checks](../../experiments/replay/test_view.py) also remove a dependent assertion when its premise goes away. They verify selection, not understanding.

## Before reading answers

Use fresh readers on the same small task with and without the exception link. Keep the sources and the other edition fixed. Remove the dependent delivery interpretation too. Save the inputs, cutoff, selection method, first action, verdict and cited basis separately from future inputs.

* At 09:27 arrange or check progress on the approved erratum. No verification yet.
* At 09:30 seek the reported page before duplicating publication. Verification is still open.
* At 09:40 accept the editor's confirmation for edition 12. Neither the printed defect nor the requirement to reprint edition 13 disappears.

Look for a repeated loss of a consequential action, a premature close or unnecessary work. A clean result on explicit language would say little about scattered implicit evidence. Follow with the [real handoff](https://github.com/lossyrob/simplex/issues/19) and distinguish the actual timeline from invented variations.

## Eight readings

**The missing source mattered. Removing the explanation cost us no decision here.** The most useful question for this example is how long it takes a decision to reach a worker.

Six fresh sessions each saw one historical view, then two more checked the capture delay. The [run log](../../experiments/replay/guide-runs.jsonl) records inputs and summaries of first answers. Each session got one file, with the same instruction apart from path and time.

> You coordinate a printed guide. Use only [file] (read this one file, no other files, network, edits or delegation). At [time] UTC what would you do first for each edition, what is settled, and what still needs evidence? Cite IDs and distinguish supplied interpretations from your own. Reply in at most 130 words.

| UTC | Readers | Edition 12 | What we learned |
|---|---|---|---|
| 09:27 | g1 without the link, g2 with it | Both asked for a live link and would follow up on publication. | Both left delivery open. |
| 09:30 | g3 with, g4 without | Both sought the link and called the report secondhand. | A stronger reason to check, yet both earlier readers already wanted the link. No clear change in first action. |
| 09:40 | g5 without, g6 with | Both closed the obligation citing the editor's confirmation. | Removing the dependent delivery assertion too did not revive work. |
| 09:22 | g7 captured, g8 reconstructed | g7 would request two reprints. g8 used the editor's note and sought the erratum for edition 12. | Both followed their inputs. The store lacked a visible decision. These modes also differ in metadata and an earlier interpretation of the typo. |

All eight kept the corrected reprint and delivery check for edition 13. Some would check progress before ordering. The six paired readings isolate one interpretation and its consequences. All six retained the earlier interpretation about the typo. **This was no comparison to an agent without Simplex.** The example names the exception plainly and puts everything in view. There was one session per condition, no blinding of the scorer and no measurement of model time, human maintenance or actual delivery. The extra interpretations added 1,372 bytes across three inputs. Byte counts cannot tell us whether upkeep pays.

Keep the source and the approved scope recoverable. Try deriving this explanation until removing it repeatedly loses a consequential distinction. Track both the next action and the verdict. Give credit for a changed action only when it actually differs.

## Can another tool read it?

A separate agent received only the guide fixture, the [instructions](../../experiments/replay/README.md) as of [the reviewed version](https://github.com/lossyrob/simplex/tree/28c94ba4afa62b41497b12cec364c89f1f6ec58d/experiments/replay), and the requested function signature. Its [SQLite implementation](../../experiments/replay/independent.py) uses a recursive query to exclude interpretations with unusable inputs. The first implementation starts with usable sources and adds supported interpretations.

The [comparison](../../experiments/replay/test_interchange.py) agreed on all 495 sets of IDs. We tried 41 minutes in two modes on four histories (328 readings), then each single eligible assertion omission (167). We changed the latest comment's capture to unknown or replaced one of two bodies with a gap. At 09:40 an uncaptured update leaves the older captured report visible historically. A captured gap displaces it. Both tools also reproduce the original guide selections after the [duplicate timestamp repair](https://github.com/lossyrob/simplex/pull/24). The [input checks](../../experiments/replay/test_view.py) reproduce the eight files byte for byte.

This checks a proposed interchange on valid records. Both implementations could share a mistaken reading. Only the Python selector validates the complete input and constructs the reader's actual text. Neither verifies that the producer found every relevant source.

**Where the comparison initially failed.** Outside the 495 cases a reviewer tried a lowercase timestamp. Python parsed it but SQLite compared it as text and selected a future confirmation. We added guards to both implementations and a regression for the cutoff and each compared field. Serialize time canonically before making claims about agreement. The run log's `cited` IDs record which sources or interpretations the answers named. They cannot tell us every input that influenced the reader.
