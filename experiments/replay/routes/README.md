# Would a link have reached the old decision in time?

[Earlier owner exercise](../toolbar/README.md) · [How the two accounts were made](../confirmation/method.md) · [Recorded lookups](capture.json) · [Recount](audit.py)

**Two routes were available at opening. Both needed more than an exact address.** Notebook's maintainer had [reopened a mobile toolbar issue](https://github.com/jupyter/notebook/issues/7370#issuecomment-2147654637) for the next JupyterLab update. An exact lookup of the [next PR](https://github.com/jupyter/notebook/pull/7416) or its first comment could not find that promise in the June account. Waiting for a reply on the old issue would find the promise **1 hour 59 minutes 49 seconds after merge**, when the maintainer was already [closing it as likely fixed](https://github.com/jupyter/notebook/issues/7370#issuecomment-2199872254).

A reviewer could take a different route as soon as the PR opened. Read the previous upgrade. [One sentence](https://github.com/jupyter/notebook/pull/7378#issuecomment-2134696455) points to the mobile issue. Both earlier reviewers without a toolbar reminder reported following that route at their assigned review. Whether anyone would have been there at the right time remains open.

## Try the cheap route first

We knew this example when we chose the rule. For **all four** PRs opened during the two intervals below, take the first three alphabetic words of the title, lowercased. Read the highest numbered earlier merged PR with the same opening words, then look for other Notebook threads in its available description and general comments.

| New PR | Earlier matches | What the most recent by number led to |
| --- | ---: | --- |
| [#7416](https://github.com/jupyter/notebook/pull/7416) JupyterLab alpha 1 | 22 | #7378 led to #7370. The issue was open. |
| [#7419](https://github.com/jupyter/notebook/pull/7419) migration guide | 0 | No predecessor by this rule. |
| [#7423](https://github.com/jupyter/notebook/pull/7423) JupyterLab alpha 2 | 23 | #7416 had no recoverable link out to a different Notebook thread. #7370 was now closed. The new PR's own opening text was unavailable. |
| [#7430](https://github.com/jupyter/notebook/pull/7430) shutdown dialog | 0 | Its own description already linked [#7398](https://github.com/jupyter/notebook/issues/7398), 15 seconds before the preview comment. |

This was an exploratory search rule, selected after reading the examples. For #7416 the available title index was 49,588 bytes over 455 records. The predecessor and issue added 740 and 4,025 bytes. A local search can filter that index. No reader had to consume every byte. The original June notes and project view were 3,595 and 18,856 bytes, respectively. Both required someone to choose that issue earlier and a reader to recognize the new PR as the promised update.

**The maintenance question changed between those upgrades.** Both earlier accounts said to retest at the next update. Both July 20 accounts said to reopen on recurrence. A reader who kept applying the old instruction to #7423 would be pursuing a different question. We have no maintained snapshot between the July 1 closure and the July 11 opening, and no evidence anyone made that mistake. Check the cited issue before turning the old reminder into a hold. Missing a link to a closed issue need not be a failure.

## An easier route through the new PR

[Io pointed out](https://github.com/lossyrob/commonbasis/pull/170#discussion_r5052668468) that the PR's own [release link](https://github.com/jupyterlab/jupyterlab/releases/tag/v4.3.0a1) was outside the original Notebook-only comparison. GitHub dates both publication and update to June 28, before the PR opened. The [tagged changelog](https://github.com/jupyterlab/jupyterlab/blob/v4.3.0a1/CHANGELOG.md) also names [the toolbar repair](https://github.com/jupyterlab/jupyterlab/pull/16409). Both June accounts mention its number in prose.

We checked **all 36 distinct JupyterLab PR numbers** linked as `github.com/jupyterlab/jupyterlab/pull/<number>` in the 10,306-byte release description. Exactly one, 16409, appeared in the five prior claims and in the Markdown. The CLI's text search at the June pin found the same toolbar claim. Exact source lookup on the release and each of the 36 URLs found nothing. None was a cited locator. The [follow-up](release.json) records those additional calls separately. The 36 text replies totalled 2,722 bytes. One local scan of either account can do the same comparison. Check the repository and meaning of a numeric hit before acting on it.

This route answers whether the release listed the repair. The predecessor route supplies the earlier owner's reason for a retest. Neither demonstrates the new build passed that test. We tried this after review, with the desired number already known.

## What a source lookup could recover

We replayed 69 general comments against the five project claims available at the **start** of each interval. A match selects a comment and claim to inspect. Two retrospective readers marked eight such pairs worth revisiting across seven comments, plus four possible pairs. The other 333 pairs were unmarked. Treat these as judgments about the supplied material.

| Search each prior account by | Pairs returned | Marked material | Possible | Unique calls across both visits | Reply bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact new comment URL | 0 | 0 | 0 | 69 | 5,175 |
| Parent issue or PR | 7 | 5 | 1 | 26 | 2,023 |
| Parent plus other Notebook threads mentioned in the comment | 7 | 5 | 1 | 29 | 2,275 |
| Parent plus Notebook threads in the available parent description | 8 | 6 | 1 | 30 | 2,377 |

**The extra hit was already in the PR description.** The two misses were a [preview comment](https://github.com/jupyter/notebook/pull/7416#issuecomment-2199532091) on the toolbar upgrade and a [request to retry a release](https://github.com/jupyter/notebook/issues/7427#issuecomment-2245754420) linked by a reader to a release question. That same comment matched a separate claim about windowing. A reader could reasonably reject both preview comments as evidence in their own right and reject the release inference. Excluding those three pairs leaves five of five reachable by parent alone. Three are successive comments on one issue. None of these counts measures a prevented error.

**An old account and a future account make opposite mistakes.** Reusing June for the second interval would lose all three matches on #7427. The July refresh had added that issue to the windowing claim. Searching July's account for the first interval's exact comment URLs would appear to find four, three rated material. Those comments had become citations in the meantime. Using that score for early discovery would reward hindsight.

## How to check

Run `python3 -B experiments/replay/routes/audit.py` from the repository root. The [tests](../test_prior_routes.py) also compare the saved CLI answers with direct membership in the source lists. Recounting uses the recorded inputs. It does not refetch mutable posts or recreate the authors' judgments.

- The [Notebook desk](../confirmation/method.md) supplied 466 records from numbers 6930–7430. We kept comments created after June 25 00:00 UTC through July 20 00:00 (55 on 19 threads), then through July 25 11:55:39 (14 on seven), all in 2024. We excluded comments updated beyond each cutoff. Two retained comments had been edited within their batch. Neither matched the parent or description rule. There were no inline reviews in this input.
- The two readers each saw one entire batch with end-of-batch titles and states, plus the prior five changes. Each used three tool calls with inherited settings. They had no search results. A title could already say merged. The Driver chose the comparisons and interpreted their output. The direction reviewer independently recounted the principal results. Exact inherited model and effort, tokens, prices and owner time are unknown. The [earlier authors](../confirmation/method.md) used Sol 6.2 medium.
- `arrivals` preserve times and links. Rating indices start at zero in each batch. `body` is null for nine comments on two threads whose parent descriptions had later edits. An empty list means no recognized reference. We used same-repository issue or PR URLs and bare four-digit references resolving to records in the desk. The comment comparison omitted links to other repositories. For the opening test, we reversed later title changes and used only records available by each opening. The archive includes the matches, whole index sizes and digests. It cannot validate completeness of the historical source.
- We used `find --source URL --at PIN` with the earlier disposable SQLite project at revision 5 through event 10 and revision 9 through event 18. The saved `lookups` include 101 distinct reads across the two pins including controls. `contrast` adds 93 reads for cross-checking the opposite intervals. All 194 results in this original comparison agree with a plain list of cited URLs from those two views. A local index over the same citations suffices for this step. The separately authored Markdown chose different subjects. Its links reached six comments by the parent and description rule. It cannot be scored against the other author's five claims.
- Call counts deduplicate each address within one pin. Without that reuse the description rule would have required 75 reads returning 5,908 bytes. Following each distinct selected claim once per pin with `trace` adds four reads and 14,417 bytes. Reading both project views once returns 47,707 bytes in two calls. These are stdout sizes from this build. They exclude setup, collection, interpretation and upkeep. They imply no particular cost or latency advantage.

The next useful comparison is whether a real owner changes a planned action in time after looking up the earlier commitment. More matching rules on these examples would not answer that.
