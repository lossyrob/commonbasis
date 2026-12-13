# Working on Simplex

For a project review, [REVIEW.md](REVIEW.md) maps questions to the intent, design, experiments and results. A reviewer can [leave feedback](feedback/README.md) without changing files.

Simplex is using its own README as the first test of how people and agents keep a project aligned with intent. [Start with the trial](experiments/alignment/README.md). The [founding conversation](docs/intent/conversation.md#u12) records the purpose Rob endorsed. [Design notes](docs/intent/README.md) distinguish that purpose from candidate approaches.

## Starting or handing off work

- For the [two-environment experiment](docs/iterations/02-relevance.md), check whether Rob authorized the material, destination and use. A clear standing authorization from Rob suffices. If there is potential risk or interpretation is needed, keep the material at its source and bring the question to Rob. Pause for design review before implementing a proposed practice.
- Check the branch and working tree. Other sessions may be using this checkout. Agree on file ownership before overlapping edits. Use separate worktrees when sessions need their own branches.
- Work from the question and its sources. Say what changed, what still holds and what would reopen it. Keep interpretation, observed behavior and operator decisions distinct.
- If contributing a finding, a sentence and the source location are enough. Leave routing to [intake](docs/design/agent-protocol.md). When adding records in parallel, use distinct files or coordinate the writer.
- When investigating a failure, [follow the mechanism to its other consumers](docs/design/agent-protocol.md#follow-a-failure). Verify fixes and record any unresolved coverage.
- If reviewing a change, check [what is tracked](docs/design/knowledge-model.md) and look for an affected statement outside that list. The test fixture covers only part of the README.
- When uncertainty affects a real choice, state the consequences and who owns it. A recommendation or edited draft supplies no authority to publish or accept risk.

## Check the work

Run from the repository root with Python 3.9 or later. Both experiments use the standard library.

```sh
python3 -B -m unittest discover -s experiments/catalog
python3 -B -m unittest discover -s experiments/alignment
python3 -B experiments/alignment/replay.py --diff
```

The last command prints a proposed patch and changes no files. For catalog changes also compare the original results with `python3 -B experiments/catalog/check.py | diff -u experiments/catalog/results.md -`. Explain any difference before updating historical examples.
