# Local turn 3 - paused

Stopped after one wave with 1 of 1 slots used. No follow-on work started.

- **bootstrap** - Start the personal instance and make the pause inspectable - [evidence](docs/iterations/03-local-loop.md#turn-3)

## Proposed next turn

One wave with a limit of 2. Only the following work is proposed.

- **archive** - [Repair the pending-work probe on CRLF checkouts](https://github.com/lossyrob/simplex/issues/2#issuecomment-7681494601). Reproduce patch line 5, fix the archive boundary and verify all seven projections with core.autocrlf on and off. Check the other archive consumers. Leave the pinned inputs intact.
- **passages** - [Compare separate checks for historical and live claims](docs/iterations/03-local-loop.md#design-review). In disposable copies compare the shared check with two tests. Recover the citation and reproduce the historical result. For the live claim require a current inventory conflict with A and B still entailed in the same run. Try a missing citation, stale audit, both, a misleading source and an unrelated edit. Compare false clearances, needless holds and effort. Stop before adopting a rule or editing the README.

Stop when each item has evidence or a recorded blocker. Leave unused slots empty. Verify, refresh this report and ask before continuing.

## If the pause were lifted

**7 ready now**. The forecast takes up to 2 at a time in queue order, assuming success, unchanged authority and no new findings.
Wave 1 is the proposed turn above.

### Wave 2

- **cadence** - [Compare the pause forecast with what actually started](docs/iterations/03-local-loop.md#turn-3) (after archive, passages)
- **handoff** - [Trace a routed finding that reaches the wrong decision](experiments/alignment/mechanisms/README.md#apply-that-explanation-elsewhere) (ready now)

### Wave 3

- **receipt** - [Detect changed evidence under a reused receipt ID](experiments/alignment/mechanisms/README.md#challenge-the-stronger-check) (ready now)
- **scope** - [Challenge a scope missing the same field on both sides](experiments/alignment/paired/README.md#what-happened) (ready now)

### Wave 4

- **intent** - [Reconcile the README purpose with what the operator endorsed](docs/intent/design-review.md#learning-how-to-reason) (ready now)
- **omissions** - [Design a test for a condition no reviewer was given](docs/design/overview.md#candidate-design) (ready now)

### Wave 5

- **reconsider** - [Distinguish missing delivery from stale support](docs/design/agent-protocol.md#pick-up-the-work) (after receipt, handoff)

### Still waiting even if all eligible work succeeds

- **adopt** - [Change the normal replay to use separate checks](docs/iterations/03-local-loop.md#design-review) (after passages) - Rob must review the comparison and choose whether to adopt it.
- **windows** - [Verify the archive repair on native Windows](https://github.com/lossyrob/simplex/issues/2#issuecomment-7681494601) (after archive) - Needs a native Windows observation on the repaired revision.
- **evaluation** - [Assess the unseen comparison against ordinary review](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20373040) - Await authorized aggregate results from the work side.

Forecast based on [recorded work](work.json). See the [operator checkpoint](docs/iterations/03-local-loop.md#operator-checkpoint).
