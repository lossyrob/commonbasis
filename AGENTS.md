# Working on Simplex

For a project review, [REVIEW.md](REVIEW.md) maps questions to the intent, design, experiments and results. A reviewer can [leave feedback](feedback/README.md) without changing files.

Simplex is using its own README as the first test of how people and agents keep a project aligned with intent. [Start with the trial](experiments/alignment/README.md). The [founding conversation](docs/intent/conversation.md#u12) records the purpose Rob endorsed. [Design notes](docs/intent/README.md) distinguish that purpose from candidate approaches.

## Operator view

[Browse the project locally](docs/design/observability.md) by running `python3 -B observe.py` and opening `simplex.html`. This runs the checkpoint and rebuilds only the ignored view. `loop.py --refresh` also updates the view. After committing, rerun the generator so its revision and history match. Keep it private.

Use the current turn's Markdown record for the overview. Under an optional `### After the pause` heading, add one line per consequential update in the form `- **Correction** [Headline](relative-source.md#heading). What changed and what remains uncertain.` Keep source links relative to the turn record. With no updates the view lists scoped work.

Assume Rob is returning without context. [Protect operator attention](docs/design/observability.md#returning-after-time-away). At intake the coordinating agent can add a `brief` to selected tasks. Use `kind` of `now`, `later` or `info`, a plain `summary`, `context`, optional `example` and `judgment` explaining where Rob's experience matters. For a decision, give the task a `question` and `wait` describing what happens without an answer. Include a `recommendation` and `alternative` in the brief. For information, say when to `revisit` instead. Keep routine checks with agents. Preserve provisional findings and any actual authorization boundary.

## One local turn

1. Read the [pause report](NEXT.md), [queue](work.json) and [turn record](docs/iterations/03-local-loop.md). Run the read-only checkpoint. Rob's go-ahead covers the named proposal he saw. A design +1 endorses the direction only. The forecast grants no permission.
2. Check the branch, open changes and [issue #2](https://github.com/lossyrob/simplex/issues/2) against the last processed links in the turn record. Check [Discussion #1](https://github.com/lossyrob/simplex/discussions/1) as described below. If evidence changes the choice, stop and bring Rob a recommendation, alternatives and consequences.
3. Before execution, increment `turn` in work.json and freeze the approved IDs in `scope` with the approved `limit`. Check the finish conditions and prerequisites against the proposal. Give a new intake review its own task if approved. Run one wave. Stop each task at its finish condition or a blocker. Queue discoveries and newly enabled tasks for later. Never fill a vacated slot.
4. Recheck the discussion at the pause. Record results and outstanding evidence in the turn record. For each scoped task link `evidence` or describe the `wait` and what would clear it. Review the queue order and choose a proposed `next_limit`. Run `python3 -B loop.py --refresh`, inspect the generated NEXT.md, then verify with the read-only checkpoint. Report what changed, how execution compared with the forecast, what would run without the pause and what still needs a decision. Ask for the next go-ahead and stop.

## Discussion at intake and at the pause

Run `python3 -B loop.py --discussion` at both boundaries. This separate read-only check uses an authenticated GitHub CLI. It compares the topic, comments and nested replies with `discussion_1` in work.json. If the CLI is unavailable or a page is incomplete, read the whole thread through GitHub. Record any coverage gap explicitly. The offline tests cannot establish that the thread is current.

Read each changed post in context. Follow the [feedback handoff](feedback/README.md#work-side-friction). Record the disposition before updating its URL and timestamp in work.json. Check again after posting. Rob has asked this session to continue method and friction coordination on #1. Keep responses within that scope and his transfer authorization. Other posting needs separate authority. No personal background watcher runs.

## Starting or handing off work

- For the [two-environment experiment](docs/iterations/02-relevance.md), check whether Rob authorized the material, destination and use. A clear standing authorization from Rob suffices. If there is potential risk or interpretation is needed, keep the material at its source and bring the question to Rob. Pause for design review before implementing a proposed practice.
- Check the branch and working tree. Other sessions may be using this checkout. Agree on file ownership before overlapping edits. Use separate worktrees when sessions need their own branches.
- Work from the question and its sources. Say what changed, what still holds and what would reopen it. Keep interpretation, observed behavior and operator decisions distinct.
- If contributing a finding, a sentence and the source location are enough. Leave routing to [intake](docs/design/agent-protocol.md). When adding records in parallel, use distinct files or coordinate the writer.
- When investigating a failure, [follow the mechanism to its other consumers](docs/design/agent-protocol.md#follow-a-failure). Verify fixes and record any unresolved coverage.
- If reviewing a change, check [what is tracked](docs/design/knowledge-model.md) and look for an affected statement outside that list. The test fixture covers only part of the README.
- When uncertainty affects a real choice, state the consequences and who owns it. A recommendation or edited draft supplies no authority to publish or accept risk.

## Check the work

Run `python3 -B loop.py` from the repository root with Python 3.9 or later. On Windows use `python -B loop.py` or `py -3 -B loop.py` with a working Python installation. The checkpoint runs the suites, compares both saved outputs and checks that NEXT.md matches the queue and replay. It uses the standard library and leaves the checkout unchanged. A failing check or unaccounted task stops the proposal. Inspect the failure before refreshing. Use `--notes` for a read-only intake rehearsal.

For a focused check, the individual commands below use POSIX spelling. Substitute your Python launcher as needed.

```sh
python3 -B -m unittest discover -s experiments/catalog
python3 -B -m unittest discover -s experiments/alignment
python3 -B experiments/alignment/replay.py --diff
```

The last command prints a proposed patch and changes no files. The checkpoint compares both saved outputs without shell pipes or a platform-specific `diff`. Explain any difference before updating historical examples.
