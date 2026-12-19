# Working on Simplex

For a project review, [REVIEW.md](REVIEW.md) maps questions to the intent, design, experiments and results. A reviewer can [leave feedback](feedback/README.md) without changing files.

Simplex is using its own README as the first test of how people and agents keep a project aligned with intent. [Start with the trial](experiments/alignment/README.md). The [founding conversation](docs/intent/conversation.md#u12) records the purpose Rob endorsed. [Design notes](docs/intent/README.md) distinguish that purpose from candidate approaches.

## Operator view

[Browse the project locally](docs/design/observability.md) by running `python3 -B observe.py` and opening `simplex.html`. This runs the checkpoint and rebuilds only the ignored view. `loop.py --refresh` also updates the view. After committing, rerun the generator so its revision and history match. Keep it private.

The overview follows [project commitments](project.json). The [current plan](NEXT.md) is generated. The [historical record](docs/iterations/03-local-loop.md) preserves the earlier checkpoints. Keep the latest change, affected assessment and evidence in the project record. Put new interpretation in a linked note when the source needs explanation.

Watch [repository upkeep](docs/design/project.md#repository-upkeep) in History. Use `--plan` for intermediate checks. Bundle reviewed state with the change it explains, and share a changed prerequisite promptly if another worker depends on it.

Assume Rob is returning without context. [Protect operator attention](docs/design/observability.md#returning-after-time-away). At intake the coordinating agent can add a `brief` to selected tasks. Use `kind` of `now`, `later` or `info`, a plain `summary`, `context`, optional `example` and `judgment` explaining where Rob's experience matters. For a decision, give the task a `question` and `wait` describing what happens without an answer. Include a `recommendation` and `alternative` in the brief. For information, say when to `revisit` instead. Keep routine checks with agents. Preserve provisional findings and any actual authorization boundary.

## One local turn

The [milestone](docs/intent/design-review.md#directing-development) supersedes the one-wave procedure. Start with the delegated outcome. A recommendation, design endorsement or earlier proposal grants no new authority.

1. Check the branch, working tree, main, pending PRs, related issues and comments (including [#2](https://github.com/lossyrob/simplex/issues/2) and the [handoff target](https://github.com/lossyrob/simplex/issues/6)) and Discussion #1. Check for updated intent, including in the coordinating conversation. For an independent reading, inspect primary sources or use `python3 -B loop.py --facts` before reading the plan. Record your own hypothesis first.
2. Read [NEXT.md](NEXT.md), the [project record](project.json) and relevant [work](work.json). Run the checkpoint. Use `python3 -B loop.py --plan` to inspect drift before refreshing. Check consequences outside the known links. State the objective, scope, stopping condition and what evidence would change the plan.
3. Work within the delegation. Follow evidence through design, implementation and verification where useful. Reconcile the [affected commitments](docs/design/project.md) as results arrive. Keep pending changes separate from merged ones. Preserve waits, unresolved evidence and open alternatives. A contributor can leave a sentence and source.
   Group changes by outcome. While a PR is open, [check what actually depends on it](docs/design/project.md#working-during-review). Continue useful independent work. Test dependent ideas provisionally and recheck them if the proposal changes. Opening or merging a PR alone is no reason to pause or ask for another go-ahead.
4. Commit progress and target `main` with a non-draft PR when ready. Rob owns approval and merge by default. For an explicitly delegated milestone, follow the [review procedure](docs/design/project.md#delegated-review) within its stated limits. A reviewer can request a repair and recheck the revised proposal without an operator interruption.
5. Pause at the agreed outcome or budget, for consequential judgment, at a boundary or when useful work runs out. Recheck Discussion #1. Compare what happened with what was expected, record remaining uncertainty, and inspect the proposal after `python3 -B loop.py --refresh`. Verify with the read-only checkpoint. Report what changed, why, what still holds and what would follow.

## Choosing research

When choosing or replenishing research, start from the project outcome before ranking leads. Include building or using the missing capability as an alternative. For an independent direction review, give the reviewer the objective and evidence before the proposed queue. Invite them to challenge the question itself.

Ask **could the study succeed if the capability were absent?** Identify any help the coordinator supplies, such as finding the affected owner. Count the work of keeping ordinary tools current too. A narrow study is useful when its possible results would change a named design or operating decision. If both lead to the same action, take that action within scope or record the real blocker. A sentence in the existing plan or issue is enough. See the [pilot example](docs/iterations/84-coordination.md#where-the-pilot-supplied-the-answer).

## Discussion at intake and at the pause

Run `python3 -B loop.py --discussion` at both boundaries. This separate read-only check uses an authenticated GitHub CLI. It compares the topic, comments and nested replies with `discussion_1` in work.json. If the CLI is unavailable or a page is incomplete, read the whole thread through GitHub. Record any coverage gap explicitly. The offline tests cannot establish that the thread is current.

Read each changed post in context. Follow the [feedback handoff](feedback/README.md#work-side-friction). Record the disposition before updating its URL and timestamp in work.json. Share meaningful design and progress updates and method or friction feedback on #1 within Rob's transfer authorization. Verify the post and check again after posting. No personal background watcher runs.

For a changed reply, the check also gives its parent. The [optional local lookup](docs/design/observability.md#reading-an-incoming-post) can find earlier passages for a supplied post and its links. When a proposal might already cover the work, [compare the base and head](docs/design/observability.md#comparing-a-proposal-with-main). Read the thread itself before drawing conclusions.

## Starting or handing off work

Run `python3 -B loop.py --probes` to see which [specific questions](docs/design/probes.md) are open, answered or need another look. Check the sources before recording a finding. An answered question covers only its stated case.

- When you know a path or link, run `python3 -B loop.py --source REF` to [find work to inspect](docs/design/observability.md#starting-from-a-source). Quote references containing a fragment.
- To check a qualification elsewhere in the same local Markdown file, use `python3 -B loop.py --citations REF`, then `python3 -B loop.py --passage REF` with the exact [recorded reference](docs/design/observability.md#reading-another-passage). Shared citations alone give no reason to reopen work.
- To reconstruct a reading, add `--at REV` to either command. Reuse the returned commit ID. Add `--with-observations` to the passage command when ready to compare the recorded interpretation.
- For one task, use the ID beside its title in [NEXT.md](NEXT.md). Run `python3 -B loop.py --task ID` to [read its current local evidence](docs/design/observability.md#reading-one-task). Follow the sources before acting. A saved brief or quiet lookup cannot authorize work.
- For the [two-environment experiment](docs/iterations/02-relevance.md), check whether Rob authorized the material, destination and use. A clear standing authorization from Rob suffices. If there is potential risk or interpretation is needed, keep the material at its source and bring the question to Rob. Pause for design review before implementing a proposed practice.
- Check the branch and working tree. Other sessions may be using this checkout. Agree on file ownership before overlapping edits. Use separate worktrees when sessions need their own branches.
- Work from the question and its sources. Say what changed, what still holds and what would reopen it. Keep interpretation, observed behavior and operator decisions distinct.
- If contributing a finding, a sentence and the source location are enough. Leave routing to [intake](docs/design/agent-protocol.md). When adding records in parallel, use distinct files or coordinate the writer.
- When investigating a failure, [follow the mechanism to its other consumers](docs/design/agent-protocol.md#follow-a-failure). Verify fixes and record any unresolved coverage.
- If reviewing a change, check [what is tracked](docs/design/knowledge-model.md) and look for an affected statement outside that list. The test fixture covers only part of the README.
- When uncertainty affects a real choice, state the consequences and who owns it. A recommendation or edited draft supplies no authority to publish or accept risk.

## Comparing agents

Follow [Rob's model direction](docs/intent/design-review.md#models-in-maintenance-studies). Record the model and reasoning effort for each evaluated agent, author, coordinator and judge. Link runs to their role and settings. Distinguish explicit launch settings, inherited settings, retrospective inferences and unknowns. Preserve stalled attempts and retries. Report source bytes, measured tokens and costs separately when available.

## Check the work

Run `python3 -B loop.py` from the repository root with Python 3.9 or later. On Windows use `python -B loop.py` or `py -3 -B loop.py` with a working Python installation. The checkpoint runs the suites, compares both saved outputs and checks that NEXT.md matches the queue and replay. It uses the standard library and leaves the checkout unchanged. A failing check or unaccounted task stops the proposal. Inspect the failure before refreshing. Use `--notes` for a read-only intake rehearsal.

For a decision about the private reader’s revision links, [check the rendered destinations](docs/design/observability.md#checking-a-reader-change). The ordinary checkpoint exercises the comparison logic without launching a browser.

For a focused check, the individual commands below use POSIX spelling. Substitute your Python launcher as needed.

```sh
python3 -B -m unittest discover -s experiments/catalog
python3 -B -m unittest discover -s experiments/alignment
python3 -B experiments/alignment/replay.py --diff
```

The last command prints a proposed patch and changes no files. The checkpoint compares both saved outputs without shell pipes or a platform-specific `diff`. Explain any difference before updating historical examples.
