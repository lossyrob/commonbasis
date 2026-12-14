# Local turn 7 - paused

Stopped after one wave with 2 of 2 slots used. No follow-on work started.

- **recovery** - In simulation, a completed review hid the need to check a new build - [evidence](experiments/alignment/recovery.md)
- **scope** - Removing the build numbers made a required retest disappear - [evidence](experiments/alignment/build_scope.md)

## What needs attention

- **Can wait** · [Is a working demo enough to recommend both README edits?](experiments/alignment/passages.md#what-a-reader-is-being-promised) I recommend checking each sentence separately. The current checker stays in place until you decide.
- **For information** · [Did a more structured review catch more release blockers?](feedback/discussion-1.md#provisional-evaluation) A checklist didn’t improve detection in either small pilot. The scores are provisional. No sign-off requested.

## Proposed next turn

One wave with a limit of 2. Only the following work is proposed.

- **intent** - [Does the proposed README explain how Simplex learns and maintains completed work?](docs/intent/design-review.md#learning-how-to-reason) Compare the proposed opening with Rob’s stated goals. Recommend wording or explain why the existing proposal is sufficient. Leave the README and trial inputs unchanged.
- **omissions** - [Can a reviewer find a release requirement nobody thought to write down?](docs/design/overview.md#candidate-design) Design a comparison with ordinary review. Specify how an independent reviewer would score discovery without giving away the missing requirement. Stop at the design and keep the work-side evaluation separate.

Stop when each item has evidence or a recorded blocker. Leave unused slots empty. Verify, refresh this report and ask before continuing.

## If the pause were lifted

**6 ready now**. The forecast takes up to 2 at a time in queue order, assuming success, unchanged authority and no new findings.
Wave 1 is the proposed turn above.

### Wave 2

- **reuse** - [Which past results can we reuse after a change of build?](experiments/alignment/recovery.md#where-the-best-result-fails) (ready now)
- **reconsider** - [Distinguish missing delivery from stale support](docs/design/agent-protocol.md#pick-up-the-work) (ready now)

### Wave 3

- **evaluation** - [Did a more structured review catch more release blockers?](feedback/discussion-1.md#provisional-evaluation) (ready now)
- **versions** - [Can we catch changed evidence without reopening harmless rewrites?](experiments/alignment/receipts.md#which-decisions-should-reopen) (ready now)

### Still waiting even if all eligible work succeeds

- **adopt** - [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) - The checker and README stay as they are. Other experiments can proceed.
- **field** - [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) - Await an independent case from ordinary work. No action needed from Rob or delivery sessions.

Forecast based on [recorded work](work.json). See the [operator checkpoint](docs/iterations/03-local-loop.md#operator-checkpoint).
