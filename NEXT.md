# Simplex directs its own development

## What changed

A contributor picked up work while a PR was in review. The source lookup now finds links inside the records we already use and keeps those reading leads separate from dependencies.

[Evidence and limits](docs/iterations/36-source-lookup.md) · [How to resume](AGENTS.md#one-local-turn)

## Operator decisions

No recorded decision is due now.

## Suggested work for agents

- **Let another workflow challenge the plan** Check how readers find the relevant evidence in a long thread and whether review still reaches affected work after an input disappears.
  Looking up a thread can return many leads. Starting from current records alone can miss a connection that was removed.

Recommendations grant no authority. By default Rob reviews and merges PRs.

## What supports the plan

See the [project record](project.json) or run `python3 -B loop.py --plan` for the observations and links behind each assessment.

### Explain what works today

The root and catalog guides in this checkout offer the same Windows launchers. Two catalog edits remain pending. Native Windows testing covers earlier revisions.

Revisit when a command, supported environment or user report changes the guidance.

### Resume work from the evidence

The local reader and a single-task lookup share the evidence check. Four sections support two decision briefs. An edit outside those sections can still escape.

Revisit when a change conceals a dependency, creates a misleading warning or affects a pending action.

### Let another workflow challenge the plan

One worker used the linked PR before merge. Another found what remained afterwards. A pending change with no visible link could still be missed.

Revisit when a real split changes what a consumer needs, a handoff loses a condition or an agent acts before the conditions hold.

## Other work

- **Can wait** [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · `adopt` · The two catalog edits and their shared check remain pending. Other work can proceed.
- **For information** [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · `placement` · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- **Can wait** [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · `pilot` · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · `field` · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.

Use the task ID with `python3 -B loop.py --task ID` to check one local handoff.
