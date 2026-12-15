# Simplex directs its own development

## What changed

After the merge, only one of 37 checkpoints appeared in History. The reader now recovers all 37. The overview and review guide agree on which README changes landed and which two are still pending.

[Evidence and limits](docs/iterations/31-project.md#what-changed-the-work) · [How to resume](AGENTS.md#one-local-turn)

## What deserves attention

- **Let another workflow challenge the plan** On the next handoff, check which evidence reached the reader and whether their proposed action fits it.
  A reader may receive a file without the passage that changes the decision. Repeating a previous action can also be correct.

Recommendations grant no authority. Rob reviews and merges PRs.

## What supports the plan

### Explain what works today

The opening is on main. Both reader guides in this change distinguish the pending catalog edits from the original three suggestions.

Revisit when the opening, the claims it relies on or a reader’s experience changes.

- [Intent](docs/intent/conversation.md#u10) · Rob asked how statements describing Simplex could stay aligned as the project evolves.
- [Evidence](README.md) · The opening separates a collaboration goal from a working local checkpoint.
- [Evidence](docs/iterations/03-local-loop.md#turn-37) · The approved opening was applied locally. The two catalog proposals stayed separate.
- [Evidence](docs/design/overview.md#what-exists) · The overview distinguishes the current opening from the historical input and describes milestone planning.
- [Evidence](REVIEW.md) · The review guide identifies which edits remain pending.
- [Evidence](docs/iterations/31-project.md#what-changed-the-work) · The reader recovered 37 checkpoints. The live and historical replays still differ by the adopted opening.

### Resume work from the evidence

The project now carries the reason for deferring the log investigation. History follows changes through merges. A person still checks for pending and merged work.

Revisit when the objective, operating instructions or supporting evidence changes.

- [Intent](docs/intent/design-review.md#directing-development) · Rob authorized milestone work and useful Discussion #1 updates. Ready PRs target main. Rob approves and merges.
- [Evidence](docs/iterations/31-project.md#starting-point) · The only eligible proposal at fabc1d6 concerned verification notes that had already been moved.
- [Evidence](docs/design/overview.md#what-exists) · The overview distinguishes the current opening from the historical input and describes milestone planning.
- [Evidence](docs/iterations/31-project.md#merging-the-baseline) · After PR #4, the reader showed only checkpoint 37 even though Git retained the earlier history.
- [Evidence](AGENTS.md#one-local-turn) · The operating instructions now specify intake, bounded delegation and PR review by Rob.
- [Evidence](observe.py) · The reader follows the history of NEXT.md through merges.
- [Evidence](project.py) · The local planner can withhold an assessment when a linked source changes.
- [Evidence](docs/iterations/31-project.md#what-changed-the-work) · The reader recovered 37 checkpoints. The live and historical replays still differ by the adopted opening.

### Let another workflow challenge the plan

A reader can start with source locations alone or with scoped observations. We have yet to observe a fresh participant using them.

Revisit when a new reader misses a qualification, discovers an omitted source or reports unnecessary upkeep.

- [Intent](docs/intent/design-review.md#one-project-and-many-software-factories) · Rob described reading, contributing and running the processor as ways to participate.
- [Evidence](feedback/discussion-1.md#reusing-observations) · The discussion distinguishes a source being opened from a passage reaching the reader. Missing trace evidence leaves that question open.
- [Evidence](project.py) · The local planner can withhold an assessment when a linked source changes.

## Existing work

- [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) · The two catalog edits and their shared check remain pending. Other work can proceed.
- [Would the checkpoint catch a verification note attached to the wrong turn?](docs/iterations/03-local-loop.md#proposed-check-of-the-turn-record) · Deferred while we test recovery of project state. Revisit if a decision depends on a disputed record or the error recurs.
- [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) · Preparation can wait for review of the design and cost. Other experiments can proceed.
- [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) · Await an independent case from ordinary work. No action needed from Rob or delivery sessions.
