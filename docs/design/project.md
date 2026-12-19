# How the project plan works

[Why we changed direction](../intent/design-review.md#directing-development) · [First use](../iterations/31-project.md) · [Current plan](../../NEXT.md)

## Start from a question

What work still deserves doing, given this checkout, the operator's intent and the evidence available now? A participant can read the plan, contribute a source and a sentence, or maintain the assessment and recompute the plan. The coordinating agent performs the interpretation. The local commands only compute when invoked.

- **Read independently.** Start from the ordinary project sources for an unassisted reading. For locations alone use `python3 -B loop.py --references`. For selected observations, use `python3 -B loop.py --facts`. This shows observations, scope, reviewed and current fingerprints and any change. It omits the separate assessments and suggested actions. Selections, wording and underlying documents can still influence a reader. These options provide no isolation.
- **Inspect the proposal.** Run `python3 -B loop.py --plan`. This runs the local checks and previews a recommendation without overwriting the saved plan. Compare your reading. Before acting check current instructions, the branch, incoming changes and the discussion. Neither a local edit nor an open PR establishes what is on main.
- **Contribute.** Leave the changed fact, source location and scope. If a session has already produced the evidence, link it. A maintainer follows the consequences for commitments, existing work and possible missing connections. Escalate changes to intent, authority or accepted risk to the owner.
- **Maintain.** Review the actual difference, including sources outside the known links. Update only affected observations and interpretations in [project.json](../../project.json). Copy a reviewed current digest from `--facts` only after checking the source. Use Git for prior versions. Update [work.json](../../work.json) for task outcomes and explicit waits. Review `--plan`, then `--refresh` and the read-only checkpoint. A refresh never changes an observation, clears a wait or starts work.

## Working through an issue

[Issue #6](https://github.com/lossyrob/simplex/issues/6) tracks the [interoperability target](../intent/design-review.md#work-in-existing-trackers). The reader should be able to start in the tracker and follow ordinary project links without reading NEXT.md or running a Simplex command. In the [first use](../iterations/32-issue-handoff.md), two readers distinguished the original crash from current assurance, with some startup context already available.

**An example already here.** At the review of `0f06dff`, [issue #2](https://github.com/lossyrob/simplex/issues/2) was open. A [Windows verification](https://github.com/lossyrob/simplex/issues/2#issuecomment-7680205606) reported the original failure fixed at `07e4cf5`. That revision is on main. Of the three scripts named in the report, only `replay.py` changed between those revisions. A reader deciding whether to repeat the fix should see the earlier result. A reader who needs current Windows assurance should first inspect the changes to the affected path. The issue state alone settles neither question. This review leaves #2 unchanged.

**Handoff questions**

1. Start with a real change, its existing issue, comments, decisions and work in flight. Find the issue by repository and number. Link related items across projects where access permits. A single commitment may span several issues, and one issue may serve several commitments.
2. Have a reader use their ordinary tools. Record the first action and why, including what evidence actually reached them, before showing the Simplex recommendation. Compare the action with what was warranted then. A different implementation can still meet the obligation.
3. Follow a material change in either direction. A comment can supply evidence that retires a planned check. A withdrawn PR can leave an obligation outstanding and warrant a correction to the issue. Re-read the latest thread and pending work before proposing an update. Keep the author's account intact and surface only a change that affects a reader's action, scope or criteria for completion.
4. Check whether another reader can recover what remains and why. As the [sweep report](../../feedback/discussion-1.md#when-the-ticket-stays-still) suggests, distinguish checking the original claim from asking a new question. Even with an unchanged issue, consider a dependency, use case or decision outside its links. Include a stable comparison where leaving the issue alone is correct. Count missed qualifications, duplicate work, needless notifications and upkeep. Record unknowns wherever the evidence stops.

The issue carries the actionable work. The plan explains how it relates to other commitments and which evidence could change the recommendation. Keep the live item in its tracker. The local fingerprint covers this note only. Check for a newer decision in the issue or PR before repeating a status update.

**After the merge.** A [reader on Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20410975) found that the timeline showed [#8 merged](https://github.com/lossyrob/simplex/pull/8) while the comments still requested review. The coordinator corrected the [existing comment](https://github.com/lossyrob/simplex/issues/2#issuecomment-7723199756). Rechecking both views showed the merge, still five comments and no new native Windows result. When a pending change affects the next action, link the PR as soon as it exists. The [reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20411099) asks whether the link reaches a working reader. A clipped comment may still mislead.

## When work splits

The [first question](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20412658) assumed a missing behavior had lost its owner. The [reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20412788) established a gap for a consumer. It left ownership unknown. A different behavior had been explicitly deferred. Links to replacement work alone could not settle either question.

**Proposed comparison for [#6](https://github.com/lossyrob/simplex/issues/6).** Start with ordinary issue history. Compare an accepted handoff of a required behavior, a dated decision deferring it within a stated scope and a link to replacement work with no evidence of acceptance. In the third case ask who accepted it if the answer matters. Leave ownership open and let independent work continue.

As a control, keep the accepted handoff fixed and change only what the consumer could do at the delivered revision. A reader should be able to change the delivery judgment without changing who accepted the work. The [correction on #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20412808) keeps a checklist optional. Test its upkeep and value if ordinary records prove insufficient. No new reporting duty or automatic hold follows from this proposal.

## What changes a recommendation

Each commitment has a goal, an intent reference, supporting observations, the current assessment and reasons to reconsider. A gap and a suggested step travel together. A maintainer supplies that reasoning. The [projection](../../project.py) applies the following rules.

1. Pending README challenges take precedence over relying on the plan. Look at the affected claims first.
2. A changed, missing or ambiguous cited source replaces the affected advice with a request to recheck it. Every known consumer sees the change. A changed source can still support the earlier assessment.
3. With no supporting observations, seek evidence. Otherwise surface open questions in the order the maintainer supplied. A commitment with no remaining proposed action stays available for later review. This does not prove it is satisfied.
4. Keep unresolved tasks visible with their own prerequisites and waits. Each must be connected to a commitment. A recorded outcome on a task says only that the activity has evidence. Resolving a gap requires a fresh assessment.

The local scope is a text file or a unique, simple Markdown heading and its subsections. Text comparison normalizes line endings. The small heading matcher expects plain headings outside examples. Duplicate headings require review. A fingerprint identifies content only. Restoring identical content cannot settle withdrawn testimony or newer decisions. Record those separately. The planner cannot find an unlinked dependency, judge sufficiency, infer intervening events or poll the world. In particular, a clean local check does not establish whether an open PR has merged. The [intake procedure](../../experiments/README.md#one-local-turn) still matters.

## Working during review

Rob pointed out that the coordinator kept stopping at each PR. The [short handoff](https://github.com/lossyrob/simplex/blob/2373a6b80b25641f3f24d77cc6fbe58adf5482ec/NEXT.md) preserved four waits and the merge check. It failed to say what could proceed before the merge. [#9](https://github.com/lossyrob/simplex/pull/9) had one incoming commit, with implementation and records together. During its review a [reader comparison](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20411226) arrived. We could assess that result immediately. Only confirming the new handoff on main depended on the merge.

**During a milestone.** Ask what would remain useful if the PR were withdrawn. Continue that work within the existing delegation. Keep dependent experiments reversible and identify the version they assume. Recheck before relying on them. Keep a reviewable outcome together. Pause for a real choice, a boundary or when no useful authorized work remains. A pause should explain what is actually blocked and why. This procedure runs only while a session is active.

**Compare with the earlier understanding.** After fetching main, run `python3 -B loop.py --against origin/main` in the proposed checkout. This reads the earlier records from Git and compares their cited evidence with the working files, including local edits. It also flags edits to the commitments, observations and directly linked tasks, even if the proposal already updated its own digests. [Inspect changed links and conditions](#reviewing-a-changed-plan) before relying on the plan. Run the normal checkpoint too. A difference can predate the proposal. Check the actual diff, dependencies outside the recorded links and current PR status. This comparison neither predicts the merged result nor clears a wait.

**Replay.** For merges `eed2ec5`, `08d7313` and `2373a6b`, compare the first parent's records with the second parent's checkout. Each proposal had current fingerprints of its own. Each comparison found direct changes affecting two of three earlier commitments. In #7 the handoff recommendation changed while its previously cited sections stayed unchanged. In #9 a change to project.py reached two commitments. A lack of direct changes cannot establish independence.

**Discussion.** All three readers scored 6/6 on action in the [single comparison](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20411226). Coverage of listed locations differed, and all three hit the lookup limit. Keep source locations and prior observations separately available. The [reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20411904) asks whether a missed comparison mattered to the downstream decision. There is no basis here for ranking the strategies.

## Reviewing a changed plan

When a task moves, check what the receiving goal actually covers. When a condition disappears, find the decision or result that made it safe to drop. If the plan says “approved”, find who authorized the action and under what conditions. **An edit grants no authority.**

The read-only `--against` report uses the IDs already in the records. For each changed link it shows the sets of goals before and after, separately for intent, evidence and tasks. In [#13](https://github.com/lossyrob/simplex/pull/13), comparing `01b1777` to `2587630` shows the browser result moving from two goals to one. The handoff goal gained [a different source](#when-work-splits). This was a correction. The comparison supplies no verdict on whether the change was justified.

The report also shows changes to observation sources and wording, suggested steps and task prerequisites. It quotes changes to a task's title, source and evidence links, wait, finish condition, question and each [documented part of the brief](../iterations/47-conditions.md). This includes tasks outside a goal's direct list. An indirect prerequisite can point to a different result while the task depending on it stays unchanged. Check the result itself before relying on it. Reordering evidence, related tasks or prerequisites alone leaves membership unchanged. A harmless rewording still appears. Inspect the actual diff for other prose, including reasoning recorded outside the brief.

**Tests.** In a disposable copy at [ab66c95](https://github.com/lossyrob/simplex/commit/ab66c956dec0fba048d2aca6fec42fc71d698660), give a task two prerequisites and a recommendation conditioned on both. Keep the supporting records fixed. The earlier comparison gave the same message for five edits. [The tests](../../test_project.py) exercise these contrasts and the [shared evidence case](../iterations/33-split-work.md#what-our-own-comparison-missed).

| Edit | New comparison against the unchanged case |
|---|---|
| Reverse the two prerequisites | Identical output |
| Drop one prerequisite | Shows which one disappeared |
| Remove the timing clause from the recommendation | Quotes both versions |
| Rewrite a recommendation as approval | Quotes both versions |
| Drop the prerequisite and rewrite the approval wording | Shows both changes |

**Limit.** The [discussion report](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20415168) describes acting too early even though the recommendation still contained the conditions. It establishes neither a summary as the cause nor lost work. A later restriction cannot settle what was stated earlier. A comparison could be quiet in that case. The [reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20415261) proposes a separate working-agent test. Keep the instruction fixed, vary prerequisite evidence and authority independently, and observe whether an agent proceeds only when both are present. Use a harmless local action and include independent work that can always continue.

## Checking the contents behind a link

The [changed budget](../iterations/34-before-action.md#a-stale-brief-in-simplex) calls for two checks at different times.

**During review**, run `python3 -B loop.py --against origin/main` after fetching main. When a task still cites the same local source or result, compare the file or section with the base in Git. Missing and ambiguous headings are unresolved. A changed address appears in the record comparison. The command reads no remote URL and executes no code from the base. It expects the same local UTF-8 text and simple headings as the project record.

Follow the task's recorded dependencies forward, including through tasks with results. The report names direct uses and lists the open tasks reachable from each changed input. Review also follows changed addresses and prerequisites to their open consumers.

Read `via base only` as work still open today that was reachable before the change and lost that route. [The comparison](../iterations/37-former-links.md) traces each revision separately. A route can describe the order of past work. Check which results still matter before holding anything. An open task removed from the queue entirely will appear through the record edits. Check its disposition separately.

**When using a decision brief**, a comparison to current main may show nothing. For selected questions, `briefs` in [project.json](../../project.json) maps the task ID to the observations behind its options. Include the task's own source. If a reviewed source changes, goes missing or no longer matches the task, withhold those options and keep the question's timing and wait. Check the evidence and the actual wording together before updating a reviewed digest. A refresh cannot accept new evidence.

**Scope and cost.** The Git comparison requires no saved copy per task. At the first trial, 96 local references led to 92 distinct addresses in 52 files. Two external references still required separate inspection. A change to the early `support` evidence reached 27 descendants but only two open tasks, `adopt` and `placement`.

The first three observations covered the study cost, the README recommendation and its nine examples. A [withdrawal test](../iterations/35-task-handoff.md#what-changed-the-recommendation) added a fourth for whether the study proposal still stands. An edit to the illustration can still deserve review for the earlier whole-file result without invalidating either study passage. A correction elsewhere may escape both checks.

## Delegated review

Start from [Rob’s current delegation](../intent/design-review.md#directing-development). Name the outcome, time or resource budget, other limits and stopping condition before working. The coordinator can keep independent work moving while the reviewer checks a fixed proposal. State what the next action consumes. A gate can be necessary to merge a specific revision while unrelated investigation can proceed immediately.

1. Keep a coherent outcome in one PR where practical. An independent reviewer checks the complete change against the current base, including a consequence outside the tracked links. Identify both commits and which checks actually ran.
2. A hold blocks integration. Resolve ordinary findings, push the correction and obtain independent clearance on the revised change. A changed base also needs a fresh review. Escalate unresolved disagreement, changes to intent, authority or accepted risk. Keep release behavior and external access within their existing limits.
3. Before merging, confirm the delegation still covers this change, both revisions still match, the checkpoint passes, relevant behavior has evidence, and no check or review is outstanding. Merge the reviewed head only. Verify the result on main, including its contents. If the outcome is unknown, read the remote state before retrying. Use the PR and merge record for this evidence.
4. End the delegation at the milestone outcome, the budget, a boundary or lack of useful work. An ordinary correction does not spend a separate approval. A completed milestone cannot authorize another one.

The first use under this arrangement covered the [corrected reader](https://github.com/lossyrob/simplex/commit/6f76f7bd6019f97d9d3808d3b05db5cf9773473c) and the [check of its evidence](observability.md#checking-a-reader-change). The earlier reviewer had cleared the corrected head against the same base. Only the authorization to merge was still missing. That distinction let the coordinator recheck the inputs and complete the merge when Rob changed the delegation.

## Repository upkeep

Rob found that committing every change to an earlier project's graph made normal development untenable. He moved most state local and shared it periodically. For Simplex, try this boundary first. **Would another worker choose differently or lose the reason for a decision without this update?** Share that change promptly. Keep intermediate checks, comparisons and counts local. Bundle the reviewed state with the change it explains. Use an existing issue or source link where it suffices.

The tracked [handoff](../../NEXT.md) keeps the latest change, recommendations, limits, waits and warnings. [Project observations](../../project.json) stay shared. The full plan in the local reader and `--plan` expands them under each commitment. An edit to an observation alone can now leave the handoff unchanged. A changed source still withdraws the affected advice.

**First comparison.** Replay the project records at `0f06dff`, `eed2ec5` and `08d7313` with both renderings of the same plan. The expanded versions matched the saved files. Counting added and deleted lines between snapshots, the shorter handoff would have reduced [#7](https://github.com/lossyrob/simplex/pull/7) from 17 to 12 handoff lines and [#8](https://github.com/lossyrob/simplex/pull/8) from 21 to 14. That saves 12 of 215 lines overall, before the one-time conversion. Neither merge included a commit devoted solely to the records below. This tells us little about time saved or the cost of maintaining the observations.

**Where to look.** In the private reader, open History → Repository upkeep. For the latest six merges along the first parent, Git supplies text additions plus deletions against that parent and the incoming nonempty, non-merge commits. Count commits confined to NEXT.md, project.json, work.json, docs/iterations/ and feedback/discussion-1.md. Those paths include useful work. Squashes and fast-forwards have no merge row. A shallow or absent history hides the table.

If record updates keep requiring separate commits or cause conflicts, try periodic publication to a dedicated branch or repository. Before switching, check whether a fresh checkout can recover the matching decisions and detect an out-of-date snapshot. A missed prerequisite would argue for sharing it sooner.
