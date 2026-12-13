# Working on Simplex

For a project review, [REVIEW.md](REVIEW.md) maps questions to the intent, design, experiments and results. A reviewer can [leave feedback](feedback/README.md) without changing files.

Simplex is using its own README as the first test of how people and agents keep a project aligned with intent. [Start with the trial](experiments/alignment/README.md). The [founding conversation](docs/intent/conversation.md#u12) records the purpose Rob endorsed. [Design notes](docs/intent/README.md) distinguish that purpose from candidate approaches.

## One local turn

1. Read [NEXT.md](NEXT.md) and the [turn record](docs/iterations/03-local-loop.md). Rob's go-ahead covers one proposed turn. A design +1 endorses the stated direction only. Bring a choice that changes the purpose, scope or risk back to Rob with a recommendation, alternatives and consequences.
2. Check the branch, open changes and new replies including nested replies on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1) and [issue #2](https://github.com/lossyrob/simplex/issues/2). Use the last processed links in the record. If new evidence changes the proposed decision, surface that before continuing. The personal loop has no watcher. Posting requires its own authorization.
3. Do the agreed work. Record what changed, what still holds, outstanding evidence and any design question. Replace NEXT.md with one bounded proposal including a stopping condition. Run the checkpoint below, report the result and ask for the next go-ahead. Stop there.

## Starting or handing off work

- For the [two-environment experiment](docs/iterations/02-relevance.md), check whether Rob authorized the material, destination and use. A clear standing authorization from Rob suffices. If there is potential risk or interpretation is needed, keep the material at its source and bring the question to Rob. Pause for design review before implementing a proposed practice.
- Check the branch and working tree. Other sessions may be using this checkout. Agree on file ownership before overlapping edits. Use separate worktrees when sessions need their own branches.
- Work from the question and its sources. Say what changed, what still holds and what would reopen it. Keep interpretation, observed behavior and operator decisions distinct.
- If contributing a finding, a sentence and the source location are enough. Leave routing to [intake](docs/design/agent-protocol.md). When adding records in parallel, use distinct files or coordinate the writer.
- When investigating a failure, [follow the mechanism to its other consumers](docs/design/agent-protocol.md#follow-a-failure). Verify fixes and record any unresolved coverage.
- If reviewing a change, check [what is tracked](docs/design/knowledge-model.md) and look for an affected statement outside that list. The test fixture covers only part of the README.
- When uncertainty affects a real choice, state the consequences and who owns it. A recommendation or edited draft supplies no authority to publish or accept risk.

## Check the work

Run `python3 -B loop.py` from the repository root with Python 3.9 or later. On Windows use `python -B loop.py` or `py -3 -B loop.py` with a working Python installation. The checkpoint runs the suites, compares the reports directly and prints the next question. It uses the standard library and leaves the checkout unchanged.

For a focused check, the individual commands below use POSIX spelling. Substitute your Python launcher as needed.

```sh
python3 -B -m unittest discover -s experiments/catalog
python3 -B -m unittest discover -s experiments/alignment
python3 -B experiments/alignment/replay.py --diff
```

The last command prints a proposed patch and changes no files. The checkpoint compares both saved outputs without shell pipes or a platform-specific `diff`. Explain any difference before updating historical examples.
