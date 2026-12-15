# What should a reader understand about Simplex?

Crank 8 · Editorial recommendation for [the README at 1bc911e](https://github.com/lossyrob/simplex/blob/1bc911ec2ae4e5d675e10328ae9f3b4e723f61cc/README.md) · No edits to the README or trial inputs

**Keep the opening question.** The [saved proposal](../../experiments/alignment/edits.json) already explains that earlier deliveries need checking again. Its phrase “as they learn more” tells readers that the team learns about the project. It leaves out how the team learns to do better reviews.

## Recommended wording

Keep “What work remains, and how would we know we were done?” Replace the paragraph that follows with this draft.

> Simplex explores how people and agents can use evidence from everyday work to compare designs, plan changes and verify that what they deliver serves its purpose. When goals or evidence change, they revisit the plan and check whether earlier deliveries still meet the need. The people who own the risk decide how to proceed when the evidence is incomplete.

Under **Working principles**, after **Start small**, add one example of learning from the process.

> **Improve how we work.** Look back at which questions exposed gaps, which checks missed them and how much effort they took. Use that evidence to decide what to repeat, change or retire.

The first sentence makes comparing designs explicit. The principle gives “learning” a concrete consequence without promising that software can already select better practices on its own.

## What justified each choice?

| Reader's question | What the existing text covers | Why the recommendation differs |
|---|---|---|
| Can this help decide what to build? | The current opening describes closing a gap. The saved draft mentions design and planning. | [Rob's design discussion](../intent/conversation.md#u03) and [alternative futures](../intent/conversation.md#u04) justify saying the team compares designs. |
| What happens after delivery? | The draft explicitly asks whether earlier deliveries still serve their purpose. | Keep that test. [Maintenance](../intent/conversation.md#u05) continues even after a result was verified. A change in the goal can matter as much as a change in evidence. |
| How does using Simplex make the next investigation better? | **Protect attention** mentions looking for patterns in friction reports. It stops before deciding whether a practice helped. | The [later endorsement](../intent/design-review.md#learning-how-to-reason) calls for improving the process with use. The [paired trial](../../experiments/alignment/paired/README.md#interpretation) gives a concrete example. Both reviewers found the problem, leaving little reason to require an extra index for a small project. |
| Who decides when the evidence runs out? | The draft and **Keep people accountable** already locate responsibility with people. | Keep that boundary from [the endorsed purpose](../intent/conversation.md#u12). Inspecting evidence and changing a practice do not grant authority to accept risk. |

For example, after a deployment the team might ask whether its previous test still covers the running build. That's maintenance. After discovering that a missing build number [erased a retest](../../experiments/alignment/build_scope.md), it might try a better check and measure how many unnecessary repeats it causes. That's learning about the method.

## What the replay cannot tell us

The [opening question in the trial](../../experiments/alignment/claims.json) asks about comparing designs, revising work and maintaining deliveries. It relies on earlier conversation excerpts. The [reviewed change](../../experiments/alignment/routing.json) uses `c01`. Neither that note nor the six tracked passages covers the later learning principle. The README can therefore pass the earlier replay while leaving this aim implicit.

The new wording is my interpretation. The [original proposal](../intent/first-trial.md) remains a historical example. If the team later chooses wording, check the opening and the principle together in a new comparison. Revisit this recommendation if a fresh reader still expects automatic process improvement or cannot tell who decides to adopt a change.
