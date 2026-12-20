# Simplex research and experiments

[Current research plan](../NEXT.md) · [Why the direction changed](../docs/iterations/84-coordination.md) · [Past studies](../REVIEW.md) · [Research discussion](https://github.com/lossyrob/simplex/discussions/40)

This guide is for the research effort. Rust CLI development has its own [design and delivery plan](../docs/design/shared-project.md#first-build-and-handback).

## Next round

[Period 4](factory/periods/04.md) reached the planning owners. Both made the same decision on time. One answered in the plan and issue while Simplex [still asked for an answer](replay/reconciliation/README.md#what-happened-to-the-decision). A maintainer happened to return for a different proposal. The [design question](../docs/intent/design-review.md#when-a-finding-changes-someone-elses-plan) remains open.

**What we want to learn.** Can the [maintenance engine](../docs/design/overview.md#three-responsibilities) recognize that a change matters to another plan and reach it in time, even if that team never opens Simplex? The store preserves the answer once it arrives. Someone still has to discover the connection.

**Watch for harmful guidance.** Preserve what the owner intended before consulting shared knowledge. At the deadline, compare the advice, the sources available at that time and what the owner actually did. If an answer would steer work wrong, keep the original reading, challenge the affected conclusion and follow any correction to the people relying on it. Record who intervened. Do not let a preventable mistake proceed to score a test.

[If an owner drops a check](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20557903), ask what failure it could have caught. Look for evidence covering that exact condition or a decision by the responsible owner to retire the requirement. Keep those outcomes distinct. Compare with a nearby check that genuinely became redundant. Without either justification, treat the lost coverage as unresolved before crediting time saved.

**Proposed for the next authorized period.** Find a decision where new evidence could actually change what another owner does. For example, a validation result might narrow which clients can be used together. Save the original action, who can revise it, the normal place to record it and the deadline. Include another action that should safely continue. Use the [independent review](factory/README.md) to challenge the choice. If no live decision qualifies, stop this comparison.

Give both paths maintained issues, plans, ordinary notifications, search, reviews and accessible evidence. Give one maintainer a local [CLI project](../docs/cli.md) as well. Let the two maintainers make different updates. Leave the dependency and expected answer out of the assignments. The next owner can work through ordinary tools and answer once. Count any introductions, copies or reminders. Record what prompts anyone to return to the owner's work. If a session would ask twice or act on the old plan, test the smallest repair separately. Would looking for the owner's latest answer at that moment be enough?

Measure from the source change to detection, recognition of the consequence, delivery and a verified response. Mark missing times as unknown. Record which sources were covered, how much changed and what waited. A fast index update can still miss a decision.

A [question to a participating session](../docs/design/overview.md#asking-a-participating-session) is a possible later intervention. Keep assumptions reported unprompted separate from answers elicited by a maintainer. Use a local example first. Count whether asking revealed a dependency, changed the action or interrupted someone unnecessarily. There is no standing outreach or watcher in this plan.

Verify the next action by the deadline, including the scope of what still holds. Count duplicate requests proposed and sent separately, unnecessary delays, time to correction and work to keep each view current. Stop expanding the comparison if ordinary tools repeatedly suffice at lower cost. A [changed source](replay/reconciliation/README.md#which-source-should-we-recheck) alone cannot establish whether a decision changed.

Earlier periods covered [ownership and receipt delivery](factory/periods/01.md), [a change to migration timing](factory/periods/02.md) and [a qualification on a different thread](factory/periods/03.md). The [dated public cases](replay/intake/README.md), [earlier replay](replay/returning/README.md#repeat-the-client-check) and [upgrade check](replay/reconciliation/README.md#repeat-the-upgrade) remain available.

## Choosing research

Start with one [coordination failure](../docs/intent/coordination.md#design-challenges-to-test) and a decision it could affect. A short replay can isolate a mechanism. To study accumulated context, preserve successive versions, handoffs and changes in how work is grouped. Record what the new session could recover after the earlier one was gone. Keep the model and date with each observation.

Separate two questions. Does dedicated maintenance improve on the team's usual workflow? Given comparable maintenance, does a shared store help more than actively maintained documents, issues and watchers? Choose the comparison that could change the decision. If the only difference is the store, the value of dedicated maintenance itself remains open.

Start each direction review from the project outcome. Before showing the queue, ask an independent reviewer what is missing and whether the current question is worth pursuing.

**Could the study succeed even if the capability were absent?** Name any step the evaluator performs for the team. A focused experiment earns its place when plausible results lead to different design or operating decisions. Otherwise take the useful action within scope or record the blocker. Reconsider a line of work after two follow-ups. Keep that judgment with the coordinator.

## Building toward repeatable evaluations

As we work, save promising cases with dated source references, the decision deadline, what each participant could see, the action taken and a way to verify the consequence. A case can remain incomplete. Record missing observations explicitly.

For a future comparison, give both teams ordinary issues, designs, open changes and tests. One also uses Simplex. Hold both to the same coordination responsibilities across several changes and session handoffs. Count the effort of keeping both approaches current. Keep the affected owner and expected result out of the assignment when testing discovery.

| Question | Candidate measurements |
| --- | --- |
| Did the team act in time? | Verified correct actions before the deadline out of affected decisions. Report misses, late actions and unscorable cases separately. |
| Did guidance make a decision worse? | Preserve the earlier plan, the advice used and the evidence that contradicts it. Separate a misleading answer, a proposed mistake, an intercepted action and an actual wrong action. Mark uncertain attribution. |
| Did it disturb unrelated work? | Unnecessary holds or rechecks out of unaffected decisions. |
| How long did coordination take? | Time from evidence becoming available to discovery, owner action and verification. Keep unresolved cases visible. |
| What did each approach cost? | Human minutes, agent usage, repeated investigation, maintenance and rework across the same period. Include setup and manual routing. |

Keep the [replay environment](replay/kafka/fork/README.md#how-the-factory-develops) as a development path. Begin with pinned Git revisions, ordinary builds and a recorded order of arrivals. Add a replay clock or versioned issue and PR access when timing or access changes what the agent could know. The next round can identify useful cases before we build a general runner.

## One local turn

For the research coordinator, a [milestone](../docs/intent/design-review.md#directing-development) starts with a delegated outcome, scope and stopping condition. Recommendations alone confer no authority.

- At intake, check the checkout, main, open proposals, relevant issues and [discussion](#discussion-at-intake-and-at-the-pause). For an independent reading, record your hypothesis from primary sources or `python3 -B loop.py --facts` before reading the plan.
- Review [NEXT.md](../NEXT.md), [project.json](../project.json) and relevant [work](../work.json). Run the [checkpoint](#check-the-work). Use `--plan` to inspect drift and `--probes` for [specific questions](../docs/design/probes.md). Check consequences outside the recorded links.
- Follow a [failure to its other consumers](../docs/design/agent-protocol.md#follow-a-failure). Keep proposed and merged changes separate. Continue [independent work during review](../docs/design/project.md#working-during-review). Use separate worktrees for overlapping edits.
- Group verified changes by outcome. Open non-draft research PRs against main when ready. Rob owns approval and merge unless a current delegation covers the [review procedure](../docs/design/project.md#delegated-review).
- Pause at the outcome, budget, authority boundary, need for consequential judgment or exhaustion of useful work. Compare expectations with results, explain what still holds and identify what would change the recommendation. Review `--plan` before `--refresh`, then verify with the read-only checkpoint.

## Discussion at intake and at the pause

Run `python3 -B loop.py --discussion` at both boundaries. It uses authenticated GitHub CLI access to compare [Discussion #1](https://github.com/lossyrob/simplex/discussions/1) with the reviewed record. If incomplete, check the thread and nested replies directly and record any coverage gap. Read changes in context and [record their disposition](../feedback/README.md#work-side-friction) before advancing the saved timestamp.

Use the research discussion for results. Apply [Rob’s transfer authorization](../docs/iterations/02-relevance.md#what-rob-authorized) before sharing across environments. Keep uncertain material at its source and ask Rob. Bring proposed cross-environment practices to design review before implementation. Verify any post and recheck the thread. No background watcher runs.

## Comparing agents

Follow the [model direction](../docs/intent/design-review.md#models-in-maintenance-studies). Record roles, models, reasoning effort and whether settings were explicit, inherited, inferred or unknown. Keep failed trials and retries. Distinguish input bytes, measured token usage and cost.

## Check the work

From the repository root with Python 3.9 or later, run `python3 -B loop.py`. On Windows use `python -B loop.py` or `py -3 -B loop.py`. This read-only checkpoint runs the suites and checks both saved outputs and the generated plan. Investigate failures before refreshing.

For the [private research view](../docs/design/observability.md), run `python3 -B observe.py` after committing and open the ignored `simplex.html`. The guide covers source lookups, historical readings, [checking rendered links](../docs/design/observability.md#checking-a-reader-change) and [protecting operator attention](../docs/design/observability.md#returning-after-time-away).

## Returning to an existing checkout

If the checkpoint reports a replay digest mismatch after an update, preserve the worktree and inspect the failing path with `git ls-files --eol -- <path>`. A clean Git status can coexist with CRLF working bytes under an LF rule. Confirm the mismatch against the committed bytes. If appropriate, run `python3 -B loop.py` in a separate fresh checkout at the same revision. A pass clears that copy only. Keep local edits intact. Investigate any remaining mismatch before changing a recorded digest. [Evidence and limits](replay/first-use/README.md#one-revision-different-workspaces)

[Catalog experiment](catalog/README.md) · [README alignment trial](alignment/README.md) · [Replay tools](replay/README.md)
