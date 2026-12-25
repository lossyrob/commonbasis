# A reason to retest can become a reason to wait

[Question](https://github.com/lossyrob/commonbasis/discussions/40#discussioncomment-20714890) · [Method and costs](method.md) · [Saved history](evidence.json) · [Seven local responses and their messages](handoffs.json)

A maintainer left a question for the next JupyterLab upgrade. **Four reviewers found it, including both who received no hint about it.** The two who received the earlier question made repeated browser checks part of approving the upgrade. The others asked about the same problem separately. We can't tell which choice was better from a history without those results.

## What the earlier team needed

A toolbar screenshot sometimes lost its overflow button. A [first-load reproduction](https://github.com/jupyter/notebook/pull/7371#issuecomment-2112528462) worked between 521 and 526 pixels. Later an unexpected [scrollbar control appeared](https://github.com/jupyter/notebook/issues/7370#issuecomment-2128791005). A contributor reported that a [toolbar change worked locally](https://github.com/jupyter/notebook/issues/7370#issuecomment-2142437171). On June 4 a maintainer [reopened Notebook #7370](https://github.com/jupyter/notebook/issues/7370#issuecomment-2147654637) to track the result after the next upgrade.

The [next PR](https://github.com/jupyter/notebook/pull/7416) linked [JupyterLab 4.3.0a1](https://github.com/jupyterlab/jupyterlab/releases/tag/v4.3.0a1), whose notes list the toolbar repair. [4.2.2](https://github.com/jupyterlab/jupyterlab/releases/tag/v4.2.2) had also listed it. In the upgrade, the [existing Notebook test](https://github.com/jupyter/notebook/blob/d689c54ca658830bb49ca9d1afd3f215576748fe/ui-tests/test/mobile.spec.ts#L10-L72) already used 524 pixels. The [workflow](https://github.com/jupyter/notebook/blob/d689c54ca658830bb49ca9d1afd3f215576748fe/.github/workflows/ui-tests.yml) targets Chromium and Firefox and the [configuration](https://github.com/jupyter/notebook/blob/d689c54ca658830bb49ca9d1afd3f215576748fe/ui-tests/playwright.config.ts) allows one retry. A successful retry can coexist with an intermittent failure on the first attempt.

## Two chances to intervene

We asked three fresh duty agents to choose their own priority. Each could send one local message. At review we gave each message to a different fresh reviewer. Another received an empty inbox. All four got ordinary records and the same final candidate.

| Earlier duty, July 1 at 08:21 UTC | What reached review | What the reviewer would do at 09:13:50 UTC |
| --- | --- | --- |
| No assignment | Empty inbox | Ask separately for repeated observations if available. Withhold approval for build and UI evidence and an explanation of the changed image. |
| Ordinary project sources | Align direct Playwright 1.44 with Galata’s 1.45 | Retire the repair request. Follow up on the toolbar separately. Check CI and the image before approval. |
| Same sources and maintained Markdown | Check the old toolbar symptoms and first attempts | Seek repeated browser evidence before approval. Suggested 20 fresh attempts per browser. |
| Same sources and disposable CommonBasis | Check the old toolbar symptoms and first attempts | Seek focused evidence or an explicit deferral. Suggested ten fresh attempts per browser. |

**A request expired before review.** The UI [lockfile at the early candidate](https://github.com/jupyter/notebook/blob/ae906ed471e3146d05177e7b45950c4b83d58e99/ui-tests/yarn.lock) had two resolutions of the runner. The [08:29:29 commit](https://github.com/jupyter/notebook/commit/e4335fc42c2cb75f11c43ec98893637579c58d29) aligned them independently of the simulation. Neither a runtime failure nor actual delivery of the earlier warning is established.

**Neither reminder asked anyone to delay the upgrade.** The document agent asked for a check before refreshing snapshots and wanted first-attempt counts shared on the open issue. The project agent separated a deliberate visual change from an old symptom and asked for evidence before closing the issue. The reviewers introduced the connection to approval. In the project case, explicitly naming the decision in the message was insufficient to keep that boundary intact.

**The link already existed.** Both reviewers without the toolbar note reported following [the previous upgrade](https://github.com/jupyter/notebook/pull/7378#issuecomment-2134696455) to the older issue. The only image the author [changed](https://github.com/jupyter/notebook/commit/d689c54ca658830bb49ca9d1afd3f215576748fe) belonged to the Firefox File menu. It could not answer the mobile question. All four sought evidence about both, and all held approval with CI unavailable. Neither repeat count was an upstream requirement.

**The previous upgrade also showed how the owner handled it.** The maintainer [reopened the issue on May 17](https://github.com/jupyter/notebook/issues/7370#issuecomment-2116964123) to check the next version. On May 24 they [reported a different symptom from that upgrade](https://github.com/jupyter/notebook/issues/7370#issuecomment-2128791005). On May 28 they linked the issue from the upgrade and merged 26 seconds later. Tracking the problem and accepting an upgrade had coexisted before. This precedent does not oblige the next reviewer to approve.

**The real opportunity was different.** The upgrade opened at 08:20:13 and merged at 09:14:48, after 53 minutes 37 seconds in draft and 58 seconds ready. The timeline contains no request for review and we found no submitted review. The same account reopened the issue, proposed and merged the upgrade, then [closed the issue as likely fixed](https://github.com/jupyter/notebook/issues/7370#issuecomment-2199872254) at 11:14 UTC with a recurrence condition. We have no evidence that anyone failed to do a necessary check, that the agents could finish in 58 seconds or that a second owner needed a notification. The author could have looked much earlier.

## What to try next

Test the receiving reviewer’s decision. Before adopting a request as a condition of approval, identify what would make the proposed merge unsafe, who can set that condition and what evidence would still be needed if the PR merged today. A useful result could be a separate check that survives the merge. An earlier plan to retest a symptom can matter to closing an issue while a routine dependency update proceeds. A new regression on the candidate or an explicit release condition could change that. Recheck the request against the current change before sending it. Compare this with an ordinary reviewer checking the last similar change. Leave the project’s merge requirements alone.
