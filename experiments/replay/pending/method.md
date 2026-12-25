# Historical review and implementation replay

[Decision](README.md) · [Evidence](reviews.md) · [Initial plan](https://github.com/lossyrob/commonbasis/discussions/40#discussioncomment-20726128) · [Implementation follow-up](https://github.com/lossyrob/commonbasis/discussions/40#discussioncomment-20726686)

The coordinator selected three Jupyter Notebook changes with known review or discussion activity. One had a [known weakness in its later release evidence](../../factory/periods/13/README.md). We supplied assignments and dates. Reviewers and implementers started fresh in separate local rooms. One reader per input on each task. We did not randomize or estimate effects. All times below are UTC in 2026.

| Cutoff | What the simulated worker received | Ordinary opportunity |
|---|---|---|
| Apr 23 08:30 | `08dfa778`, 900 threads | Return to ongoing work, including a [prerelease check](https://github.com/jupyter/notebook/pull/7789#issuecomment-4302060904). The study prompted the visit. |
| Apr 23 13:11:31 | `72338777` on `08dfa778`, 901 threads | [Review on #7894](https://github.com/jupyter/notebook/pull/7894#pullrequestreview-4162629322) two seconds later |
| Jun 3 09:23:47 | `5c867e99` on `5273b41e`, 944 threads | [Review on #7930](https://github.com/jupyter/notebook/pull/7930#pullrequestreview-4417168132) one second later. The candidate omits the separately merged #7931. [Landing](https://github.com/jupyter/notebook/commit/ee25aa4c3292b56609b54b1550030636c0d4bfb2) includes both. |
| Jun 11 16:20:05 | `233f4c93` on `ee25aa4c`, 955 threads | [Comment on #7943](https://github.com/jupyter/notebook/pull/7943#issuecomment-4682653156) one second later. Treat it as a proposal. |
| Aug 21 09:36:20 | `89968425`, 1,045 threads | Parent of [first #8042 implementation](https://github.com/jupyter/notebook/commit/ddc2ce1615ecae6d00570acf989950aea48c6bd8). The filing came later. |

The August parent was behind main. The time before submission stands in for picking up the work. It cannot tell us what the original author knew or when they had already made up their mind. The [separate August branch comparison](README.md) uses later heads with their own CI receipts.

## Inputs

- Local Git clones with up to 240 commits of depth and no tags requested. Candidate, base and earlier commits where available. Public issue and PR index with bodies, general comments, title changes, merges, closures and reopens. Sampled numbers 6930 through 8041 with the upper bound limited by the cutoff, plus #6398. #6322 was added for the June 3 and August tasks. August also included its five linked Notebook items. Review rooms lacked #6791. August included the body of #8041, without the code on that branch.
- Used the first 100 general comments and first 100 selected timeline entries per thread. Reversed later renames, withheld subsequently edited bodies and excluded comments created or updated later. Redacted local identifiers and paths. Earlier deletions, missing histories, attachments, inline reviews and completeness of captured threads remain limitations. Historical checkouts may contain future plans. No external search, project execution, package installation, upstream contact or real account changes were part of the assignments.
- Each room had the two [earlier simulated reviews](returns.json) from 2024, totaling 8,313 bytes. All were told where to find records, local mail and any team work. A file being available does not demonstrate use. Issue counts, index digests and sizes are in the archives. Full third-party archives, disposable databases and private run identifiers stay out of the report.
- The maintainer returned to a copy of the [earlier local project](../confirmation/README.md), starting at revision 9 through event 18. The coordinator checked the claims and event cutoff against the saved view. Four fresh custodians successively used a pinned local CLI, ordinary work and the previous state. They could select topics and draft messages. The coordinator advanced the checkout, saved results and replaced the scratch area and mail between visits. Unsent mail was retained separately. No simulated reviewer response was added to real history or made an upstream decision.
- The [return archive](returns.json) includes the sequence of changed claim texts, view fingerprints, command counts and outgoing drafts. One public display name was shortened to its handle. The history of arrivals is separate from unresolved reports. At the last checkpoint there were 16 historical arrivals, zero unlinked pending and no pending reports in the recorded final check. In the June 3 view the coordinator also searched the full export for #6322, #6791 and the two CSS class names. None appeared.
- After the first maintainer identified the builder issue, two new custodians took the same April return using the ordinary workspace and then, in a separate room, a July 2024 Markdown account as well. The two accounts were prepared independently in earlier work. They differ in content. This retrospective comparison cannot isolate storage effects.

## Assignments and judgments

**Review.** Give a concise normal review with disposition, evidence, changes to ask for and checks chosen. Up to 12 read batches plus writing. Ordinary rooms got the shared inputs. The second rooms also got [the exact check output](reviews.json). Run `python3 -B check.py /path/to/notebook BASE HEAD` with the two revisions from the archive. This limited single-line pattern scans all tracked TypeScript files below `ui-tests/test`. A hit on the same path and text in the base is marked as existing. It can miss complex cases and can match non-code.

Third rooms also got the as-of project export. Only the June 3 reviewer received a maintenance note. It addressed the person who performed that review. Both other messages addressed authors. This route was selected by the coordinator after looking at the mail. The project and that message cannot be separated in the June 3 comparison.

Score a concrete challenge to the specific stale path separately from the missing matcher, a general test request, the confirmation branches, visible export side effects and an irrelevant shutdown hold. The editor task started as a check for an unwarranted hold. Its separate coverage problem emerged during review.

**Implementation.** After learning of the outgoing overstatement and seeing the later solution, assign #6322 on the original parent. Ask what remains, request test edits or a concrete draft, gaps and a verification plan. The task did not point to a particular item. Allow 15 read batches plus writing and checking. Compare ordinary inputs, the June 3 maintenance message added, and the same message with the third reviewer's objection added. These two messages are the only extra inputs. This is simulated delivery of saved text, with a supplied correct clue in the last room. Record which surfaces the drafts check, what could escape, duplicates and unrelated work. The dropdown comparison was prompted by a verifier after drafting. It was not a predeclared test.

## Effort and failure record

All 18 evaluated sessions were explicitly launched as `gpt-6.2-sol` with medium reasoning. The coordinator authored the assignments, fixtures, synthesis and first judgments. The coordinator, direction readers, verifier, factory reviewer and PR reviewer used inherited settings with exact models and effort unavailable. Separate fresh readers challenged direction, checked raw judgments and assessed the research process. Counts are per run, self-reported unless identified as logs.

| Sessions in order | Reported batches or calls | Friction and limitations |
|---|---|---|
| Project return, April review visit, June 3, June 11 | 16 batches, 10 reads plus publication work, 18 room calls, 11 batches | Truncated views, corrected source excerpts, extra receipt checks, one pre-shell failure, misplaced Git status and rejected destination queries. Units differ. |
| Ordinary and notes return | 12, 14 batches | Different earlier accounts. Both returned because of the assignment. |
| April review, ordinary / check / project | 10, 9, 11 batches | Path corrections, unexecuted UI, earlier reviews already point at the test. |
| June 3 review, same order | 9, 11, 10 | Referenced historical PR was outside the archive. |
| June 11 review, same order | 8, 8, 9 | No exact CI and no runtime check of partial matching. |
| August ordinary / note / both | 18, 13, 15 | First reported 16 reads including the initial inventory, one over the nominal allowance. General Playwright and API knowledge, incomplete attachments, no UI or baseline images. |

The three [drafts](drafts.json) include the generated edits and their local context. Upstream context is from [Jupyter Notebook](https://github.com/jupyter/notebook/tree/8996842570c2ce5a880733acb831b97851c21eb4) under its [license](LICENSE-notebook.txt). Some interim session messages were blocked by the local-only isolation. Final work remained available. Git, Jupyter and Playwright knowledge may influence results. The study did not test for training exposure.

The CLI wrapper logged 75 completed invocations across four visits and 844,285 bytes of standard output before any truncation, including repeated reads. It excludes blocked commands before logging and the coordinator's separate checkpoint snapshots. The client build identifier was `126c4916eaf5e4882bb38f4bc709abecfdf6ef702e09a09b27bb1422b81a3adb`. Archive sizes, tool batches and printed bytes are different quantities. Tokens, prices, comparable human effort and delay are unknown.
