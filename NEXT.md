# Simplex directs its own development

## What changed

With an earlier note, Sol medium explained the test and chose the right action in all eight cases. After a second look, search alone reached six or seven. All eight implementers made the right change in a small exercise with exact locations, with or without a note.

[Evidence and limits](docs/iterations/60-sol-workers.md) · [How to resume](AGENTS.md#one-local-turn)

## Operator decisions

No recorded decision is due now.

## Suggested work for agents

- **Let another workflow challenge the plan** On unseen issues, compare ordinary search with showing both the reason for a connection and the latest status. Include a case where a newer update cancels the earlier reason. Check whether the first action changes and count unnecessary interruptions.
  The method match was tried after seeing a miss. We have yet to show that retaining the earlier reason helps a worker when the latest update omits or contradicts it.
- **Reason about how the system behaves** Give Sol medium an unfamiliar change with a dependency outside the named files. Compare search, verified locations and those locations plus a reason tied to its revision. Check the patch, tests, unnecessary changes and claims about the past.
  The explanation and exact locations traveled together in the historical notes. In the coding task we named every relevant file. We have yet to show when the reason helps a worker discover or fix a distant dependency.

Recommendations grant no authority. By default Rob reviews and merges PRs.

## What supports the plan

See the [project record](project.json) or run `python3 -B loop.py --plan` for the observations and links behind each assessment.

### Explain what works today

The root and catalog guides in this checkout offer the same Windows launchers. Two catalog edits remain pending. Native Windows testing covers earlier revisions.

Revisit when a command, supported environment or user report changes the guidance.

### Resume work from the evidence

Workers can now recover the actual cited text at either revision as well as compare incoming references. The wording of a claim can change independently. Live status and authority still need checking.

Revisit when a change conceals a dependency, creates a misleading warning or affects a pending action.

### Let another workflow challenge the plan

The project later linked a consumer timeout to a shutdown issue under a different title. The older report explained the shared mechanism and the latest notice reopened the issue. Both matter to an engineer deciding where to start.

Revisit when a real split changes what a consumer needs, a handoff loses a condition or an agent acts before the conditions hold.

### Reason about how the system behaves

Workers can act correctly without explaining what has changed. Sol handled a small recording interaction given precise locations. Readers with earlier notes more often explained corrected tests. All patches passed with or without the earlier reason.

Revisit when new evidence changes which sequence a test reaches, a warning survives a change to its cause or a worker misses an obligation.

## Other work

- **Can wait** [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · `adopt` · The two catalog edits and their shared check remain pending. Other work can proceed.
- **For information** [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · `placement` · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- **Can wait** [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · `pilot` · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · `field` · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.

Use the task ID with `python3 -B loop.py --task ID` to check one local handoff.
