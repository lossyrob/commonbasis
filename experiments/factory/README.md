# Simplex research factory · v1

[Research guide](../README.md) · [Project intent](../../docs/intent/design-review.md#one-project-and-many-software-factories) · [Pilot evidence](../replay/direction/README.md#what-we-chose-to-stop) · [Research discussion](https://github.com/lossyrob/simplex/discussions/40)

**What should we do next to help people and agents coordinate as their project changes?** The personal research factory uses Simplex to choose and check its own work. This is its first operating design. The coordinating agent (the Driver) runs it during a [delegated period](../../docs/intent/design-review.md#directing-development). It places no requirements on the Rust CLI team or on other factories.

Four independent reviews redirected the [pilot](https://github.com/lossyrob/simplex/issues/84). Yet we chose the warning, identified the owner and delivered the assignment in the [scheduler study](../replay/historical/operator/repair/README.md). Both maintainers repaired their copies. We learned about repair and left discovery and delivery untested.

**What v1 should change.** Before the Driver commits effort, a reviewer who hasn't seen the queue challenges the question itself. At the end, check whether that challenge changed a consequential choice and what it cost.

[Period 14 · What should wait for a branch update?](periods/14.md) · [Period 13 · What does a passing check still prove?](periods/13.md) · [Period 12 · When does review come too late?](periods/12.md) · [Period 11 · When a decision changes](periods/11.md) · [Period 10 · When to interrupt](periods/10.md) · [Period 9 · Did the intervention change the work?](periods/09.md) · [Period 8 · Who still has to change their plan?](periods/08.md) · [Period 7 · Which check would change the decision?](periods/07.md) · [Period 6 · Unfinished work](periods/06.md) · [Period 5 · Changing clients](periods/05.md) · [Maintenance experiment](maintenance.md) · [Period 4 · The owner decision](periods/04.md) · [Period 3 · Returning to a decision](periods/03.md) · [Period 2 · Later evidence](periods/02.md) · [Period 1 · First review](periods/01.md) · [A change across owners](coordination.md)

## Who decides and who checks

```mermaid
flowchart TD
    O[Rob] <-->|Scope and risk| D[Driver]
    S[(Intent and evidence)] --> A[Direction reviewer]
    S <-->|Read and update| D
    A -->|Independent priority| D
    D -->|Assignment| W[Design, build or evaluate]
    W --> V[Independent verifier]
    V -->|Findings| D
    D <-->|Process review| F[Factory reviewer]
    S --> F
```

Assign these roles as needed. Keep one contact for Rob and let workers choose how to do their jobs.

- **Rob** owns intent, authorization and accepted risk. The **Driver** owns selection, dispatch, synthesis and the decision to change course within those bounds. Bring Rob a specific choice, consequences and recommendation when judgment is needed.
- **Direction review** covers alignment and alternatives in two passes. One fresh reviewer can do both in order. **Verification** uses someone independent of the work being checked. Keep experimental subjects separate from authors and graders.
- **Factory review** uses a fresh reader to examine the Driver's choices and the reviews themselves. If independent review is unavailable or the reviewer saw the proposed answer early, record that limitation.

## Run a period

### 1. Start from the outcome before ranking the queue

Confirm the authorized objective, time or effort budget, allowed sources, concurrency and stop conditions. Reserve time for verification and review. Use [Rob's design challenges](../../docs/intent/coordination.md#design-challenges-to-test) to identify the failure at stake. Give the independent reviewer the problem and primary sources before the proposed solution. The Driver follows the [research checklist](../README.md#one-local-turn) and records a provisional choice while a fresh reviewer works independently.

**First pass.** Give the reviewer the operator's intent and access to primary evidence, including open changes and ordinary work artifacts. Withhold the Driver's shortlist, rankings and proposed next assignment. Let the reviewer look beyond the supplied links. In this repo, [source references](../../docs/design/project.md#start-from-a-question) can help. The sources themselves may still reveal the plan.

> Where is the largest gap between what the project needs to coordinate and what it can do today? Which decision is exposed? What would you do first, even if it means leaving research to build or use something?

**Second pass.** Save the independent answer before revealing the [plan](../../NEXT.md), live issue and candidate queue. Compare the answers. Consider an option outside the queue. The Driver records the choice, the strongest displaced alternative, material dissent and what could reverse the choice. Replacing the entire queue is allowed within the delegation.

### 2. Dispatch only work that could change a decision

Compare three uses of time. Investigate a design, build or use a capability, or develop an evaluation. There is no quota for any of them. For each lead the Driver should be able to answer five questions.

1. Which capability and whose consequential decision does it serve?
2. Which plausible results would lead us to act differently?
3. Could the study succeed if that capability were absent? Identify what the coordinator or evaluation supplies.
4. What other work would this displace?
5. Would building or using the capability directly teach us more?

**Example.** Another repair with a supplied warning could help choose a repair strategy. For a discovery question, look for overlapping proposals where the second owner has yet to encounter the finding. Preserve ordinary issue traffic and pending changes. Check whether the owner acts before the decision and whether an unaffected peer can keep working.

Keep a working queue with the owner, next check and reason to revisit each lead. The pilot allowed three concurrent investigations over four hours. Each period needs its own bounds. Give workers the task, evidence access and boundaries. A [friction note](../../docs/design/agent-protocol.md#leave-a-note) can be one sentence and a source.

#### Before repeating an investigation

In [period 1](periods/01.md#factory-assessment), two station settings called for different precautions. A second reader for each setting confirmed the first decision. We still had no evidence about who would discover the problem without an assignment.

**v1.1 experiment.** The Driver asks this question before assigning another investigator to the same work.

> What plausible disagreement between these investigators would change our decision?

If the answers would lead to the same action, redirect the effort to an unresolved assumption, a different approach or another priority. Preserve independent verification, planned replication and studies that measure variability.

At the [retrospective](#factory-recommendation), trace one repeat we considered and what we did with that time. Count repeats avoided and check time to a verified action, needless holds and missed disagreements. Revert if the change hides a consequential difference or adds delay without exposing a decision at risk.

[Period 2](periods/02.md#did-the-dispatch-question-earn-its-place) and [period 3](periods/03.md#did-the-dispatch-question-help) each redirected a repeat. Time saved and missed disagreements are unknown. The second exercise reached the engineers twice. We did not see the dependent planner take over.

[Period 4](periods/04.md#did-the-dispatch-question-help) reserved the first takeover for a dependent planning owner. Both owners acted in time. The contributors had already named the connection, and the original author had proposed the action. We saw verification and a stale question. We could not tell whether either owner changed course.

**Trial proposed for period 5.** Keep the dependent owner. Before qualifying evidence arrives, save the action that owner is already planning, with a dated issue, review or other ordinary source if possible. An earlier author's proposal alone leaves the owner's baseline unknown. Avoid asking a leading question to get it. Follow the answer to the next session. Preserve independent verification. Compare with the [prediction and costs](periods/04.md#factory-recommendation) at close.

[Period 5](periods/05.md#limits-and-factory-recommendation) captured two intended actions before the operators read the latest advice and verified what both actually ran. The Driver still supplied the route to the records. The [maintenance procedure](maintenance.md) remains experimental.

### 3. Verify, replenish and reconsider

Check the work against the original decision, a plausible failure and an unaffected case. Distinguish a delivered message, a changed plan and verified behavior. Check other consumers of a failure. Preserve unknowns and unsuccessful attempts. Follow the [model recording guidance](../../docs/intent/design-review.md#models-in-maintenance-studies) for comparisons and the [review procedure](../../docs/design/project.md#delegated-review) for delegated merges.

As findings arrive, check which other decisions they affect, including work outside the recorded links. When action changes, update the affected issue and [project assessment](../../docs/design/project.md). Run `python3 -B loop.py --plan` and check that a fresh worker would get the revised assignment. Keep pending work distinct from merged behavior. Retire, reopen or replace leads. Bundle evidence with the outcome and leave routine dispatches local.

During sustained work, repeat the two-pass direction review every **45–60 minutes**. Reconsider a branch after **two successive follow-ups** before assigning a third. Review earlier if results keep implying the same action, an implementation becomes available, the objective changes or the evaluator supplied a missing step. Compare continuing with stopping. Don't wait for a timer when a decision is exposed.

### 4. Close with two assessments

Stop when the outcome is reached, time or useful work runs out, or the next step needs Rob's judgment or authority. Put both assessments in one period report linked from the existing issue or [research discussion](https://github.com/lossyrob/simplex/discussions/40).

**Project.** Which decision or capability changed? Cite the before and after, what remains uncertain, and the next opportunity with its reopening condition. Preserve promising evaluation cases with dated sources, what each participant could know, a deadline, a verified outcome and a control.

**Factory.** Give the fresh reader the initial choices, actual assignments, review interventions, friction and outcomes. Ask where the factory narrowed the question, supplied missing coordination, repeated work or needed Rob to correct course. Include one choice the reviewers failed to challenge if the evidence supports it.

#### Factory recommendation

End every factory assessment with one recommendation. Ask the fresh reviewer to compare any previous trial with its prediction. If the trial never applied, say so. The Driver records the recommendation and any dissent in the existing report.

- **Retain** the current design. Cite what worked or why the evidence is insufficient to change it.
- **Experiment** with one specific change. Name the expected benefit, when to assess it and what would make us revert it.
- **Adopt** a tested change. Cite the observed benefit, cost and limits that justify keeping it.

## Learn across periods

Use existing timestamps and artifacts where possible. Record missing measurements as unknown. Avoid a separate commit per event.

| Signal | Evidence to retain |
| --- | --- |
| Responsiveness | Time from available evidence to a revised dependent plan. Keep unresolved decisions visible. |
| Reuse | Repeated investigations and repeats avoided, with the earlier source. Distinguish intentional independent checks. |
| Influence | Decisions changed by research, independent review or operator intervention. Compare the proposed action with what actually happened. |
| Coordination and cost | Manual connections the Driver supplied, unnecessary interruptions, human minutes, agent usage and maintenance effort. |

Use these to diagnose a decision. A high count of redirected assignments could mean poor initial choices. For a future comparison, measure timely verified actions and unnecessary holds with ordinary tools and with Simplex added, including upkeep on both sides.

**A check on v1 itself.** Trace one tempting follow-up from the Driver's provisional choice to the actual assignment. Which assumption did the first pass surface that was missing from the original reasoning? Did it change the work? Record a null result too. If reviews repeatedly add delay without changing the reasoning, try a cheaper check.

**Evolve this guide through review.** Keep the version and Git revision with the period report. When a change is warranted, propose a focused edit here with the motivating case, expected effect and what would make us revert it. Increment the version for an adopted operating change. Revisit that prediction after the next applicable period. Earlier reports retain their original basis. A recommendation grants no new authority.
