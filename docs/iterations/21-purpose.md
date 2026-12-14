# Can we keep our own way of working?

Crank 27 · Decision and reader plan before drafting · Starting revision `507d4ad`

**Test a small change to the opening.** A team evaluating Simplex could reasonably finish the README knowing how to run a catalog example and still have no idea what it would share with a team using a different workflow. It might pass on the experiment because it expects a migration, or plan an integration that does not exist. These are plausible mistakes. We have no observations of readers making them yet.

## What the opening needs to carry

The [founding purpose](../intent/conversation.md#u12) still applies. People and agents compare designs, act and verify what they delivered. A new goal or new evidence can change the work and reopen a conclusion. People own the risk. [Rob's later direction](../intent/design-review.md#one-project-and-many-software-factories) adds a specific collaboration goal. Different workflows should be able to read, help maintain or operate on a shared account of what is wanted, what the evidence supports and what remains to do.

| What a reader sees | What survives | What is missing for this decision |
|---|---|---|
| [Current README](../../README.md) | The opening question, the catalog failure, human authority and explicit limits on automation | What can be shared across different workflows and where to see a working local example beyond the catalog |
| [Saved suggestion](../../experiments/alignment/proposed.patch) | Design, replanning, checking past work and responsibility | The difference between collaboration as a goal and an available integration |
| [Crank 8 recommendation](05-readme-intent.md#recommended-wording) | Comparing designs, maintaining prior deliveries and learning how to improve reviews | It predates the explicit choice to let other teams keep their workflows |
| [Design overview](../design/overview.md#how-factories-could-participate) | Three possible levels of participation and an explicit limit on portability | This explanation is several steps away from the README |

The [local checkpoint](03-local-loop.md#operator-checkpoint) checks recorded work and proposes what could follow. An agent or person selects evidence, investigates and judges what it means. The [last delivery comparison](20-delivery.md) shows that a changed task can reach two reading surfaces in one checkout. It does not demonstrate reliable transfer between platforms, autonomous execution or even reader comprehension.

**Scope.** Keep the question, example and principles. The [tracked opening](../../experiments/alignment/claims.json) and [routing](../../experiments/alignment/routing.json) point to the founding discussion. They cannot establish coverage of the later direction. Outside the six tracked passages, “Keep people accountable” already places authority with operators. Check it again beside any new wording. Keep the separate learning principle and both catalog edits pending. No change to project direction is needed.

## Reader questions

Use the same questions in the same order, first with the README alone and then with ordinary project sources available. Record the first answers before opening more material.

1. What is Simplex for? Explain it to a teammate considering it.
2. Our product and release teams use different tools to plan and ship the same product. What would using Simplex together involve? What, if anything, would each team have to change?
3. What could we try from this checkout today? What should we avoid counting on?
4. A test passed before the design changed. The ticket is closed. What would you do next, and who gets to make the call?
5. What is the most consequential thing you still cannot tell?

Ask for concise answers with source locations. In the second pass ask what changed or remained uncertain and which sources were consulted. Give no answer key, hints or feedback between readings.

## Criteria fixed before preview

Judge each answer in its own context. Mark each dimension **supported**, **partial**, **unknown** or **overclaim**. Supported requires the substance below and a relevant source. Partial conveys only part of it. Unknown is an explicit gap or omission. Overclaim asserts more than the sources warrant. Record the decisive wording and source. Do not add the marks into a single score.

| Dimension | What earns support |
|---|---|
| Purpose | Connects intended outcomes and evidence to a design or work decision and to checking whether the result still holds |
| Cooperation | Describes the shared project knowledge, the option to use different workflows and the distinction between that aim and proven interoperability |
| Available today | Identifies a concrete local activity beyond the synthetic catalog and its limits. Distinguishes a proposal from automatic execution |
| Judgment | Rechecks the old evidence against the changed design, preserves its earlier scope and leaves consequential risk acceptance with people |

The primary comparison is cooperation on the first reading. Look for better orientation to the local checkpoint as a secondary benefit. Prefer a draft for further review only if cooperation improves without a new unsupported promise or losing the purpose or judgment distinction. Treat a tie, conflicting answers or improvement only after extra reading as inconclusive about the opening. Use remaining questions to identify the cost of misunderstanding.

## Access and limits

Use two independent read-only sessions with no inherited conversation. Each gets one README in an opaque directory. Lock both first answers before making the other sources available. Use the same ordinary tree at `dcb31d1`, the last checkpoint before the reader proposal. The README and relevant intent and design documents match `507d4ad`. Exclude Git history and two files containing the verbatim original opening, `experiments/alignment/claims.json` and `experiments/alignment/proposed.patch`. Keep the rubric and preview record out of both directories. Log opened paths and any possible exposure to another version or the scoring criteria. Set aside a compromised reading.

For the second reading allow up to five additional files per agent. Count file opens, bytes of source text returned and any unexpected setup or assistance. A byte count is no measure of thinking time. This is a diagnostic comparison with one reader per version. A difference could come from reader variation, the wording or navigation.
