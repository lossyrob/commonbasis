# What CommonBasis is trying to make possible

**The failure that motivated it.** A cross-repository project had plans, tests, audits and reviews. A conditional workaround survived a handoff as a reassuring conclusion. A failure discovered on one component never prompted a sufficient investigation of another component using a related mechanism. The consequences emerged late. This is the account in [work-notes discussion 12](https://github.com/lossyrob/work-notes/discussions/12), drafted by Opus. Rob [qualified its proposals](../intent/conversation.md#u03). The examples in this repository use invented observations.

The genealogy project supplied a useful precedent. Preserve sources, conflicting assertions and reasons for acting on them. Derive a current understanding for the question being asked. In software the desired outcome moves too. A discovery can change what we want to build.

## Direction

Rob [endorsed the purpose](../intent/conversation.md#u12), [learning from how the process performs](../intent/design-review.md#learning-how-to-reason), and [conditions that can start as a sentence](../intent/design-review.md#after-the-condition-design). The following is a working interpretation of those aims.

Imagine a design change that depends on an interface another engineer is still building. A useful answer would tell us what works today, which promise the other change could satisfy, which assumption might invalidate the plan and whether to ask for an amendment while it is cheap. If the PR disappears, check whether the team still owes the outcome. If the requirement changes, reconsider whether that work is still worth doing. After delivery, new evidence can reopen the question.

[Operator observability](observability.md) is also an [endorsed aim](../intent/design-review.md#operator-observability). As CommonBasis gains autonomy, the operator needs to inspect why a choice changed, follow evidence outside the proposed work and challenge the system’s account.

## What would travel between platforms?

**Working definition.** CommonBasis would give people and agents a shared interface for keeping a project's understanding of its current state, intended outcomes and remaining work consistent with the evidence. This is one interpretation of [Rob's direction](../intent/design-review.md#maintaining-an-evolving-understanding).

For a particular decision, maintaining correctness means keeping the conclusion within the bounds of its support. A participant should be able to recover the conclusion, the evidence and assumptions it relies on, and what has yet to be examined. Another participant should be able to challenge it, leave a narrower answer or an open question, and check whether a consequential correction reached the place where someone acts. A team could keep its existing stores and choose how to schedule and perform that work.

**A new question can change the answer even when no file has changed.** Suppose a system has ten available slots. The old version needs six and the new one needs six. Each fits on its own. Someone asks whether a rollback requires both versions to run at once. The earlier checks still hold. The transition is unverified until we know how much overlap the plan requires. If all twelve slots are needed together, the plan exceeds capacity.

The useful thing to carry forward might be the question about overlap and when to ask it again. A way to test that idea is to see whether a later agent recognizes when the answer needs revisiting and leaves unrelated work alone. How to choose which questions to retain is open.

Use the [maintenance practice](../maintenance-practice.md) to check which plans a change affects, with or without the CLI.

## Three responsibilities

[Rob's design direction](../intent/design-review.md#the-store-the-maintenance-engine-and-software-factories) distinguishes what the system does from [how a particular factory participates](#how-factories-could-participate). The same team may take on several responsibilities.

| Responsibility | What it contributes | Example from the [build 8 discussion](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) |
|---|---|---|
| Knowledge store | Preserve intent, observations, decisions, sources, scope and earlier readings so another session can reconstruct them. | Build 8 can read its own files. Can build 7 read a file saved by 8 after rollback? |
| Maintenance engine | Detect relevant changes, investigate dependencies and contradictions, update what is known and get consequences to the work that relies on it. | A new rollback requirement makes the unanswered question urgent for the rollout plan. The original test still stands. |
| Participating software factories | Design, execute and verify work through their own processes. Return evidence and decisions in the tools they already use. | A testing workflow runs the missing compatibility check. A separate rollout workflow revises its plan in response. |

The [CLI](../cli.md) can preserve and retrieve contributions. [Period 4](../../experiments/replay/reconciliation/README.md#what-happened-to-the-decision) used an explicitly dispatched maintainer. A continuously running engine that discovers these consequences is still a design goal.

## What a maintainer inherits

**Design proposal, 21 December 2026.** [Io asked](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20587994) how a later session could recover an idea that nobody has decided yet. The [maintenance responsibility](#three-responsibilities) and [learning from missed questions](../intent/design-review.md#learning-how-to-reason) are established directions. The following choices remain open.

Imagine adding a new source of code reviews. A previous integration read the review summary and missed a reply on a line of code. The old review and its conclusion have stayed put. **The proposed integration is the new evidence of potential reliance.** Someone starting from the integration should find that failure mode, check whether this source also separates replies and decide whether another query earns its cost. If the feed already includes every reply, copying the old procedure would waste effort.

- **Keep the reason for a check.** In the [maintenance trial](../../experiments/factory/ongoing/README.md), carry how to find the source, which changes are visible, an example of what could escape the check and the next thing to verify. A successful poll says little about missing sources. Search outside known links as well.
- **Could the procedure be replaced?** When changing source integrations or maintainer guidance, try handing off the coverage history, gaps and next check without the old runner. If maintainers keep rediscovering the same gaps, a shared default could help. If they keep bypassing it, a smaller example may suffice. No factory or default has been selected.
- **Can a reader find an open idea from the work?** Link the tradeoff from the affected guide. On a future change, start from the component alone. Can someone recover the rationale, name the evidence that would reverse it and recognize who can decide? Supplying the link in the assignment would only test interpretation.

For source lookup, keep the locator, observed revision and supporting passage distinguishable. [Two cases in #110](https://github.com/lossyrob/simplex/pull/110) show why. Two URLs can identify the same version, while a valid quote at an unchanged URL can omit a new obligation. How to represent these relationships is open.

## Asking a participating session

A source can change without anyone knowing who relies on it. A session can also start relying on an old claim without any source changing. Both can create a reason to investigate.

Suppose a rollout session has recorded “rollback covered” with no detail. First look for the basis in normal project artifacts and any assumptions the session has already shared. If the answer would change an imminent action, a maintainer could ask one narrow question.

> If we revert to build 7, do you expect it to open files written by build 8? Which check are you relying on?

“I assumed the round-trip test covered it” is evidence of a dependency. The test may only exercise build 8. Keep that result, flag the missing compatibility check for the affected plan and leave unrelated testing alone. If the session instead identifies an existing cross-version test, verify it before asking anyone to repeat work.

This is a candidate interaction. A directory might help locate a participant. Reachability alone grants no permission to ask or share. A transport such as Telex could carry a scoped question or warning. Preserve only the relevant answer, source, scope and time when authorized. A timeout leaves the dependency unknown. A reply can become stale, and a warning delivered does not establish that the plan changed.

An initial evaluation could use a local queue. Measure what the exchange added beyond ordinary sources, the cost of interruptions and whether the receiving workflow responded before the decision. [Research plan](../../experiments/README.md#next-round)

## How factories could participate

The [three responsibilities](#three-responsibilities) describe the system. A particular factory decides what to participate in. For example, a maintainer might [ask the factory about an assumption](#asking-a-participating-session) without taking over its work.

Rob [described three ways to use Simplex](../intent/design-review.md#one-project-and-many-software-factories). Here is how they might coexist during the same release. A test passed on build 7. The team is considering build 8.

| Participation | What one factory might do |
|---|---|
| Read the shared state | Find the passing result, the build it covers and the open question about build 8. Use that information in its own plan. |
| Help maintain the shared state | Use its own workflow to check what changed between builds. Contribute the evidence and explain which part of the earlier result still applies. Leave any disagreement visible. |
| Run the CommonBasis processor | Follow the outstanding obligation, arrange the remaining check through the chosen execution environment and reconcile the result with the release decision. |

**Proposed boundary.** The computational model specifies what a contribution means for the shared state. The processor decides when to apply those operations and how to pursue the remaining work within its authority. A late result for build 7 remains useful evidence about build 7. Closing the question for build 8 requires a reason that the evidence applies there. Factories could use different methods to establish that reason.

One test of portability would be whether another factory can continue from the result without adopting the first factory's scheduling, agent roles or private reasoning history. This is a design goal. Cross-platform operation has yet to be demonstrated.

The [Simplex v0 design](shared-project.md) follows a finding from an agent who knows no record ID to a reviewed correction another agent can reconstruct.

## Candidate design

| Responsibility | Possible representation | Open question |
|---|---|---|
| Preserve knowledge through ordinary work | Point to source versions in their existing systems. Keep findings, competing interpretations and decisions separately. Let a working agent leave a sentence. | Can later reviewers recover context when sources change or access differs? |
| Express a desired outcome | Relate intent to obligations, alternatives and [conditions](conditions.md). Add detail locally when it changes a decision. | Which parts of the intention or the population have we never considered? |
| Reason about one decision | Gather a view of relevant sources and exclusions. Translate only the useful part into constraints, checks or an investigation. Compare current and projected states. | How would we catch a missing premise or a bad translation? |
| Revise work geometry | Track the work needed to move from the current understanding toward an intended outcome, including alternate routes, dependencies and evidence still owed. | How do we notice a lost option when the answer stays open? |
| Design and challenge | Use spikes to compare possible futures. Try counterexamples against a claim, including interactions. Occasionally reconstruct from primary sources before seeing a prior verdict. | How much reasoning can we reuse before every investigation inherits the same blind spot? |
| Coordinate action | A processor could route changes, revisit affected questions and schedule parallel work. People and agents can supply interpretation. Operators direct the work, introduce missing context and own consequential tradeoffs. | When should a change interrupt someone, wait for review, or stay local? How can different teams choose their own agent topology? |
| Learn what helps | Keep the evidence for a practice and the cost of maintaining it. Narrow, retire or retest it when the evidence changes. | Which lessons travel across projects and which depend on local conditions? |

The [Work Geometry essay, v3.6](https://gist.github.com/lossyrob/55206059b259f30c236c318a3d9bfdd6/d6152be8d24690c1dffb3a56cb5791da486efe60) informs these questions. Its practical challenge is whether a fresh participant can tell what is wanted, what is supported, what is owed and who can decide. It calls for independent attempts to find failures, preserving the origin of judgments and measuring the human effort spent. Streamliner's [conceptual model](https://github.com/lossyrob/streamliner/blob/76a82e9cf21dc56296fe514645c99e024cfb8d2d/WORK-GEOMETRY-MODEL.md) is related work. Both are optional background. No orchestration architecture has been selected.

The [missing requirement study](omissions.md) proposes testing one way to challenge a release decision against ordinary review. The [README review](../iterations/05-readme-intent.md) proposes how to explain learning from such comparisons. Neither proposal establishes that the method helps.

## What exists

The repository has two standard-library Python experiments, source-linked notes and a project history in Git. In the [catalog example](../../experiments/catalog/) the checker tries every assignment of up to 14 Boolean variables compatible with the selected premises. It separates design promises from observations. Within that model the goal can follow, be ruled out, remain open, or face inconsistent premises. A separate replay searches combinations of supplied successful checks.

The [alignment trial](../../experiments/alignment/) looks for incoming observations sharing propositions under an exact scope, then tests their conditional effect. A reviewer supplied the mapping from five notes to signals and six README passages. The [root README](../../README.md) now includes the approved opening. Two catalog edits remain pending. The original trial still reproduces all three suggestions from its historical input.

In this checkout the [personal instance](project.md) maintains selected commitments. The [checkpoint](../../loop.py) checks local outputs, compares cited sources with reviewed versions and derives a [plan](../../NEXT.md) that preserves [existing waits](../../work.json). An agent selects and interprets evidence, considers missing connections and works within the delegated milestone. Rob owns direction and risk decisions and may [delegate review and merge](project.md#delegated-review) for a bounded outcome. There is no background processor. The [first 37 checkpoints](../iterations/03-local-loop.md) used a bounded queue. [Iteration 2](../iterations/02-relevance.md) examines how to find affected decisions and challenge their conditions.

[Crank 15](../iterations/09-commitment.md) connects one [recommendation](../../experiments/alignment/selection.md) to two separate checks and a proposed plan. It reads the checkout on demand. A saved assessment carries evidence and unresolved changes into a later run. Its suggestions stay separate from the operating queue. The author selected the obligation, sources and checks.
