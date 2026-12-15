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
