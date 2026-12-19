# Simplex research and experiments

[Current research plan](../NEXT.md) · [Why the direction changed](../docs/iterations/84-coordination.md) · [Past studies](../REVIEW.md) · [Research discussion](https://github.com/lossyrob/simplex/discussions/40)

This guide is for the research effort. Rust CLI development has its own [design and delivery plan](../docs/design/shared-project.md#first-build-and-handback).

## Next round

[Period 3](factory/periods/03.md) tested what a returning owner could use. Start the [research factory](factory/README.md) with a real decision crossing an owner or session boundary. The current opportunity is in [#84](https://github.com/lossyrob/simplex/issues/84).

**Would the earlier review still apply?** Before assigning work, save the current action, deadline and evidence the owner expects to rely on. Keep ordinary tickets, designs, proposals and tests available. If a decision spans more than one team, include an owner whose work should continue.

- For a continuing decision, test whether a reader checks later findings across the affected work. [A current thread can omit a relevant finding](replay/returning/README.md#a-current-thread-can-omit-a-relevant-finding).
- When the decision changes, test whether a reader [reopens an older assumption](replay/returning/scope.md) even if nothing arrived recently. Record why an earlier check still applies or what must be redone.

Start both paths with well-maintained issues, reviews, existing links, search, subscriptions and a source-side contribution with accessible evidence. Add Simplex to one. Count who first recognizes a dependency, when it is carried across and who acts. Record targeted mentions, new cross-links and reminders, including any supplied by the coordinator. Keep the answer, relevant record and expected recipient out of discovery assignments. Verify what happened before the deadline, what the recipient could open and who paid to make that possible. Include reminders, copied sources, false holds and missed connections. If a reviewed account becomes available, check whether a second owner can recover the original basis and distinguish a later qualification. If the opportunity has no consequential uncertainty, return to selection.

Earlier periods covered [ownership and receipt delivery](factory/periods/01.md) and [a change to migration timing](factory/periods/02.md). The [dated public examples](replay/intake/README.md) and [optional replay](replay/returning/README.md#repeat-the-client-check) remain available for concrete checks.

## Choosing research

Start each direction review from the project outcome. Before showing the queue, ask an independent reviewer what is missing and whether the current question is worth pursuing.

**Could the study succeed even if the capability were absent?** Name any step the evaluator performs for the team. A focused experiment earns its place when plausible results lead to different design or operating decisions. Otherwise take the useful action within scope or record the blocker. Reconsider a line of work after two follow-ups. Keep that judgment with the coordinator.

## Building toward repeatable evaluations

As we work, save promising cases with dated source references, the decision deadline, what each participant could see, the action taken and a way to verify the consequence. A case can remain incomplete. Record missing observations explicitly.

For a future comparison, give both teams ordinary issues, designs, open changes and tests. One also uses Simplex. Hold both to the same coordination responsibilities across several changes and session handoffs. Count the effort of keeping both approaches current. Keep the affected owner and expected result out of the assignment when testing discovery.

| Question | Candidate measurements |
| --- | --- |
| Did the team act in time? | Verified correct actions before the deadline out of affected decisions. Report misses, late actions and unscorable cases separately. |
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
