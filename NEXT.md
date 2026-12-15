# Simplex directs its own development

## What changed

The shorter handoff would have saved 12 changed lines across two merges. History now shows how many commits touched only project records. The [issue #2 update](https://github.com/lossyrob/simplex/issues/2#issuecomment-7723199756) also reflects the merge of PR #8.

[Evidence and limits](docs/design/project.md#repository-upkeep) · [How to resume](AGENTS.md#one-local-turn)

## What deserves attention

- **Resume work from the evidence** At the next merge, resume from the short handoff. Check for missing context and any commits needed only to keep records in sync.
  Smaller diffs alone tell us little about the cost of keeping state current.
- **Let another workflow challenge the plan** When a real prerequisite changes, check what the implementer can recover from the issue and linked PR before adding another status update.
  The first handoff tested triage. We have yet to see a changed prerequisite affect an implementation in progress.

Recommendations grant no authority. Rob reviews and merges PRs.

## What supports the plan

See the [project record](project.json) or run `python3 -B loop.py --plan` for the observations and links behind each assessment.

### Explain what works today

The root and catalog guides in this checkout offer the same Windows launchers. Two catalog edits remain pending. Native Windows testing covers earlier revisions.

Revisit when a command, supported environment or user report changes the guidance.

### Resume work from the evidence

Observations stay in the shared project record. The full plan expands them locally. The handoff keeps decisions, waits and warnings. We still check pending work on GitHub.

Revisit when the objective, operating instructions or supporting evidence changes.

### Let another workflow challenge the plan

The issue comments and timeline now agree that the launcher note merged. Current native Windows behavior remains unverified. Earlier readers had some prior context.

Revisit when a ticket, comment, related decision or pending PR changes what someone should do.

## Existing work

- [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · The two catalog edits and their shared check remain pending. Other work can proceed.
- [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.
