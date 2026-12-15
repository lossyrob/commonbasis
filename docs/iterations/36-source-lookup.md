# Finding work from an ordinary issue

15 December 2026 · [Implementation issue](https://github.com/lossyrob/simplex/issues/19) · [Handoff goal](https://github.com/lossyrob/simplex/issues/6)

## What the worker found

The previous readers had a task ID and an instruction to check sources. This time a fresh worker received the issue URL, an export of [main](https://github.com/lossyrob/simplex/tree/d970d02669d12c1d3536d87008278c728794e579), ordinary repository access and a request to record the first step before editing. The issue supplied a Windows example. It gave no internal ID or instruction to look for the recent change in how decision evidence is recorded.

The first proposal was to test the Windows thread against its cited comment, keep the repair separate from its successors and preserve open waits. The worker asked how much a goal match implies. They reported checking all three issues, the discussion count, instructions, local facts, plan, records and code. The implementation also found the additional study restriction introduced in [#18](https://github.com/lossyrob/simplex/pull/18). Looking up that section finds both the earlier whole-file result and the pending decision that depends on the restriction. Looking up the illustration follows only the whole-file path.

This was one worker using normal repository instructions, including Simplex. They reported about four minutes, six local probes and seven Git-dependent skips in the export. There was no additional human briefing. We cannot attribute the result to one input or infer how another workflow would perform.

## What the first implementation missed

A lookup of [the record check](03-local-loop.md#proposed-check-of-the-turn-record) found its own task but missed that changing it also changes the [parent section](03-local-loop.md#turn-37) supporting a commitment. A lookup of [the first pilot](../../feedback/discussion-1.md#first-pilot) found nothing, although a task cites the parent. The [source lookup](../design/observability.md#starting-from-a-source) now shares section boundaries with the content check. All six simple nested sections found below recorded section references at the starting revision led back to their parents. Duplicate titles remain ambiguous.

The Windows issue led to one direct citation and two successors with recorded results. The handoff issue returned no direct matches, even though five scoped observations at `d970d02` linked to it in prose. One is the instruction to check it at intake. This very note added another link to the issue. Treating every mention as a dependency would be misleading. Test whether these references help a reader without turning them into dependencies.

## What changed during review

The [issue update](https://github.com/lossyrob/simplex/issues/19#issuecomment-7738111451) linked the pending [PR](https://github.com/lossyrob/simplex/pull/20) and described the remaining problem. A second worker got the same issue and a fresh export of `d970d02`. Before editing they selected the pending head `4e68579`. They implemented the missing lookup in that version and rechecked against merged main `558fb3c`. Review had changed the scope of the count above, its observation and the plan. No implementation had to be redone. About three minutes reported. The issue explicitly linked the PR. This tests use of a visible handoff, leaving discovery of unlinked work open.

After the merge, the same comment recorded what was on main and what was still underway. A third reader proposed reviewing the follow-up instead of starting another copy. They identified the outstanding mention lookup, reproduced the missing result and left the original Windows repair alone. They reported about one minute, six GitHub reads covering three issues and seven comments, five local lookups and a separate PR check after a misleading search. The reader flagged the present-tense starting conditions in the original issue. We prefaced the original text with a link to the status comment. No Windows issue update or new verification claim followed.

## Where the exact evidence lived

The worker's candidate found [the earlier handoff](32-issue-handoff.md#what-reached-the-next-reader) in project observations. It missed the [Windows follow-up](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) behind an already completed task. There were links to the general thread, which did not answer that question.

The [lookup](../design/observability.md#starting-from-a-source) now checks Markdown already cited by tasks too. Looking up the follow-up returns the exact [native verification](03-local-loop.md#native-verification) as a lead. The passage has no separate reviewed digest. The handoff issue and its comment both find the earlier record without creating work. An unrelated URL, a similar issue number and a link outside a selected section stay quiet. The scan uses the checkout only. A silent or stale issue can still require live review.
