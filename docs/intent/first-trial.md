# First trial · Keep the Simplex README aligned

**Proposal.** Can a fresh agent use a new piece of evidence to find a statement that needs attention, explain the effect and propose the smallest warranted change? The [milestone](conversation.md#u11) and [purpose](conversation.md#u12) have operator support. This trial design is open for revision.

## One real change in intent evidence

The [original opening](https://github.com/lossyrob/simplex/blob/de3c164c46fd3d70bb014980df03afe9a650f17d/README.md#L1-L5) asks what remains and how the team will know it is done. That still fits. The following paragraph barely mentions how a team designs alternatives or revisits delivered work. U12 strengthens the case for covering both. Treat this as an omission in the account of the goal. It establishes no new software capability.

**Candidate replacement for the opening paragraph**

> Simplex explores how people and agents can turn an intention into a design, a plan and evidence that the result works. As they learn more, they revisit design choices, revise the work that remains and check whether earlier deliveries still meet their purpose. The people who own the risk decide how to proceed when the evidence is incomplete.

## Run one complete cycle

1. Start with the opening, the [description of manual evidence selection](https://github.com/lossyrob/simplex/blob/de3c164c46fd3d70bb014980df03afe9a650f17d/README.md#L7-L13) and the [run instructions](https://github.com/lossyrob/simplex/blob/de3c164c46fd3d70bb014980df03afe9a650f17d/README.md#L23-L36). For each, keep a locator, the question it answers, its evidence and what would make the answer worth checking again. Plain files suffice for this trial.
2. Reproduce the [second enrollment example](../../experiments/catalog/03-bootstrap.md). Introduce a new observation without adding its ID to the original list of premises. Test a change that finds the relevant challenge. Include another snapshot as a control. Preserve the separate evidence about A and B.
3. Compare the affected statements before and after. A behavioral change may warrant edits in two paragraphs. Preserve the historical result with its original revision. Detecting one special case would leave general discovery unproven.
4. Produce a proposed diff with supporting evidence and unresolved decisions. Recheck it against the example. Replay the same input and then an unrelated change. Neither should create new work. Leave publication as a separate decision.

## How to tell whether it helped

Give a fresh session the baseline and an unseen change without this answer key. Compare against an ordinary README review given the same change. Record missed statements, spurious edits, extra work for the contributing agent and operator interruptions.

A useful run catches the affected passages, explains what remains valid and stops when there is nothing left to reconcile. If someone has to point out the exact sentence or add the decisive observation to the question by hand, record that friction. The trial has not demonstrated discovery yet.

The next design decision is which repeated parts of this cycle deserve automation. Let the observed failures guide that choice.
