# Simplex directs its own development

## What changed

A fresh reader found that a checkpoint could pass after a cited heading disappeared. Issue #63 tracks the repair. The original task results still stand.

[Evidence and limits](docs/iterations/63-probes.md#original-check) · [How to resume](AGENTS.md#one-local-turn)

## Operator decisions

No recorded decision is due now.

## Suggested work for agents

- **Resume work from the evidence** Resolve local evidence sections at the checkpoint and flag broken references when resuming a task.
- **Let another workflow challenge the plan** Compare a dated link, a status excerpt and ordinary issue history when a worker encounters an older dependency. Include a later unrelated comment and count avoidable requests for human help.
  The paired display supplied both a pointer and much of the answer. Its advantage over cheaper ways to find updates is unknown.
- **Reason about how the system behaves** Test whether a worker can distinguish a decision reversal from a later edit with no effect. Compare which passages arrive before action, including when the newer ID alone is visible.
  We have only flipped an explicit decision in a small fixture. A changed reference alone can make replies differ without conveying the change in meaning.

Recommendations grant no authority. By default Rob reviews and merges PRs.

## What supports the plan

See the [project record](project.json) or run `python3 -B loop.py --plan` for the observations and links behind each assessment.

### Explain what works today

The root and catalog guides in this checkout offer the same Windows launchers. Two catalog edits remain pending. Native Windows testing covers earlier revisions.

**Condition** A reader can follow the documented launch instructions for this checkout.

Revisit when a command, supported environment or user report changes the guidance.

### Resume work from the evidence

Previous assessment withheld until the evidence is reviewed.

**Condition** A worker resuming a task can reach the local evidence cited for a recorded result or see that the destination needs repair.

**Gap** Could a task still point to a missing or ambiguous section after the checkpoint passes?
  [Finding](docs/iterations/63-probes.md#original-check) · A renamed heading left the old checkpoint green while the cited passage disappeared. The historical finding and unrelated waits still stand.
  Resolve local evidence sections at the checkpoint and flag broken references when resuming a task.

Revisit when a change conceals a dependency, creates a misleading warning or affects a pending action.

### Let another workflow challenge the plan

A shared call helped workers find an earlier dependency. Showing the latest status too helped them drop a withdrawn requirement. The small histories also fit in three ordinary requests.

**Condition** Another workflow can challenge a plan using the original evidence and tell us which action should change.

Revisit when a real split changes what a consumer needs, a handoff loses a condition or an agent acts before the conditions hold.

### Reason about how the system behaves

A quotation can look like an original source. The mail audits now check which ranges arrived. A correct decision can still rest on replies that would be identical if the target changed.

**Condition** A worker can distinguish a test that reached the relevant state from a check that passed without reaching it.

Revisit when new evidence changes which sequence a test reaches, a warning survives a change to its cause or a worker misses an obligation.

## Other work

- **Can wait** [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · `adopt` · The two catalog edits and their shared check remain pending. Other work can proceed.
- **For information** [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · `placement` · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- **Can wait** [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · `pilot` · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · `field` · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.

Use the task ID with `python3 -B loop.py --task ID` to check one local handoff.
