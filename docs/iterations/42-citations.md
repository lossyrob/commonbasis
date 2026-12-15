# Did another passage change the decision?

**The readers agreed on what was verified. Their first actions differed on a repeat.** Finding other citations helped locate a qualification in one case. The ordinary work lookup already pointed to the result in the other. Choose which question to ask first.

* Which work could this change affect? Start with `--source`. It follows recorded work and can lead to successors.
* Which other parts of this file are cited? [List the citations and read a chosen passage](../design/observability.md#reading-another-passage). These commands add no task links or new stored index.

## A correction can have two effects

The [guide correction](41-annotations.md) replaced the support for an assignment and a remedy at the same time. In the live project, recording each individual sentence would add maintenance. Try the existing section boundaries first.

In a test project, changing a neighboring section changed the file digest. The untouched passage retained its text and digest. Two observations of the edited section had different reviewed versions. One was current and the other still needed inspection. The tool reports both. Task references carry no reviewed version of their own. A duplicate heading or missing body withholds the passage. Nothing in these lookups settles an open decision.

The current checkout gives a common version to inspect. A citation can predate it. The tool cannot establish that two past writers used the same revision or that every relevant passage was cited.

## Two readings of two questions

Four fresh sessions saw an index generated from either the existing work lookup or the new citation list and could open at most two recorded passages from the same file. The coordinator logged requests and UTF-8 output sizes including formatting. Each pair used one local snapshot of its source file. The compared indexes differ in purpose and contents. These familiar questions and limited commands do not reproduce an unconstrained workflow.

| Starting note | Index | Index bytes | Additional opens in order | Total bytes |
|---|---|---:|---|---:|
| Archive repair | Work | 1,584 | Native verification, archive repair | 5,473 |
| Archive repair | Citations | 2,616 | Archive repair, native verification | 6,505 |
| Issue handoff | Work | 1,916 | Handoff, section list, evidence by revision | 8,022 |
| Issue handoff | Citations | 847 | Handoff, evidence by revision | 6,813 |

**Should we chase the original Windows request?** Both readers found [the native result](03-local-loop.md#native-verification) for the [repair](03-local-loop.md#archive-repair) on `901218a` and distinguished the later refresh check at `35e4d65` from any claim about today. The work lookup already supplied the reference via a successor. Listing eight cited passages added 1,032 bytes here.

**Which revision did the native test cover?** Starting from [the handoff](32-issue-handoff.md#what-reached-the-next-reader), both readers found [the qualification](32-issue-handoff.md#which-evidence-supports-which-decision). The native observation for `07e4cf5` differs from the local check of `eed2ec5`. Both would check for newer evidence and prioritize replay if verification were needed. In this pair both could request a section list. The work lookup lacked the adjacent reference. Its reader recovered it with that extra call. The citation list saved 1,209 bytes and one open.

## Rechecking changed inputs

The table describes the first four readings. Rebuilding the supplied files after updating the project observations exposed two temporary warnings in the issue handoff's work index. The new code in project.py and loop.py still needed review at the first reading. Reconciling the observations removed 238 bytes even though the cited file had stayed identical.

Two more fresh sessions repeated that pair. The work index was now 1,678 bytes (7,784 total). The citation index and total were unchanged (6,813 total). The savings fell from 1,209 to 971 bytes. Both readers again opened the two passages in order. Only the work reader needed the intermediate list. Both identified the native and local revisions. **The work reader would check for newer evidence first. The citation reader proposed running the native test immediately.** The latter could duplicate an existing check. One repeat cannot attribute that difference to the method. We appended this result to the same discussion update.

Output size measures text delivered. It does not measure attention or time. No reader reported a leaked answer. Neither independence nor improvement in actual decisions was established. Keep optional access and the existing default.

## What to follow next

The [latest discussion observation](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20431287) asks which records entered and left a limited view. In [the edited dispatch example](40-reading-budget.md), the displayed prior result V displaced replacement N while configuration P stayed. In the handoff pair, ordinary navigation recovered the missing passage. The [reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20431561) shared both outcomes and the replay limits. No study or release decision changed.

A [late observation about stale questions](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20431572) changes the next test. A new reply can answer a question while every source cited by the earlier assessment stays identical. Our [issue history](39-handoff-replay.md#which-world-did-the-worker-see) supplies a local example. At 14:21:32 the issue said no implementation was pending. At 14:21:45 the same issue body was still available, alongside a new PR and its reference to the issue. Checking the old body alone could never reveal that change.

Start with that addition. Compare reopening the thread and pending work on each arrival with explicitly recording the question and its scope. Include a reply that changes nothing. Check what each reader would do first, how much they read and whether anyone prematurely closes a still-open obligation. Then contrast a correction to a cited passage. Keep the dated assessment and its original support intact. A new record justifies checking relevance. Only its content and scope can settle the question.
