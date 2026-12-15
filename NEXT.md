# Simplex directs its own development

## What changed

The plan comparison now shows changes to evidence links, prerequisites and recommendation wording. Reordering the same links stays quiet.

[Evidence and limits](docs/design/project.md#reviewing-a-changed-plan) · [How to resume](AGENTS.md#one-local-turn)

## Operator decisions

No recorded decision is due now.

## Suggested work for agents

- **Let another workflow challenge the plan** Give a working agent the same instruction in four disposable cases. Vary whether the prerequisites are met and whether it has permission. Check that unrelated work continues.
  A correct recommendation can still be followed too early. Comparing unchanged records cannot catch that.

Recommendations grant no authority. By default Rob reviews and merges PRs.

## What supports the plan

See the [project record](project.json) or run `python3 -B loop.py --plan` for the observations and links behind each assessment.

### Explain what works today

The root and catalog guides in this checkout offer the same Windows launchers. Two catalog edits remain pending. Native Windows testing covers earlier revisions.

Revisit when a command, supported environment or user report changes the guidance.

### Resume work from the evidence

Reviewers can see what changed before relying on a proposal. They still need separate evidence of delivery and authority to act.

Revisit when a change conceals a dependency, creates a misleading warning or affects a pending action.

### Let another workflow challenge the plan

A reader could distinguish acceptance from delivery in one example. Whether a working agent checks permission and timing before acting remains open.

Revisit when a real split changes what a consumer needs, a handoff loses a condition or an agent acts before the conditions hold.

## Other work

- **Can wait** [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · The two catalog edits and their shared check remain pending. Other work can proceed.
- **For information** [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- **Can wait** [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.
