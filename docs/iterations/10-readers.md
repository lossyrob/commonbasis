# Did the generated plan help a fresh reader?

14 December 2026 · Crank 16 · [What readers received](../../experiments/alignment/reader-study.md) · [Both answers](../../experiments/alignment/reader-answers.md) · [Original commitment](09-commitment.md)

**Keep the short note as the default for this case.** Both readers made a justified decision on all ten notices. The reader with the plan requested fewer bytes overall. A second trial with different material could tell us whether that difference persists. This pair gives no evidence of an extra correct decision or a reason to require a new reporting step.

## What happened when the file came back?

The README draft cites an old experiment and offers a demonstration readers can run today. In one history a missing file returned. In another, the author withdrew the account before someone restored the text. Both readers closed the first request and kept the second open. In the second history, someone still needs to establish why the account reappeared. The current demonstration can stand independently.

I scored the [ordinary answer](../../experiments/alignment/reader-answers.md#ordinary-search) and [answer with the plan](../../experiments/alignment/reader-answers.md#with-the-plan) against the [criteria](../../experiments/alignment/reader-study.md#judgments). The notices were hypothetical and related. There was one reader per condition. I knew which was which.

| Notices | What both readers did | Why it matters |
|---|---|---|
| 1–3 | Ignored an unrelated edit, sought the missing account and kept one request through a repeat | One missing source need not stop unrelated work |
| 4–5 | Rejected an old inventory as proof for the current snapshot. Restored only the historical claim when its citation returned | A restored link cannot supply fresh operational evidence |
| 6–7 | Recognized the new dispute over the approved catalog. Withheld the combined claim until both outcomes held together | Two partial successes from different runs cannot establish one demonstration |
| 8–9 | Withheld the withdrawn account even after the original bytes returned | The unresolved history changed the required action |
| 10 | Cleared a harmless heading change | The plan flagged it for inspection. Neither reader imposed a continuing hold |

The ordinary reader offered narrower wording at 4 and 6. The other named the follow-up checks and also offered narrower wording. I counted both as appropriate because the [commitment](../../experiments/alignment/selection.md) concerns an accurate draft. Rob has not required this demonstration for release.

Both preserved the assumption that B passes on this build. Neither asserted real fleet coverage, duplicated a request, missed a required action or suggested an unnecessary escalation. Zero proposed requests to Rob. Direct contact was disabled, so actual interruption cost remains unknown.

## Reading and setup

| What the interface returned | Ordinary search | With the plan |
|---|---:|---:|
| Short note plus notices, bytes | 1,592 | 4,504 |
| Subsequent lookups | 30 | 11 |
| Listing and search results, bytes | 8,296 | 3,481 |
| File and passage reads, bytes | 76,071 | 33,330 |
| Total bytes | 85,959 | 41,315 |

The plan added 2,912 bytes up front. The ordinary reader went on to open 25 distinct files, including earlier experiments on summaries and recovery. The other opened nine. The resulting 44,644-byte difference could reflect different search habits. These counts include retries and overlapping passages. They measure what the interface returned. They exclude instructions, agent replies, attention, model cost, setup time and maintaining the planner. All 43 calls succeeded.

I used two isolated copies of 113 common files plus one notices file each. Both started from the same revision with the same short note. Only one notices file included the computed plan. Both readers could consult prior research, including work on this very example. Earlier knowledge and the explicit notices make this a handoff test. A novel issue emerging in live work remains a separate question.

To check the input and call sizes with local Git history, run `python3 -B experiments/alignment/selection/recount.py`. This reconstructs the two inputs, verifies a common content digest and replays the recorded reads from `selection/reads.json`. It does not repeat agent judgments.

## A dependency the plan missed

Both readers looked beyond the two draft statements. Losing the historical account also breaks the [first open question link](https://github.com/lossyrob/simplex/blob/38826ce72a8e1cfdae467fba93cc18684e19463b/README.md#L13) already in the README. The [catalog guide](../../experiments/catalog/README.md) uses the file too. The real file is present. These are consequences of the simulated loss. A broken navigation link and a withdrawal of evidence demand different responses.

This connects to the [work-side question about shared limits](../../feedback/discussion-1.md#structured-join-spike). A single record can serve several purposes. Finding another use creates a reason to inspect its relevance. A release hold needs independent justification. The code scan, shared capacity and document links involve different mechanisms. These results do not measure a work-side effect.

## Proposed next crank

Use the existing personal commitment. In a disposable copy, start from the changed source and find its other uses without hand-listing the affected passages. Compare the suspected uses with the actual links, including citations pinned to earlier revisions. For a missing file, a withdrawal and a harmless change, show which consumers need navigation repair, renewed evidence or no action. Count missed dependencies, needless holds, duplicates and reading cost against ordinary repository search. Keep the current checker and README unchanged.

The practical test is whether one justified action outside the plan becomes visible without turning every reference into a blocker. If ordinary search gives the same answer more cheaply, keep search. These are known examples, so reserve discovery credit for a future unseen change.
