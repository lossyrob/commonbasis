# What changed in the first design review

## The store, the maintenance engine and software factories

20 December 2026 UTC · Rob's design discussion after [period 4](../../experiments/factory/periods/04.md#project-decision)

> the knowledge store and the maintenance engine are both very valuable.

**Agreed direction.** Simplex needs a durable knowledge store and a process that actively maintains the project's understanding. The maintenance engine watches for changes in ordinary sources, works out what they mean for other plans and assumptions, and helps the affected people and agents respond in time. Participating software factories choose their own tools, workflow and execution environment. One can benefit through an updated issue without running Simplex itself.

**Why latency matters.** An agent can read the right issue and still miss a consequence for another component. Rob wants to know how long it takes to detect a change, understand its implications and reach dependent work. A useful test is whether the owner can still act before the decision becomes costly to reverse. Which sources can be watched, what gets priority and what it costs at scale remain open.

**Earlier agreement.** The [December 14 discussion](#one-project-and-many-software-factories) and [Discussion #3](https://github.com/lossyrob/simplex/discussions/3) describe ways a factory can participate. These three responsibilities explain what needs to happen across the project. They can be implemented together or separately. A factory that only reads may still rely on somebody else doing the maintenance.

> I think having the maintenance be able to ask questions of participating sessions could be powerful.

**Proposal to explore.** An agent may volunteer what it relies on. A maintainer might also [ask a participating session](../design/overview.md#asking-a-participating-session) about a dependency missing from the record. A reply can reveal the basis of a plan. Authority to change intent or accept risk stays with the responsible person. The transport, participation rules and any standing permission to contact sessions remain undecided.

## When a finding changes someone else's plan

19 December 2026 · Rob's review of [the handoff in period 3](../../experiments/replay/returning/README.md#who-had-the-connection)

> Or is that some reconciliation piece that would be part of the maintenance loop, some Simplex that would have the responsibility to do that.

> OK, I think this is a good insight and hopefully we can capture it in the intention side of Simplex for this project itself.

**Direction.** Rob agreed to pursue reconciliation as part of [maintaining an evolving understanding](#maintaining-an-evolving-understanding). When new evidence calls an earlier assumption into question, help the people relying on it decide what to change while preserving the original intent. An engineer can finish a sound review of one change while someone else's plan still rests on that assumption.

**What this means here.** We wanted to compare releases using the same historical inputs. The [test still passed](../../experiments/replay/returning/records/acceptance.txt) when someone changed a recorded source path and its matching lookup key together. The file contents stayed the same. We kept the requirement and [strengthened the check](../../experiments/replay/returning/records/qualification.txt). In period 3 we never observed a new planning owner decide whether the earlier comparison was still usable.

**Approach to test.** Let a contributor leave a finding and its source. A maintenance pass looks for affected plans, checks what the next person can actually open and carries any remaining question to the owner. A pending PR can be evidence about its own revision. If only the author can open a file, the report remains a lead until someone recovers the evidence or checks the claim independently. The owner can repair the work, explain why the plan holds or seek a decision about changing the goal or accepting risk.

**Still open.** Who performs that pass, what triggers it and how much to automate are design questions. This agreement authorizes no new publication, change of scope or standing assignment.

**Later evidence, December 20.** In [period 4](../../experiments/factory/periods/04.md#project-decision) both owners verified which checks to keep. One owner answered in the plan and issue while [the shared project still requested a decision](../../experiments/replay/reconciliation/README.md#what-happened-to-the-decision). A maintainer found the answer while checking the next proposal.

## Progressive resolution

19 December 2026 · Rob's discussion of project memory during the Simplex v0 design

> Sometimes the intention is high-level and unspecific but that still deserves to be part of the system.

> I agree with the point that the relationships between components are themselves a sort of entity under study that can have levels of resolution

**What to preserve.** Rob extended the [earlier principle for conditions](#after-the-condition-design) to intent, the current system, work geometry and the connections between them. A future wave can have an important outcome without a task breakdown. Earlier work may change what makes sense to do next. If a choice today could rule out that outcome, investigate just enough to understand the constraint now.

**Prior work.** Rob sees no fixed boundary with Streamliner. Simplex can absorb useful ideas from it, including how work is shaped in waves and how the combined result is checked against intent. Whether Streamliner is eventually retired or some responsibilities live in a separate software factory remains open.

**Still open.** Keep the [relationship example and alternatives](../design/conditions.md#when-a-relationship-needs-its-own-history) available when choosing how to represent links or navigate levels of detail. This discussion did not select a hierarchy, an edge or node representation, or a v0 implementation task.

## Building the factory through a product fork

18 December 2026 · Rob's direction after discussing historical replay and reviewing the private fork proposal

> If we restrict it too much, it’s not as capable and we’re evaluating weaker implementers

**Direction.** Rob agreed to start with real engineering work on a local Kafka product fork, keep ordinary research available and grow the factory as the work exposes limitations. Start with handoffs, introduce upstream movement between sessions, then introduce overlap where timing matters. Keep internal product decisions separate from public Kafka. The [first exercise](../../experiments/replay/kafka/fork/README.md) proposes how to stage that work. The product contract, Rust boundary, trial sizes, long-running infrastructure and release decisions remain open.

## Models in maintenance studies

17 December 2026 · Rob's direction after [the historical corrections](../iterations/59-what-tests-distinguish.md)

> I'd like to be able to orchestrate with the strongest models and do implementation work with weaker models that can still ask these kinds of questions.

**Research direction.** Rob chose GPT-6.2 Sol at medium effort for the agents under evaluation and asked to track model and reasoning effort. Record the role, model, effort and how we know them alongside new experimental results. Separate worker settings from coordination and judgment. Check promising approaches with stronger workers for regressions. A source access budget measures only part of the cost.

The [first comparison](../iterations/60-sol-workers.md) tests whether this division of work is useful. It leaves the choice of runtime and delegation policy open.

## Behavioral reasoning

17 December 2026 · Rob's response to the assessment of [Discussion #52](https://github.com/lossyrob/simplex/discussions/52)

> Let's make behavioral reasoning a first-class research objective for Simplex.

**Research question.** Can a worker use project evidence to work out what must happen, find a sequence of events that breaks that expectation and identify what would settle the question, even when nobody supplied the missing question? As the implementation changes, the reason for a warning can expire while the outcome still matters.

**Open choice.** The [first comparison](../iterations/58-behavioral-reasoning.md) asks how much of this reasoning should survive a handoff. Search and reasoning on demand remain candidates. Choosing a persistent representation, changing a release check and accepting a risk each need their own evidence and authority.

## Work in existing trackers

14 December 2026 · After Rob merged [PR #5](https://github.com/lossyrob/simplex/pull/5)

> It's still a view of the reality of the project and we just effectively update the issues and make sure that they represent reality (because we have the sort of Simplex system to let us connect the dots and know when things need to be aligned, if that makes sense).

**Target.** Keep planning and obligations in the places a project already uses. A person or software factory that never runs Simplex should be able to pick up the work there, contribute evidence and see an accurate account of what remains. Start with GitHub Issues in this repository. Other repositories may use different trackers.

The [manual handoff](../design/project.md#working-through-an-issue) is a proposal for testing that direction. The target sets no delivery date or requirement to migrate existing records.

## Directing development

14 December 2026 · After the first 37 checkpoints, in the founding session

> I agree. Let's make that shift and go ahead with the first milestone. Start using Simplex to direct its own development and pause when there's something meaningful for me to review or a decision you need from me.

**Direction.** Maintain project understanding across sessions. Let it influence what to pursue, reconsider or retire. Work within the delegated objective, record why the plan changed and stop at a meaningful review, consequential decision or boundary. Numbered turns remain in history. This first implementation and its priorities are the coordinating agent’s interpretation.

**Collaboration.** Rob asked to continue using Discussion #1 for ideas and to share meaningful design updates there. The initial arrangement reserved approval and merge to Rob. The [information boundary](../iterations/02-relevance.md#what-rob-authorized) still applies.

After merging [the baseline](https://github.com/lossyrob/simplex/pull/4), Rob specified `main` as the base for future PRs and requested non-draft PRs when ready for him to merge.

**15 December 2026.** The first limited delegation ended after a reviewer found a blocking bug in [#12](https://github.com/lossyrob/simplex/pull/12). Rob then endorsed delegating a bounded milestone, including independent review, correction, re-review and merge of routine reversible changes. Bring changes to intent, authority, accepted risk and unresolved reviewer disagreements to Rob. The [procedure](../design/project.md#delegated-review) describes how to use a current delegation. This record grants no standing permission.

## One project and many software factories

14 December 2026 · After Crank 19 · Rob's response to [the two definitions](#how-the-two-definitions-fit)

> I agree that there's a sort of necessary link of the shared representation, but also a computation model for operating on that knowledge, and that the variance of implementation.

**Endorsed direction.** Rob wants developers to be free to experiment with different ways of running a software factory while sharing an understanding of the same project. He described three ways to participate. A factory can read project knowledge. It can also participate in the computations that maintain that knowledge. Or it can use the Simplex processor in its own execution environment to run the factory.

**Personal direction.** Rob intends to pursue the third use himself while developing the shared representation and computational model for the first two. The ambition is for different factories to collaborate on the same project. The particular operations, storage, scheduling and rules for resolving disagreement remain open. No team adoption, implementation or further crank was authorized by this discussion.

The [worked example](../design/overview.md#how-factories-could-participate) is the coordinating agent's interpretation.

## How the two definitions fit

14 December 2026 · Discussion alongside [Crank 19](../iterations/13-preview.md) · An open question from Rob

Rob asked how the [portable interface](../design/overview.md#what-would-travel-between-platforms) fits with the [founding purpose](conversation.md#u12), and whether one should supersede the other.

**Proposed synthesis.** Keep the founding purpose as the test of the whole system. Use the interface to define what must survive a change of tools or participants. Someone should be able to recover the intended outcome, compare designs, challenge the evidence, revise the work still owed and return the result of acting on it. The team chooses how to execute the work. A later participant can still tell whether an obligation was met, changed, deferred by its owner or left open.

**Where they compete.** Making one processor responsible for every step would tie the method to a particular way of organizing work. Limiting the interface to keeping records consistent could leave a well-documented problem without a path to resolution. The personal instance can exercise the whole loop while other workflows use the same meaning for an open obligation and for evidence that settles it.

**A practical test.** If an editor changes “assuming B passes” to “B passed,” keeping that stronger claim requires evidence of an actual run even if every task in the old plan is closed. If only the wording changes, existing support may suffice. [The preview](../iterations/13-preview.md#what-the-reader-actually-receives) shows why matching text alone cannot settle either case. [Rob's subsequent response](#one-project-and-many-software-factories) endorses the broad relationship between representation, computation and varied implementations. No definition has been retired.

## Maintaining an evolving understanding

14 December 2026 · After Crank 18 · Rob's response to the [discussion of discovery and maintenance](../../feedback/discussion-1.md#discovery-and-maintenance)

> the ability to maintain the correctness of an evolving understanding is a first-class capability of Simplex.

**Endorsed direction.** This applies to how a project is understood as it evolves, including the work of looking for inconsistencies. Rob described repeatedly uncovering issues by asking agents to examine a different part of a project or to validate a design from a new perspective. Directing attention to a previously neglected question can itself be valuable.

> I would want it to be sort of the interface into maintaining those stores that works with many different agent platforms, approaches, and software factories, etc.

**Preferred boundary.** This sharpens the [earlier portability aim](conversation.md#u03). Rob wants Simplex to define what it means for different participants to maintain that understanding. The choice of storage, workflows and agent platforms remains open. The [working definition](../design/overview.md#what-would-travel-between-platforms) is a proposal. The discussion did not select an implementation or authorize another crank.

## After fourteen cranks

14 December 2026 · [Broader design review](../iterations/08-design-review.md) · [Crank 15](../iterations/03-local-loop.md#turn-15)

> I agree that the direction shift to build the first integrated operating instance is a good shift.

**Endorsed direction.** Rob authorized the first bounded local trial. Carry a commitment through changes to evidence and recover the work it calls for across sessions. The recommendation, implementation and proposed use on the work side remain open to review. Rob asked us to consider whether the work-side purpose should also change. No new work-side assignment or authority to publish follows.

## Founding review

13 December 2026 · Simplex founding conversation, after [U12](conversation.md#u12).
The quotations below are excerpts from Rob's messages in order. The summaries and proposed tests are the coordinating agent's reading. The [initial assessment](README.md) and [first trial](first-trial.md) remain available.

## Review and direction

> I agree. Good to pause here and do a design review.

> I would rather just have sort of a consolidated approach to interacting with the system.

Both design sessions found gaps and finished without a blocking decision. The coordinator incorporated changes before bringing the proposals back for discussion. That deprived Rob of a chance to shape the work even though the agents had enough information to continue.

**Working agreement for Simplex.** Use the founding conversation for review. Rob can go directly to a specialist for focused discussion. Pause between proposing a direction and implementing it. Keep coordination light. Which agents participate, how they communicate and who owns changes to scope remain design questions.

## Work in flight

> How does my work account for the other open work and not break because it didn't consider the incoming change?

> If there was a design change that we would need from that, we could influence that by making a review before it went into main.

**Problem to solve.** A useful answer may need to say both what a particular revision supports and what to coordinate now. A team can commit to a capability while the proposed interface is still negotiable. An open PR alone tells us little about that commitment. The [README example](../../experiments/alignment/targets.md) gives us a way to test this distinction.

## Constructing an answer

> the knowledge base should be references to those and not contain all that context.

> There could be different hydrations of a formalization of the project from different perspectives that get compiled, and that's all based on the conceptual knowledge.

**Preference and hypothesis.** Keep sources where they are. Try assembling a view for a specific question from references, scoped findings and the assumptions needed for this decision. A reviewer should be able to challenge which sources we chose and how we translated them. Representation, retention when sources change and choice of solver remain open.

## Independent challenge

> If we're using a cache, they're all telling themselves the same story, which can be a problem of its own.

**Concern.** Repeated investigations cost time. Repeated interpretations can hide the same omission. One experiment could give an investigator source locations without the prior verdict, then compare conclusions. Record what the reviewers shared. [Discussion 12](https://github.com/lossyrob/work-notes/discussions/12) describes reviewers inheriting the same premise about deployment order. Its proposed remedies remain candidates.

## Learning how to reason

The coordinator asked whether ways of reasoning about a project should themselves be open to revision in light of evidence. Rob's reply included this passage.

> evolve the way that the processes happen based on what it learns, what's effective. I agree with that as a direction.

**Endorsed direction.** Let experience improve the process across uses within a project or team and, where warranted, across projects. The next question is how to tell whether a practice helped. No particular rule, automatic adoption mechanism or transfer between projects has been approved.

**Effect on the README.** Reopen the [purpose question](../../experiments/alignment/claims.json) for editorial review. The draft covers learning about the work. This exchange adds learning about the method. One possible addition under Working principles is “Keep track of which questions exposed a gap, what they cost to ask and when to ask them again.” The [original five contributions](../../experiments/alignment/contributions.ndjson) remain a historical sample. Its replay cannot pick up this finding from prose alone. This review leaves the wording open.

## Prior work

Rob supplied [Work Geometry v3.6](https://gist.github.com/lossyrob/55206059b259f30c236c318a3d9bfdd6/d6152be8d24690c1dffb3a56cb5791da486efe60). It is an argument with predictions to test. Three applications to the [proposed next iteration](../iterations/01-pending-work.md) are especially useful.

- **§§2, 5–6.** Can someone new recover the intended outcome and what is owed? Try to defeat the claim at the boundary where pending work meets integrated work.
- **§§7, 10–11.** Give Rob the choices that lead to different futures. Keep mechanical observations, reviewer interpretations and decisions distinguishable.
- **§13.** Compare against a competent ordinary review. Count rework and the attention spent maintaining the process. Drop a practice if the simpler approach works as well for less effort.

## Direction for iteration 1

The coordinator proposed starting with pending changes and projected states, using the README to learn how different futures could inform design choices. Rob agreed to start.

> I agree with that direction. Let's execute.

This selects [the exploration](../iterations/01-pending-work.md#exploration-review). The representation, evaluation of the practice and authority to publish remain separate questions.

## Resolution of conditions

The coordinator recommended exploring durable conditions of satisfaction, starting in prose and adding detail where needed. Rob supported that direction and raised a question about cost and resolution.

> What's the resolution of those conditions? Is that something that can also be on a spectrum and increase in resolution for some set of the system or of the graph?

> But not everything needs to be encoded in order for the system to work, so I agree: an exploration there is a good next step.

The [design proposal](../design/conditions.md) explores local refinement under partial coverage.

## After the condition design

The coordinator proposed keeping a condition as a durable sentence that others can reference. Dependencies, formalization, decomposition and verification could be added independently when useful. Rob endorsed that principle.

> I agree with that design principle. I think that generally fits with the approach of increasing resolution over time and system flexibility, making it start simple, and complexity happens through necessity and through usefulness.

**Endorsed principle.** A condition can be useful in prose. More structure should earn its upkeep. Rob authorized the [paired comparison](../../experiments/alignment/paired/) and asked for a way for fresh agent systems to critique the design. The results and the coordinator's recommendation about indexing are separate from the principle.

## Review across environments

Rob plans to use sessions with prior experience of the motivating work.

> It should just be able to look at the work of the repository. It should be able to gather what it needs to know from the repository

The [repository map](../../REVIEW.md) points to the working sources. A reviewer may bring observations from another environment. The [feedback guidance](../../feedback/README.md) asks the collector to preserve that distinction so a missing explanation here can itself become a finding.

## Operator observability

13 December 2026, after Crank 4. Rob described the need in the founding session.

> Give myself a little bit of a way to explore this system as it evolves so that I can, following my own intuition, poke around at things and gain understanding.

The proposal paired increasing autonomy with the operator's ability to inspect and challenge it. It included an overview, exploration beyond the system's priorities and a history of how understanding changed. Rob endorsed the direction in his next message.

> Agreed with everything. Let's incorporate observability into the intended system and start iterating on it

**Endorsed direction.** An operator should be able to follow a change from source through interpretation to the work it affects, recover earlier assessments and identify gaps in the system's own account. Make both the project and the actions of Simplex observable. Use that visibility to judge whether to extend autonomy. The [first read-only view](../design/observability.md) is an implementation trial. This direction grants no additional authority to dispatch, publish or accept risk.

## Attention after time away

After using the operator view, Rob described two failures. The recommendation about the README assumed he remembered the experiment. The evaluation scores appeared to require endorsement without explaining what he could challenge.

> Operator attention is a scarce resource. I want to make sure to spend it wisely and I only want to go deep and get the context so that I can understand and decide when my decisions really matter.

**Direction.** Assume a returning operator has lost the context. Explain why the issue matters, where judgment has leverage and how to explore independently. Technical terms can stay in the supporting work. The [attention categories](../design/observability.md#returning-after-time-away) are a trial interpretation of this feedback.

## Three loops

14 December 2026 · Rob endorsed this way of thinking about Simplex when approving Cranks 30–32.

- **Project work.** What needs to change to deliver the intent?
- **Knowledge maintenance.** As the world changes, which conclusions still hold and what evidence needs another look?
- **Model evolution.** When the questions or checks themselves miss something important, how should they change?

Keep the evidence for an earlier answer available while reconsidering today's obligation, what would satisfy it and what to do next. The [README trial](../iterations/24-protections.md) explores how these concerns interact. The distinction is a design direction. Decisions about wording, authority and changing the live checks remain separate.
