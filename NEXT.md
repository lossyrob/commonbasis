# Simplex directs its own development

## What changed

A new finding arrived during review of PR #9. We could use it before the merge. The coordinator can now compare a proposed change with the commitments on main to see where to investigate dependencies.

[Evidence and limits](docs/design/project.md#working-during-review) · [How to resume](AGENTS.md#one-local-turn)

## What deserves attention

- **Resume work from the evidence** Check how the plan and the private overview distinguish work an agent can start from a question that needs new evidence.
  The two suggestions in the previous handoff both depended on future events. A reader could mistake them for the only work available.

Recommendations grant no authority. By default Rob reviews and merges PRs.

## What supports the plan

See the [project record](project.json) or run `python3 -B loop.py --plan` for the observations and links behind each assessment.

### Explain what works today

The root and catalog guides in this checkout offer the same Windows launchers. Two catalog edits remain pending. Native Windows testing covers earlier revisions.

Revisit when a command, supported environment or user report changes the guidance.

### Resume work from the evidence

The handoff kept all four waits. Comparing the prior records with the proposed checkout catches changes the proposal’s own checks can miss.

Revisit when the objective, operating instructions or supporting evidence changes.

### Let another workflow challenge the plan

In one comparison, readers given different starting information chose equally sound actions. We still need an ordinary implementation where a prerequisite changes.

Revisit when an issue, decision or pending PR changes what an implementer should do. Check what reached them before posting a status update.

## Existing work

- [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · The two catalog edits and their shared check remain pending. Other work can proceed.
- [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.
