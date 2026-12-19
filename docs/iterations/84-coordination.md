# Who keeps work aligned when the project changes?

19 December 2026 · [Research results](../../experiments/replay/direction/README.md) · [Issue #84](https://github.com/lossyrob/simplex/issues/84) · [One project, many factories](../intent/design-review.md#one-project-and-many-software-factories)

**Rob's direction.** A software factory needs to maintain and communicate a shared understanding across concurrent work. That includes intentions at different levels of commitment and detail, design choices and their implications, implementation, verification, rollout and what happens afterward. Rob's hypothesis is that Simplex can do this most efficiently. The comparison is open.

## Where the pilot supplied the answer

Five [Strimzi combinations](../../experiments/replay/historical/operator/README.md) passed both test suites while reporting the wrong release. The coordinator selected a warning, found the other owner and delivered an assignment. [Both recipients](../../experiments/replay/historical/operator/repair/README.md) fixed their copies. This answers a question about repair after delivery. An equally good result was possible with no ability to find the owner or deliver a warning.

Our own plan exposed the same gap. [Three planners](../../experiments/replay/direction/planners/README.md) found the proposed repeat when asked to inspect pending work. Someone still had to change the assignment. The [independent reviews](../../experiments/replay/direction/README.md#what-we-chose-to-stop) changed priorities within the pilot. The original [question](https://github.com/lossyrob/simplex/issues/84) still favored a measurable action by one engineer. After [the six research PRs landed](https://github.com/lossyrob/simplex/blob/d2e96c9e59f829e7f1a880e8d462717c5ba932ac/NEXT.md), the checkpoint passed. Both suggestions were conditional Kafka follow-ups. Neither advanced the design of the coordination process.

## What to choose next

**Proposed deliverable.** Describe what the factory must maintain from intent through design, concurrent changes, verification, rollout and feedback. At each transition, identify the source and version, what is proposed or committed, who can decide, who learns of a change and how to check the resulting action. Distinguish a firm but vague requirement from a detailed proposal. Identify the work currently left to a person, the work v0 could support and the gaps.

Use this integration as a reality check. One independent reviewer exposed a checkout problem affecting five studies. The [repair in #85](https://github.com/lossyrob/simplex/commit/47d4ab10a42183d8a17103110927edfd34d5a07e) protected the original text bytes and specified UTF-8 where needed. All 342 tests passed on macOS with ordinary and Windows-style checkouts. Who recognized that one fix could cover five proposals, held the affected merges, and verified the combined result? Today a coordinator and reviewer did that work. The integration exercised only part of the lifecycle.

For a rollout scenario, suppose a migration design assumes old and new deployments can run together. Both pass separate capacity checks. A rollback decision makes overlap mandatory. Nothing in either test has changed. Who finds the assumption, revises the design and pending work, and gets the joint check to the release owner before rollout? What remains valid for an unrelated deployment? What evidence after rollout would reopen the decision?

Follow implications in both directions. Start once from an owner’s decision and once from an unexpected observation. Check what appears in the existing tracker and what a fresh session can recover. A message sent, a plan changed and behavior verified are distinct outcomes. The [v0 handoff](../design/shared-project.md#what-must-survive-a-handoff) covers part of this path.

Compare against a team keeping ordinary issues, designs, pending changes and checks current to the same standard. Count work on both sides, including finding connections, repeatedly rebuilding context, interruptions, delayed discovery and rework. Keep a separate search for omitted obligations. The shared view itself can be incomplete.

## Queue after integration

- Retire additional named-caller comparisons and prepared scheduler warnings. Reopen for materially different exposure or a missed consequence. Keep the proposed [v0 handoff](../design/shared-project.md#first-build-and-handback) for a compatible implementation. [#80](https://github.com/lossyrob/simplex/issues/80) keeps its engineering owner.
- Treat the [two-owner comparison](https://github.com/lossyrob/simplex/issues/84#issuecomment-7865982405) as an opportunity during real work. Design can proceed while we wait. Use direct navigation as a control if retrieval fails. Revisit the [mixed timestamp case](../../experiments/replay/pilot/shift/README.md) only if a contract or live input requires it.
- Set aside the [fictional release study](../design/omissions.md#what-to-compare) and the [two review questions](../../experiments/alignment/coverage.md#where-both-checks-go-quiet) as standalone assignments. Reuse them if a concrete coordination decision depends on them. Neither study is marked complete. The pending README edits and historical record check keep their existing waits.
- The original [tracker handoff](https://github.com/lossyrob/simplex/issues/6#issuecomment-7723222524) and [source lookup](https://github.com/lossyrob/simplex/issues/19#issuecomment-7738111451) have results. Retire those assignments while retaining the underlying interoperability commitment. The [Windows report](https://github.com/lossyrob/simplex/issues/2#issuecomment-7723199756) has earlier native evidence. Recent checkout tests on macOS do not certify a current Windows build.
