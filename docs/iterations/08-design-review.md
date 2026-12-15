# What should Simplex do after fourteen cranks?

14 December 2026 · Design review between turns · [Current pause](../../NEXT.md) · Proposal for discussion

**Make one commitment survive a change of plan.** The personal instance can carry an investigation across sessions. The next milestone I would choose is a fresh session recovering what we still owe, explaining why the plan changed and proposing only the work still needed. Use the [original README goal](../intent/first-trial.md) to try it on Simplex itself.

## What the pause tells us

At the pause, 24 tasks had evidence, three were waiting and none could start. The [scheduler](../../loop.py) counts a task with an evidence link as complete. That is enough to tell us that the investigation ended. Its conclusion might be that an obligation is still unmet. Someone has to turn that conclusion into the next piece of work.

Two things happened here that make the distinction concrete.

- **New evidence, same recommendation.** The offline checks passed. The separate discussion check found [Rob's ruling on the evaluations](../../feedback/discussion-1.md#score-review). The scores stood, including a disputed run. Several current descriptions still called them provisional. I traced and corrected those descriptions by hand. The methods still earned the same scores, so there was no reason to repeat the evaluations or ask Rob again.
- **Same successful replay, broader intent.** The [earlier draft](../../experiments/alignment/edits.json) describes revisiting delivered work. Rob also wants Simplex to [learn which practices help](../intent/design-review.md#learning-how-to-reason). [Crank 8](05-readme-intent.md#what-the-replay-cannot-tell-us) found that the replay could stay green while missing that aim. The old draft is a valid historical example. A reader choosing wording today also needs the later recommendation. Neither draft has publication approval.

The first change retires a question. The second creates a reason to revisit a proposal. Both require an interpretation even when the saved output is unchanged.

There is a more dangerous case where nothing arrives. An obligation can sit in an old design while every ticket finishes. Following new events alone never reaches it. At a planning or release boundary, start from the intended outcome too. Look for a promised part with no work or proof attached. Say which sources were in reach so that an uncovered area stays visible.

## What earned its place

| Evidence | Design consequence |
|---|---|
| [Cranks 1–4](03-local-loop.md#turn-3) made challenges and pending work inspectable. In [nine constructed changes](../../experiments/alignment/passages.md#method), a shared check let three unsupported suggestions through. Whole-file checks caught those and also flagged two harmless changes. | Check each promise on its own terms. A changed source gives an agent a reason to inspect it. A human need only see a consequential unresolved choice. |
| [Cranks 5–9](../../experiments/alignment/coverage.md) distinguished a failure omitted from a report from a related program left untested under the failing condition. A [build change](../../experiments/alignment/reuse.md) made some prior results unusable. | Keep the original result and ask what it still covers. [Follow the failure](../design/agent-protocol.md#follow-a-failure) beyond known links and say where coverage ends. |
| [Cranks 10–12](../../experiments/alignment/resume.md) let a fresh reviewer resolve seven of eight requests. One missing passage left two judgments open. [Two rounds cost more input overall](../../experiments/alignment/reading.md) in this small example. | Preserve the exact unanswered question across an interruption. Keep a fresh review simple when the evidence is already available. |
| [Cranks 13–14](07-history.md) found no advantage for topic links in [four small simulations](../../experiments/alignment/implementation.md). The candidate historical report supplied the diagnosis. | Retain ordinary search. We still lack a fair test on dispersed history. Avoid manufacturing one by hiding ordinary evidence. |

**The strongest result for work geometry** came from [holding code fixed](../../experiments/alignment/withdrawal.md). With a proposed change withdrawn, three hypothetical owner decisions implied three different plans. Replace the change now, carry the obligation forward without a date, or use existing evidence for a revised goal. A closed pull request cannot choose among them. Even when a [question stays open](../design/reconsideration.md#keep-three-things-distinct), one way to resolve it can disappear.

## What the two environments teach each other

Keep both. Personal Simplex can test a mechanism cheaply and inspect exactly where it fails. The work-side evaluations expose what realistic selection, handoff and judgment cost. The [reviewed results](06-release-reviews.md) give no detection advantage to listing requirements first. In the release replay each method earned two full hits in eight opportunities involving two blockers. Both first caught one after an audit named it. Deriving requirements found more side issues and took 278 extra tool calls. The value depends on whether the goal is broad auditing or a release decision.

In the follow-up, one reviewer had both sides of a contradiction available and missed its consequence. For that reviewer, fetching the two passages again would duplicate work. The other reviewer saw neither. Those failures warrant different investigations. None of these reviews measured a working agent changing course in time because of persistent project knowledge.

## The design choice

**Give the commitment a longer life than its tasks.** Start with a sentence that says what someone is relying on and where that came from. When evidence changes, have the investigating agent recover the relevant sources and answer three questions.

1. What still has to be true for this target, and who can change it?
2. What remains supported, what is disputed or unknown, and which possible routes still work?
3. Which action should start, stop, change or wait as a result? What would settle it?

The [current graph](../design/knowledge-model.md) is spread across source references, hand-written relationships and Git history. Keep the references and the reasoning that changed an action. The contributor can still leave [one ordinary finding](../design/agent-protocol.md#leave-a-note). Use a small formal check where the relationship is precise, such as requiring two observations from the same run. An agent must still challenge the choice of sources and look beyond the links. The operator owns a change of goal, an accepted risk or a consequential ambiguity. No new data format, service or reporting duty is implied.

**Where design enters.** If the demonstration disappears, we could restore it, find a different demonstration or narrow the wording. If the outcome itself was promised, a wording change alone leaves work outstanding. If only the accuracy of the description was promised, a small edit might finish the job. Ask the owner only if the records cannot settle which promise applies and the choice changes the work.

**Where autonomy enters.** The [larger block](03-local-loop.md#was-an-earlier-checkpoint-needed) needed no mid-block intervention. Earlier [forecasts](04-cadence.md#what-would-have-run-sooner) shifted after new evidence. Group independent, reversible work when useful. Preserve intake before dependent work. The limiting factor at this pause is deciding what to pursue, so I would leave scheduling alone.

## Proposed next step

**One bounded trial on the personal checkout.** Ask what we can responsibly tell a reader today about how Simplex selects evidence. Start with the current checkout and ordinary records. Produce one current recommendation alongside the preserved historical example. Show which work a changed source would add or remove from the plan, including the reason to leave a supported claim alone. Keep the plan separate from the real queue and leave the README, checker and publication decisions untouched.

The new test is whether the **next session** can act correctly from the result. Can it tell that losing the historical citation calls for checking that account, while losing the live demonstration calls for new proof before claiming current behavior? Can it avoid repeating settled work after an unrelated edit or a repeated notice? Record missed actions, needless repeats, setup, reading and requests to Rob. The earlier examples are known, so use them to check behavior only. Reserve claims about discovery for a future unprompted change.

**When to stop investing.** Compare with ordinary repository search and a short decision note. If that gives the same justified next action at lower total effort, keep the note. If the right evidence reliably arrives but the action is wrong, prioritize the [reasoning comparison](../design/connections.md) before adding an index. If the missing element is an owner decision, bring back that choice with its consequences.

I would leave the larger [blind study](../design/omissions.md) deferred. The [separate README checks](../../experiments/alignment/passages.md#what-a-reader-is-being-promised) look worth trying alongside the current behavior. Adopting them remains a separate choice. No next crank has been scheduled.
