# Simplex directs its own development

## What changed

A new PR changed what a worker should do even though the issue text stayed fixed. All three returning readers caught it. Sending changes saved text, while fresh workers still reopened the original request.

[Evidence and limits](docs/iterations/43-arrivals.md) · [How to resume](AGENTS.md#one-local-turn)

## Operator decisions

No recorded decision is due now.

## Suggested work for agents

- **Let another workflow challenge the plan** Remove a stored interpretation and then its source separately. Check whether a reader can still support the decision, recover the original reason and choose the next action.
  A correction can remove a recorded reason while another passage still supports the same action. Reporting only what disappeared could restart settled work.

Recommendations grant no authority. By default Rob reviews and merges PRs.

## What supports the plan

See the [project record](project.json) or run `python3 -B loop.py --plan` for the observations and links behind each assessment.

### Explain what works today

The root and catalog guides in this checkout offer the same Windows launchers. Two catalog edits remain pending. Native Windows testing covers earlier revisions.

Revisit when a command, supported environment or user report changes the guidance.

### Resume work from the evidence

Review follows earlier and current prerequisites. Workers can inspect other cited sections without adding dependencies. Unrecorded links remain invisible.

Revisit when a change conceals a dependency, creates a misleading warning or affects a pending action.

### Let another workflow challenge the plan

On a familiar handoff, sending only changes cut text for continuing workers. Repeating the question did not change their main decisions. Later instructions were visible.

Revisit when a real split changes what a consumer needs, a handoff loses a condition or an agent acts before the conditions hold.

## Other work

- **Can wait** [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · `adopt` · The two catalog edits and their shared check remain pending. Other work can proceed.
- **For information** [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · `placement` · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- **Can wait** [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · `pilot` · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · `field` · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.

Use the task ID with `python3 -B loop.py --task ID` to check one local handoff.
