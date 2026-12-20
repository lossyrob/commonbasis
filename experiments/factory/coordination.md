# What a change means for the next owner

[Period 4](periods/04.md) · [Period 1](periods/01.md) · [Reviewing the right condition](../../docs/design/conditions.md) · [One project, many factories](../../docs/intent/design-review.md#one-project-and-many-software-factories)

A project can be ready for one action while a different owner still has to verify another. **Name the next decision before describing the project as ready.** Keep the resulting instruction in the place that owner already uses. Use the project record to explain its scope, supporting evidence and what would change it.

## One change through the lifecycle

This is a way to reason about the [checkout repair](../replay/first-use/README.md#one-revision-different-workspaces). It uses several engineering roles on a personal project. The study did not observe five independent production teams.

| Transition | What the factory needs to carry forward | Who acted and what we can show |
| --- | --- | --- |
| Intent to design | An agent must be able to resume with the evidence a check relies on. A firm requirement can leave the mechanism open. | The [project direction](../../docs/intent/design-review.md#directing-development) motivates continuity. The study authors chose to compare original archive bytes. No commitment to every possible checkout path was recorded. |
| Design to parallel work | Find other proposals whose conclusions rely on the same assumption, including work outside main. | Five pending studies relied on preserved bytes. An integration reviewer exposed a checkout problem. The Driver connected it across proposals. The Git history shows the common repair, not who read the warning. |
| Work to verification | Compare the proposed combination with the intended result, retaining the relevant versions. | [#85](https://github.com/lossyrob/simplex/pull/85) carried [the fix](https://github.com/lossyrob/simplex/commit/47d4ab10a42183d8a17103110927edfd34d5a07e). The other study heads could remain unchanged. [Integration results](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20546640) cover fresh checkouts on macOS. |
| Verification to adoption | Identify what a recipient can inherit. A merged change establishes source state. Each receiving environment supplies its own evidence of use. | All five [replayed updates](../replay/first-use/checkout.jsonl) from pre-repair heads retained incompatible local bytes. The same revision passed in fresh and unaffected cases. This narrows what the integration evidence can clear. |
| Adoption to recovery | Give the affected owner an action and a check. Preserve the decisions that still hold elsewhere. | Birch verified a separate clean copy. That copy could proceed. The old workspace remained unverified for reuse. Aster needed no intervention. The earlier [Windows writer finding](https://github.com/lossyrob/simplex/issues/2#issuecomment-7680205606) still stands for its tested revision. |
| Feedback to planning | Test the same assumption against newly proposed work, including our own checks. | A new archive needed the same line-ending rule. A verifier also caught our rehearsal accepting an old output as new. [Both changed this proposal](periods/01.md#what-the-reviewers-changed). |

In the other direction, start with a failed hash. It could mean a damaged archive or a difference in how an intact blob reached a worktree. Compare the blob and the receiving bytes before changing the source or relaxing its check. A successful retry elsewhere is evidence about the new location.

## Two owners, two separate permissions

In the [staging exercise](../replay/first-use/window/README.md), a detailed controller proposal did not supersede an accepted rule while review was pending. After acceptance **in staging**, the new rule was clear. What the station could see before a new delivery was still uncertain. That missing detail belonged to the scheduler and the station operator.

- **Scheduler can build.** A successful build in scratch does not establish which bundle is published. The scheduling ticket also raised a separate concern about an older timestamp. Keep that precaution with the scheduling owner.
- **Operations can open on standby.** An automatic read could display stale figures. A setting promising standby until “success” leaves open which event counts. Require evidence of publication and a checked display before showing figures. The written plan is available. Execution on an actual station is unknown.

This example separates commitment, detail and verification. A proposal can be precise, a commitment can have unresolved conditions, and an implementation can be complete while adoption remains unobserved.

## What is worth maintaining?

For a consequential change, ask **what might a recipient still see if the next successful delivery never arrives?** Use the answer only where the inherited state can change the decision. A sentence in an ordinary ticket can suffice.

> Terminal Operations can start the exercise on standby. Before showing figures, Scheduler must confirm which bundle reached N3. Operations must verify the display against that bundle. The isolated build can proceed.

The [v0 handoff design](../../docs/design/shared-project.md#what-must-survive-a-handoff) can give a maintainer the earlier assertion, a challenge, exact evidence and the reason for revising the decision. A report can be processed while the action it recommends is still outstanding. Our evidence supports retaining that distinction. We have no demonstrated need for a new record type, a global hold or more fields for the original contributor.

The unresolved work is finding the relevant decision when a finding arrives **without a named owner or assigned review**. Record who made that connection, whether the receiving plan changed before its deadline, and what actually happened. Without that observation a successful handoff says little about automatic discovery.

## Can the answer get back?

An open question in Simplex tells us what was still owed **when someone checked**. The owner may since have acted in the issue, a review or a rollout record. In [one handoff](../replay/reconciliation/README.md#what-happened-to-the-decision) the owner's decision left every quoted passage intact. Someone relying only on the reviewed project would ask again.

A candidate check before repeating a request or relying on a consequential answer is to follow the question to the place the owner would normally respond. Look for a decision, who made it, the scope and the evidence. Preserve the earlier recommendation. If the source is inaccessible, distinguish “I can't check the answer” from “the owner hasn't answered.”

For example, the planning owner accepted an extra test for one upgrade. That settled the old request. Whether a **different** client could use the same test was still open. A maintainer recorded both points and a fresh reader asked about the new client only.

We still need to learn what prompts that check in ordinary work, whether it earns its cost, and when the next reader can rely on it. No standing requirement for owners to enter a decision twice follows from this case.
