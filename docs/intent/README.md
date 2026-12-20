# Where the design intent stands

For the current rationale, start with [why coordination got hard and what Simplex still has to prove](coordination.md). Rob endorsed the problem and the design challenges. The choice of a shared graph remains open to evidence.

**Draft interpretation · 13 December 2026**  
This is an agent’s reading of Rob’s [first eleven messages](conversation.md). It records the reasoning behind a possible design. Only the scope of assent visible in the conversation is attributed to Rob. No priorities, permissions or implementation decisions arise from this document itself.

**Subsequent evidence.** Rob [endorsed the framing of the purpose](conversation.md#u12). The assessment below records the preceding discussion. The [first README trial](first-trial.md) is a proposed way to apply that direction.

**First design review.** Rob [endorsed learning how to improve the process itself](design-review.md#learning-how-to-reason). The [iteration 1 proposal](../iterations/01-pending-work.md) applies that direction to a README claim that depends on pending work. Its review method remains a hypothesis.

**After Crank 4.** Rob [endorsed operator observability](design-review.md#operator-observability) as part of the intended system.

**After Crank 18.** Rob [endorsed maintaining the correctness of an evolving understanding](design-review.md#maintaining-an-evolving-understanding) as a first-class capability and described a preference for an interface usable across agent platforms and software factories.

**After Crank 19.** Rob [connected shared project knowledge to a computational model](design-review.md#one-project-and-many-software-factories). He intends to use the full processor himself while supporting factories that read or help maintain the shared state through their own workflows.

**Research direction.** Rob made [behavioral reasoning](design-review.md#behavioral-reasoning) a first-class research objective. Can Simplex help a worker discover what a change or test leaves unproved?

**Evaluation.** Rob wants [different models for coordination and implementation](design-review.md#models-in-maintenance-studies). The working agent still needs to identify consequential questions.

**Project maintenance.** Rob agreed to explore [how a finding reaches other plans that rely on it](design-review.md#when-a-finding-changes-someone-elses-plan). The division of work between contributors, reviewers and maintainers remains open.

**How the pieces fit.** Rob endorsed [a knowledge store, a maintenance engine and independent software factories](design-review.md#the-store-the-maintenance-engine-and-software-factories). How to ask a participating session what its plan relies on is a proposal to explore.

## What Simplex is trying to do

Help people and agents work out what should change, decide how to change it and establish whether it worked. As intent, implementation and evidence evolve, reconsider the work that remains, including maintenance of previously delivered capabilities.

The clearest distinction came from Rob in [U05](conversation.md#u05). He identified the continuing loop as the objective and formal reasoning as one possible way to implement it. A system could pass all the checks in the catalog experiment and still fall short if a new finding never reaches the person or process making the decision.

## What the conversation supports

| Subject | Reading of Rob’s position | What remains open |
|---|---|---|
| Evidence and intent | **Stated direction.** Distinguish what is intended, what has been built and what evidence actually establishes. Derive a current understanding from that evidence. [U01](conversation.md#u01) [U03](conversation.md#u03) | The representation, how to weigh conflicting sources and when evidence expires. |
| Work geometry | **Rob’s clarification.** The steps to transform the current state into the intended one must change when we learn something or revise the design. Multiple efforts can proceed concurrently. [U03](conversation.md#u03) [U05](conversation.md#u05) [U07](conversation.md#u07) | Which steps are inferred, planned by people or dispatched automatically. |
| Design and research | **Stated direction.** Surface gaps, compare alternatives and use focused experiments to inform choices. Operators can introduce considerations the system missed. [U03](conversation.md#u03) [U04](conversation.md#u04) | How to rank research or select a solver. |
| Cost and growth | **Explicit challenge and refinement.** Start empty. Let ordinary work grow the evidence and recurring problems drive richer modeling. Keep unknowns visible while useful work continues. [U05](conversation.md#u05) [U06](conversation.md#u06) | How much detail earns its upkeep and which uncertainties matter to a particular decision. |
| Agent attention | **Explicit constraint.** Capture friction cheaply and look for patterns later. Avoid turning the working agent into a curator. [U07](conversation.md#u07) | A one-sentence report is an example. The protocol and cost budget remain open. |
| Operators | **Explicit responsibility.** The human who bears the risk owns consequential interpretation. Make that work easier. [U04](conversation.md#u04) [U08](conversation.md#u08) | Delegation boundaries, thresholds and who can accept which risks. |
| Portability | **Expressed ambition.** People and agents on different platforms could share the same knowledge and interaction protocol. [U03](conversation.md#u03) | Platform support and organizational sharing have no delivery commitment here. |
| First application | **Milestone endorsed.** Use Simplex on itself and work toward keeping its README aligned as evidence changes. [U07](conversation.md#u07) [U10](conversation.md#u10) [U11](conversation.md#u11) | Which statements to watch first, what to generate and who may publish updates. |

## Decisions, explorations and proposals

- **Already acted on.** A private repository exists under the working name Simplex. [U09](conversation.md#u09) leaves room to rename it.
- **Questions Rob raised.** Lean, statistical error propagation and a CPU analogy are avenues for exploration. Asking about them does not select a language, uncertainty model or runtime. [U04](conversation.md#u04) [U07](conversation.md#u07)
- **Agent proposals.** The proposed five core concepts, persistent questions as the execution primitive, a particular storage engine and automatic README regeneration remain candidates. The earlier Opus proposal came with an explicit qualification. [U02](conversation.md#u02) [U03](conversation.md#u03)
- **Demonstrated in a bounded example.** The [catalog experiment](../../experiments/catalog/) can check chosen premises. The [second enrollment example](../../experiments/catalog/03-bootstrap.md) shows why choosing the right premises remains a problem. A working example documents behavior. It does not settle the architecture.

## First README review

The [baseline README](https://github.com/lossyrob/simplex/blob/de3c164c46fd3d70bb014980df03afe9a650f17d/README.md) conveys the purpose, evidence distinction, low overhead and human accountability. It says little about shaping a design, revising the work plan, or continuing after delivery. Its description of the manual checker is a claim about the implementation at that revision.

**Candidate wording for the opening**

> Simplex helps people and agents work out what to build, what to investigate and how to tell whether the result meets the original intent. As evidence or priorities change, the next steps may change too. That includes revisiting work already delivered.

**Candidate first trial.** Watch the statement that evidence selection is manual. Replay the second enrollment example after a change. If the checker discovers that observation on its own, flag the present-tense claim for review and keep the historical finding intact. A single passing example would support a narrow update. It would leave general automatic discovery unproven. The [handoff question](../../experiments/catalog/03-bootstrap.md) can be tested in the same exercise.

## When the conversation continues

Preserve a new statement alongside the earlier one and identify which claim it supports, narrows or challenges. Separate who originated the idea, how Rob responded and whether a decision was made. Repetition may show salience. An agent repeating its own interpretation adds no independent endorsement. Silence leaves a proposal open.

A useful check for the next agent is whether it can recover **both** the endorsed README outcome and the absence of a decision about automatic publication. Ask for clarification only when the distinction changes a real choice.
