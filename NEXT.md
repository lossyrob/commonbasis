# Local turn 8 - paused

Stopped after one wave with 2 of 2 slots used. No follow-on work started.

- **intent** - The README draft covers maintenance but leaves out how the team improves its reviews - [evidence](docs/iterations/05-readme-intent.md)
- **omissions** - Designed a blind comparison of two ways to find an unstated requirement - [evidence](docs/design/omissions.md)

## What needs attention

- **Can wait** · [Is a working demo enough to recommend both README edits?](experiments/alignment/passages.md#what-a-reader-is-being-promised) I recommend checking each sentence separately. The current checker stays in place until you decide.
- **Can wait** · [Is the proposed discovery study worth preparing?](docs/design/omissions.md#what-to-compare) The design is ready. No cases have been prepared and no reviewers have started.
- **For information** · [Did a more structured review catch more release blockers?](feedback/discussion-1.md#provisional-evaluation) A checklist didn’t improve detection in either small pilot. The scores are provisional. No sign-off requested.

## Proposed next turn

One wave with a limit of 2. Only the following work is proposed.

- **reuse** - [Which past results can we reuse after a change of build?](experiments/alignment/recovery.md#where-the-best-result-fails) Compare repeating all checks with reusing results that still apply. Include one valid result, one needing a new run and one whose relevance is unknown. Challenge reuse with a restriction arriving partway through work and a later correction. Count misses and unnecessary repeats. Leave the checker unchanged.
- **reconsider** - [Did a finding fail to reach a decision, or did the evidence behind it change?](docs/design/agent-protocol.md#pick-up-the-work) Construct two cases with the same visible outcome. Test which records tell us whether to restore a missing connection or reassess an old conclusion. Return the smallest useful distinction and what would still be uncertain.

Stop when each item has evidence or a recorded blocker. Leave unused slots empty. Verify, refresh this report and ask before continuing.

## If the pause were lifted

**4 ready now**. The forecast takes up to 2 at a time in queue order, assuming success, unchanged authority and no new findings.
Wave 1 is the proposed turn above.

### Wave 2

- **evaluation** - [Did a more structured review catch more release blockers?](feedback/discussion-1.md#provisional-evaluation) (ready now)
- **versions** - [Can we catch changed evidence without reopening harmless rewrites?](experiments/alignment/receipts.md#which-decisions-should-reopen) (ready now)

### Still waiting even if all eligible work succeeds

- **adopt** - [How Simplex checks two proposed README edits](experiments/alignment/passages.md#what-a-reader-is-being-promised) - The checker and README stay as they are. Other experiments can proceed.
- **pilot** - [Prepare a blind comparison of release reviews](docs/design/omissions.md#what-to-compare) - Preparation can wait for review of the design and cost. Other experiments can proceed.
- **field** - [Do the two review questions change what an investigator does?](experiments/alignment/coverage.md#where-both-checks-go-quiet) - Await an independent case from ordinary work. No action needed from Rob or delivery sessions.

Forecast based on [recorded work](work.json). See the [operator checkpoint](docs/iterations/03-local-loop.md#operator-checkpoint).
