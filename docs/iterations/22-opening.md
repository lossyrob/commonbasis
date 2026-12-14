# A preview for a team considering Simplex

Crank 28 · Disposable copies only · [Question and criteria](21-purpose.md)

## Proposed opening

Keep the title and the question “What work remains, and how would we know we were done?” Replace the paragraph immediately below it with these two paragraphs.

> Simplex explores how people and agents can use evidence to compare designs, revise plans and check whether earlier work still serves its purpose. The [goal for teams using different tools](../design/overview.md#how-factories-could-participate) is to share what they intend to build, what the evidence supports and what work remains. Each team could keep its own workflow.
>
> Today, [this project’s local checkpoint](../../NEXT.md) shows what an agent checked and what it proposes next. A person decides what to authorize.

## Read back in context

The current paragraph describes the gap between intent and reality. The preview keeps that question and names design, revision and checking earlier work. Its second sentence describes a goal. “Could” leaves the choice of workflow open. The checkpoint link points to a saved, inspectable example. It makes no claim about automatic dispatch or existing interoperability.

| Wording to check | Evidence and limit |
|---|---|
| Compare, revise and check earlier work | [Founding purpose](../intent/conversation.md#u12) and [earlier recommendation](05-readme-intent.md#recommended-wording). Goals can evolve after delivery. |
| Different tools and a shared understanding | [Rob's endorsement](../intent/design-review.md#one-project-and-many-software-factories) and [worked example](../design/overview.md#how-factories-could-participate). No shared execution product has been demonstrated. |
| Local checkpoint and authorization | [Operating record](03-local-loop.md#operator-checkpoint) and [saved example](19-changes.md). The agent checks and recommends. A human can authorize a bounded block. |

In both copies the next heading introduces the same catalog failure. The same “Keep people accountable” principle names the risk owner, and the catalog section still calls out manual selection and unresolved scheduling. Neither of the two pending example edits nor the earlier proposal for a new learning principle was included. I kept the workflow and checkpoint sentences together because they distinguish what a team might share from what it can inspect now. The links help a returning reader verify each statement. The trial compares the complete change, so it cannot separate the effect of wording from navigation.

## What would break on adoption

The [alignment trial](../../experiments/alignment/README.md) knows the existing opening and a particular historical replacement. In a disposable full-history copy the new text produced `locate` for the opening, with the five other passage assessments unchanged. Its patch omitted the opening replacement and moved subsequent line numbers. The normal checkpoint in that copy therefore stopped. This is a known obstacle to adopting the wording, not a failure of the live project checks.

- `test_live_passages_still_locatable` failed on the absent opening text.
- `test_same_visible_outcome_for_four_histories` compared each of four outputs to the previously saved patch. Those four assertions failed and the final count failed because no history reached the counting step.

The six reported failures have two causes, the literal opening match and use of the current README to reproduce an older patch. A decision to adopt any wording should address both while preserving the earlier example. No checker, fixture or project README changed. The linked checkpoint remains the historical record in both reading copies. Readers are assessing the text, not running the checkout.

## Reproduce the preview

Run `python3 -B experiments/alignment/opening_preview.py` with local history. The script renders the two full documents at `dcb31d1`, adjusts links for the repository root, checks the destinations and compares the six passage assessments and saved patch. The current document is 2,877 UTF-8 bytes and the draft is 3,091. The title, question and everything from “Start with a failure” onward are identical.

The [reader criteria](21-purpose.md#criteria-fixed-before-preview) were saved at `95fe6ce`. Both versions are credible descriptions for that comparison. It requires no new product promise or live edit.
