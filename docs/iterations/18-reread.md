# A link tells you where to start reading

14 December 2026 · Crank 24 · Second of two authorized investigations

**For this short source, review the changed document before reusing its advice.** The linked passage missed a new lead elsewhere in the same file. Reading the whole document caught both placements. That took four reviews instead of two. Most of the text had already been read.

The practical question was whether to schedule a rollback test. A witness reporting another run is a reason to find its result first. That keeps the test unverified and changes what someone should do next. A timestamp edit leaves the original instruction alone.

## What the two readers could see

At [the first stale handoff](17-trace.md#where-the-correction-stopped), I started four independent copies from the same [source](../../experiments/alignment/reopen.md) at `7ea68b9`. I placed each of the [two clarifications](17-trace.md#what-a-reader-actually-saw) in the cited section and, separately, under a new heading at the end of the document. The text of the handoff stayed fixed.

For each strategy, compare the relevant text with its reviewed version. If identical, reuse the earlier instruction to arrange a test. Otherwise read the changed section or document and judge the action. “Find” below means look for the missing report before scheduling another run.

| Independent edit | Right first step | Check linked passage | Check whole document |
|---|---|---|---|
| New lead in cited section | Find | Find | Find |
| Same lead elsewhere | Find | **Arrange, missed lead** | Find |
| Time edit in cited section | Arrange | Arrange after review | Arrange after review |
| Same time edit elsewhere | Arrange | Arrange without review | Arrange after review |

**The unchanged link was a poor reason to reuse the earlier instruction.** In the missed case the cited text still said R87 was the only run. The newer paragraph challenged just that part. R87 still covers Bay.note, the same-build passes stand and there is no verified Harbor.note rollback result in any branch.

## Cost of catching one more change

| Across four updates | Linked passage | Whole document |
|---|---|---|
| Wrong next actions | 1 | 0 |
| Reviews, including those that changed nothing | 2 | 4 |
| Reviews with no change in action | 1 | 2 |
| Earlier text read again | 254 bytes | 8,648 bytes |
| Total text presented for rereading | 556 bytes | 9,300 bytes |
| Starting text compared each time | 127 bytes | 2,162 bytes |

The wider check bought one recovered lead at the cost of one extra useful review and one extra review of a harmless edit. Just 652 bytes of the 9,300 were new. Reviewing only the additions could lose essential context. That figure describes the opportunity, not a tested reading strategy.

Both approaches need a way to identify the previously reviewed version and the action it supported. Both compare four revisions. The narrower one must also resolve a section boundary. A continuing reviewer would need to mark two reviewed changes for the passage or four for the document. Either would need to update the instruction once in each branch where it found a lead. No new fields, routine or handoff edits were introduced.

Run `python3 -B experiments/alignment/reread.py` with the pinned local history. The script checks the unchanged handoff, which reviews fire and the UTF-8 text sizes. Both comparisons use the full file to obtain their inputs. Counts exclude the shared starting handoff, initial reading, setup, machine input and navigation. I judged the suggested actions against the source. There were no independent readers, time measurements or real editor tests. Four constructed cases cannot establish a general miss rate or a safe boundary across files.

## How the pair went

Cranks 23 and 24 used one approval, two recorded checkpoints and no mid-pair request. One approval interruption was avoided. The first archive rehearsal needed repeating with history for seven checks. No finding or design work was redone because the pause was deferred. I see no point where earlier operator input would have changed the comparison.

There is one immediate choice, whether to try another bounded pair. The older README and study decisions can still wait. Rob's assessment of whether this report was easy to review matters before increasing the size of a block. I recommend another pair before considering three.

## Proposed next crank

**25 · Can a reader start with the changes and still recover the right action?** Use the real personal [post-pause clarification from Crank 20](03-local-loop.md#turn-20) in local history. Compare the change and its immediate context with full documents as of that update. Check what the reader needs to know to alter the planned work, preserve the limits of the evidence and avoid duplicating an earlier check. Count reading and missing context. Use the later record only to check the result. Report if the case cannot distinguish the approaches. No new work-side material, default or publication.

## Conditional second crank

**26 · Can one correction reach both readers?** Only if 25 establishes a specific change to the work with a checkable source, replay its delivery in disposable copies. Compare what the next agent reading the pause report and Rob opening the overview receive. Use the existing places for recording a correction and updating a proposal. Find the fewest edits that give both readers the right action and keep the earlier decision recoverable. Check a repeated notice for duplicate work. Stop before changing live behavior, adopting a rule or reaching out.

This is a proposed second trial using the [same stop conditions](16-reopen.md#when-to-pause). If the earlier material is ambiguous, inaccessible or calls for a different design decision, stop after 25.
