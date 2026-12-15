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

## What changes a recommendation

Each commitment has a goal, an intent reference, supporting observations, the current assessment and reasons to reconsider. A gap and a suggested step travel together. A maintainer supplies that reasoning. The [projection](../../project.py) applies the following rules.

1. Pending README challenges take precedence over relying on the plan. Look at the affected claims first.
2. A changed, missing or ambiguous cited source replaces the affected advice with a request to recheck it. Every known consumer sees the change. A changed source can still support the earlier assessment.
3. With no supporting observations, seek evidence. Otherwise surface open questions in the order the maintainer supplied. A commitment with no remaining proposed action stays available for later review. This does not prove it is satisfied.
4. Keep unresolved tasks visible with their own prerequisites and waits. Each must be connected to a commitment. A recorded outcome on a task says only that the activity has evidence. Resolving a gap requires a fresh assessment.

The local scope is a text file or a unique, simple Markdown heading and its subsections. Text comparison normalizes line endings. The small heading matcher expects plain headings outside examples. Duplicate headings require review. A fingerprint identifies content only. Restoring identical content cannot settle withdrawn testimony or newer decisions. Record those separately. The planner cannot find an unlinked dependency, judge sufficiency, infer intervening events or poll the world. In particular, a clean local check does not establish whether an open PR has merged. The [intake procedure](../../AGENTS.md#one-local-turn) still matters.
