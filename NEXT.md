# Simplex directs its own development

## What changed

Review found a way for an example to stand in for real evidence. We fixed it. In a separate shutdown exercise, workers caught a weakness in our scoring rule. Seeing one run succeed did not show that the test would catch the next failure.

[Evidence and limits](docs/iterations/64-shutdown.md) · [How to resume](AGENTS.md#one-local-turn)

## Operator decisions

No recorded decision is due now.

## Suggested work for agents

- **Let another workflow challenge the plan** On the next real change to a handoff, compare the action suggested by the issue, diff and tests with the action after consulting the recorded question. Count extra work and any missed obligation.
  We paid for repeated reviews of whole modules. We have yet to see whether keeping the question changes a later decision.
- **Reason about how the system behaves** For that change, check both what the latest run showed and which future failure the replacement check would catch. Keep a successful observation even if continuing protection is uncertain.
  Direct pointers accelerated this handoff. The saved question and challenge showed no separate advantage in this one example.

Recommendations grant no authority. By default Rob reviews and merges PRs.

## What supports the plan

See the [project record](project.json) or run `python3 -B loop.py --plan` for the observations and links behind each assessment.

### Explain what works today

The root and catalog guides in this checkout offer the same Windows launchers. Two catalog edits remain pending. Native Windows testing covers earlier revisions.

**Condition** A reader can follow the documented launch instructions for this checkout.

Revisit when a command, supported environment or user report changes the guidance.

### Resume work from the evidence

Workers can reach a cited passage at either revision. The checkpoint and quick lookups distinguish a real heading from a code example. A working link can still lead to an obsolete conclusion.

**Condition** A worker resuming a task can reach the local evidence cited for a recorded result or see that the destination needs repair.

**Answered** Could a task still point to a missing or ambiguous section after the checkpoint passes?
  [Finding](docs/iterations/63-probes.md#what-else-could-pass) · With only a fenced example the checkpoint now stops. Keeping the real heading as well passes. Changing a finding can no longer carry the earlier review through refresh.

Revisit when a change conceals a dependency, creates a misleading warning or affects a pending action.

### Let another workflow challenge the plan

Independent review found failures outside the original checks. A normal issue was enough to implement the first repair. The plan routed the finding once someone supplied it.

**Condition** Another workflow can challenge a plan using the original evidence and tell us which action should change.

Revisit when a real split changes what a consumer needs, a handoff loses a condition or an agent acts before the conditions hold.

### Reason about how the system behaves

All eight workers distinguished a successful shutdown from a test that would catch future failures once they saw the traces. Our scoring rule confused the two.

**Condition** A worker can distinguish a test that reached the relevant state from a check that passed without reaching it.

Revisit when new evidence changes which sequence a test reaches, a warning survives a change to its cause or a worker misses an obligation.

## Other work

- **Can wait** [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · `adopt` · The two catalog edits and their shared check remain pending. Other work can proceed.
- **For information** [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · `placement` · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- **Can wait** [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · `pilot` · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · `field` · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.

Use the task ID with `python3 -B loop.py --task ID` to check one local handoff.
