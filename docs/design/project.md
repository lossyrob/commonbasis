# How the project plan works

[Why we changed direction](../intent/design-review.md#directing-development) · [First use](../iterations/31-project.md) · [Current plan](../../NEXT.md)

## Start from a question

What work still deserves doing, given this checkout, the operator's intent and the evidence available now? A participant can read the plan, contribute a source and a sentence, or maintain the assessment and recompute the plan. The coordinating agent performs the interpretation. The local commands only compute when invoked.

- **Read independently.** Start from the ordinary project sources for an unassisted reading. For locations alone use `python3 -B loop.py --references`. For selected observations, use `python3 -B loop.py --facts`. This shows observations, scope, reviewed and current fingerprints and any change. It omits the separate assessments and suggested actions. Selections, wording and underlying documents can still influence a reader. These options provide no isolation.
- **Inspect the proposal.** Run `python3 -B loop.py --plan`. This runs the local checks and previews a recommendation without overwriting the saved plan. Compare your reading. Before acting check current instructions, the branch, incoming changes and the discussion. Neither a local edit nor an open PR establishes what is on main.
- **Contribute.** Leave the changed fact, source location and scope. If a session has already produced the evidence, link it. A maintainer follows the consequences for commitments, existing work and possible missing connections. Escalate changes to intent, authority or accepted risk to the owner.
- **Maintain.** Review the actual difference, including sources outside the known links. Update only affected observations and interpretations in [project.json](../../project.json). Copy a reviewed current digest from `--facts` only after checking the source. Use Git for prior versions. Update [work.json](../../work.json) for task outcomes and explicit waits. Review `--plan`, then `--refresh` and the read-only checkpoint. A refresh never changes an observation, clears a wait or starts work.

## What changes a recommendation

Each commitment has a goal, an intent reference, supporting observations, the current assessment and reasons to reconsider. A gap and a suggested step travel together. A maintainer supplies that reasoning. The [projection](../../project.py) applies the following rules.

1. Pending README challenges take precedence over relying on the plan. Look at the affected claims first.
2. A changed, missing or ambiguous cited source replaces the affected advice with a request to recheck it. Every known consumer sees the change. A changed source can still support the earlier assessment.
3. With no supporting observations, seek evidence. Otherwise surface open questions in the order the maintainer supplied. A commitment with no remaining proposed action stays available for later review. This does not prove it is satisfied.
4. Keep unresolved tasks visible with their own prerequisites and waits. Each must be connected to a commitment. A recorded outcome on a task says only that the activity has evidence. Resolving a gap requires a fresh assessment.

The local scope is a text file or a unique, simple Markdown heading and its subsections. Text comparison normalizes line endings. The small heading matcher expects plain headings outside examples. Duplicate headings require review. A fingerprint identifies content only. Restoring identical content cannot settle withdrawn testimony or newer decisions. Record those separately. The planner cannot find an unlinked dependency, judge sufficiency, infer intervening events or poll the world. In particular, a clean local check does not establish whether an open PR has merged. The [intake procedure](../../AGENTS.md#one-local-turn) still matters.
