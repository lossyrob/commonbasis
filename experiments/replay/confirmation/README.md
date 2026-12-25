# What changed when someone asked before the PR?

[Question](https://github.com/lossyrob/commonbasis/discussions/40#discussioncomment-20714045) · [Assignments, costs and limits](method.md) · [Why this example](../friday/README.md)

**Keep ordinary review as the first choice when it already reaches the right decision.** Asking early restated the reporter’s existing question about the default. Both simulated authors still made the same provisional choice. All three reviewers of the historical proposal recovered the requirement. The added maintenance work has yet to earn its cost here.

## What a previous fix changed

A Notebook user [cancelled a shutdown](https://github.com/jupyter/notebook/issues/7359) and lost the tab while the kernel kept running. The [May 2024 change](https://github.com/jupyter/notebook/pull/7384) removed the question entirely, matching Notebook 6. The original cancellation scenario could no longer occur. The [same reporter](https://github.com/jupyter/notebook/pull/7384#issuecomment-2161613288) opened [a follow-up](https://github.com/jupyter/notebook/issues/7398) after finding that the command now discarded live state without warning.

June [triage](https://github.com/jupyter/notebook/issues/7398#issuecomment-2176554513) required a setting for bringing the prompt back. A [reporter](https://github.com/jupyter/notebook/issues/7398#issuecomment-2186584525) preferred asking by default. The [maintainer](https://github.com/jupyter/notebook/issues/7398#issuecomment-2236338935) repeated the setting request. We found no decision on the default in this window.

**On July 20 both maintained accounts presented an inference as a report.** They described the contributor as having started the setting. The [contributor](https://github.com/jupyter/notebook/issues/7398#issuecomment-2239646764) said they were restoring the dialog. That could include a setting. The [actual draft](https://github.com/jupyter/notebook/pull/7430) simply asked every time. See the two July entries in the [saved accounts](accounts.json). The distinction here is what the evidence supported on that date.

**The contributor later confirmed the inference.** After our July 25 review cutoff they [described the initial dialog change](https://github.com/jupyter/notebook/issues/7398#issuecomment-2250185739). On July 29 they [confirmed work on the setting](https://github.com/jupyter/notebook/pull/7430#issuecomment-2255547328) and said the draft would stay open until it was implemented. The reviewers identified a gap in a partial implementation. That does little to establish that they taught the contributor anything new.

On October 15 the [maintainer checked back](https://github.com/jupyter/notebook/pull/7430#issuecomment-2414812553) and the [contributor asked them to take over](https://github.com/jupyter/notebook/pull/7430#issuecomment-2415230128). The contributor never delivered the setting through that PR. The maintainer’s [replacement](https://github.com/jupyter/notebook/pull/7894) merged April 23, 2026, closing the issue and two earlier PRs. We cannot infer who was actively working throughout that interval. None of this later history was supplied to the simulated reviewers.

## What the agents did

Each stage used fresh workers. The authors never saw the historical draft or the reviews.

| Stage | Ordinary records | With a maintained document | With a disposable CommonBasis project |
| --- | --- | --- | --- |
| June 25, before the draft | No maintenance assignment | Picked shutdown among five items | Picked shutdown among five items |
| July 20, fresh maintainer | No maintenance assignment | Drafted a question about the default and protecting cancellation | Left the outbox empty while a draft was pending |
| July 25, fresh review of the actual proposal | Requested changes | Requested changes | Requested changes |

All three [reviews](reviews.json) asked for configurability, left the default open and found the [existing browser test](https://github.com/jupyter/notebook/blob/43b8cceb692ebb182854f790b8a1dee5293329ad/ui-tests/test/notebook.spec.ts#L159-L177) never asserted its final result. Two reviewers, using ordinary records and the CommonBasis project, also flagged the old menu label. The PR directly linked the issue. On July 29 the [actual reviewer](https://github.com/jupyter/notebook/pull/7430#discussion_r1694934757) also called out the missing setting. This is a strong baseline for following an existing link. It tells us little about discovery across unrelated work.

We separately returned to July 20. One author received the original issue. The other saw the same issue with the [unanswered question](accounts.json) appended as a simulated comment. Both [drafts](drafts.json) added an opt-in setting and an ellipsis when confirmation was enabled. Both preserved immediate shutdown by default, subject to review. The extra message also advocated asking by default. One of the two later reviewers exposed to it, shore, expressed a similar preference in the [draft reviews](draft_reviews.json). Neither reviewer of the other draft did. The preference was already in the historical discussion. We cannot attribute the similarity to the message. A repeat could omit the advocacy. No maintainer answered the simulated question. A real decision could have changed the result.

## The missing case was a different question

**What if the user already chose to be asked, and the application cannot read that choice?** Both drafts treated a failed settings read like an explicit choice to skip confirmation. The historical thread did not specify what should happen on a read failure.

We ran the two local command excerpts with stubbed services. Each made the following calls.

| Fixture | Observed command behavior |
| --- | --- |
| Confirmation on, or changed to on in the already loaded object | A decline ended the command. Accepting requested shutdown and then requested tab closure after resolution. |
| Confirmation off | Went straight to shutdown. |
| No settings service, or failure while loading | Also went straight to shutdown. The failed read logged an error. |
| Accepted, shutdown request rejected | No tab closure request. |

The [22 observations](commands.json) are call traces. We supplied the dialog response and service results. They cannot establish that a browser honors closure, that Escape dismisses a dialog or that a kernel terminates. For the change case we updated the returned value and fired the listener ourselves. Delivery of changes across pages remains untested. An absent registry is different from a temporarily unreadable saved setting.

Two ordinary reviewers and two asked for a counterexample independently [flagged the failed read](draft_reviews.json). The extra prompt had no unique catch on that question. All requested changes. The comparison cannot tell us whether ordinary review reliably catches such problems elsewhere.

The [eventual implementation](https://github.com/jupyter/notebook/blob/v7.6.0/packages/notebook-extension/src/index.ts#L235-L305) starts with confirmation enabled. Its [schema](https://github.com/jupyter/notebook/blob/v7.6.0/packages/notebook-extension/schema/close-tab.json) defaults to asking. With no registry or a rejected initial load the command still asks. This is a reading of the tagged source. Nobody in the simulation received it. The original draft never shipped through that PR.

**The next question for maintenance** is whether a prior promise survives when a change goes through a different channel and the person relying on it has no reason to return to the original review.
