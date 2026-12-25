# What was still possible at the time of our visit?

[Return to the November comparison](README.md) · [Recorded UTC times](times.json)

**We chose an appointment before the first report, but after another real decision.** On November 21 the server release appeared on GitHub at 11:24:06 UTC. The packaging PR opened at 14:07:02, GitHub recorded review requests at 14:07:03 and it merged at 14:22:52. We sent our maintainers in at 20:00. They still had time to prepare a warning before [the 23:12 report](https://github.com/jupytext/jupytext/issues/1165). They could no longer influence that merge.

The [actual packaging recipe](https://github.com/conda-forge/jupyter_server-feedstock/blob/e908400a0133ab25c6cb9f13672ae4d6fefebd2f/recipe/meta.yaml#L53-L76) names JupyterLab and its server as downstream checks. Neither of the two reporting projects is on that list. The recipe does not establish what ran, whether this distribution was involved in either incident, or that delaying it would have helped. We chose this channel knowing the incident.

## Was that unusually fast?

We kept this distribution fixed and took the three stable GitHub releases on each side of 2.11.0 by publication time. Each had one corresponding version PR. Durations end at the packaging merge. These are minutes and seconds.

| Server release | Packaging PR | From GitHub release | From PR opening |
| --- | --- | ---: | ---: |
| [2.9.1](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.9.1) | [135](https://github.com/conda-forge/jupyter_server-feedstock/pull/135) | 193m 51s | 21m 55s |
| [2.10.0](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.10.0) | [136](https://github.com/conda-forge/jupyter_server-feedstock/pull/136) | 179m 41s | 24m 33s |
| [2.10.1](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.10.1) | [138](https://github.com/conda-forge/jupyter_server-feedstock/pull/138) | 31m 32s | 22m 58s |
| **[2.11.0](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.11.0)** | [139](https://github.com/conda-forge/jupyter_server-feedstock/pull/139) | 178m 46s | 15m 50s |
| [2.11.1](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.11.1) | [141](https://github.com/conda-forge/jupyter_server-feedstock/pull/141) | 25m 37s | 17m 05s |
| [2.11.2](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.11.2) | [143](https://github.com/conda-forge/jupyter_server-feedstock/pull/143) | 24m 11s | 16m 59s |
| [2.12.0](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.12.0) | [144](https://github.com/conda-forge/jupyter_server-feedstock/pull/144) | 182m 23s | 39m 53s |

The incident had the shortest PR window, but six of the seven closed within 25 minutes. In all seven, a review request was recorded one second after opening. None had a submitted GitHub review recorded by merge. Neither fact tells us whether anyone read a message or considered compatibility elsewhere.

A request can also arrive before the work is specific. The timelines of [138](https://github.com/conda-forge/jupyter_server-feedstock/pull/138), [141](https://github.com/conda-forge/jupyter_server-feedstock/pull/141) and [143](https://github.com/conda-forge/jupyter_server-feedstock/pull/143) show a generic title at opening. They named the version 97, 330 and 12 seconds later respectively. A reviewer relying on the initial title could miss the connection. These timestamps do not tell us when someone could first infer the version from other sources.

## What might change the outcome?

Suppose a periodic check starts on the next UTC quarter hour, with perfect visibility. We compare it with immediate handling of a request. These are optimistic time budgets for starting an investigation, even when the title was still generic. If the check takes no time, even starting from PR opening fits all seven. Allow ten minutes for work and the answer changes.

| Possible starting point | Finished before merge with ten minutes of work |
| --- | ---: |
| Next quarter hour after release publication | 7 of 7 |
| Next quarter hour after packaging PR opens | 4 of 7 |
| Immediately on the existing review request | 7 of 7 |

At 14:15 the incident PR had only 7m 52s left. Moving the timer changes the comparison. With up to fifteen minutes of waiting and ten minutes of work, six releases but only one PR leave more than 25 minutes. Ten minutes is an illustration. We did not measure work duration or notification delivery here. Starting at publication assumes the relevant dependency can already be identified. A result may still need to be matched to the version actually proposed. None of the six neighboring releases is labeled safe or broken.

**First try to use the review request that already exists.** Test whether preparing the relevant comparison upstream and making it available at that request changes what the receiver does. Measure delivery and response before adding a second interrupt. If the window closes, identify the next action still available to the affected user.

## Recheck

Compare the release API's published_at with each pull request's created_at and merged_at. We used public GitHub releases excluding drafts and prereleases, matched the package title with or without a leading v on the version, and checked each merge against its issue timeline. For each PR take the earliest review_requested event and look for a submitted review by the merge time using the pull request reviews endpoint. Each timeline and review list fit a single 100-item page. A missing review is recorded as null. For title changes we used the timeline rename to the final version, with null when no such rename appeared. Publication here refers only to GitHub. The PR may track another channel. We did not establish PyPI upload, distribution publication or end-user installation times.

The [offline check](../test_november.py) rounds up each input timestamp to a UTC quarter hour for the periodic comparisons. Work has to finish strictly before the recorded merge. It checks the arithmetic on the saved observations. A fresh check of the sources requires GitHub.
