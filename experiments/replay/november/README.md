# When a release goes ahead anyway

Imagine reading yesterday's recommendation to delay a release. The package went out this morning. The recommendation has expired. **Who still needs the reason behind it?**

Three fresh reviewers all found an API incompatibility before the simulated release. None named the extension that later reported it. Three new maintainers saw the public release, before that downstream report. All drafted an escalation for the release team. Two got as far as checking the real extension. One also drafted a note to its maintainers.

| After release | Requested extension source | Verified the incompatible call | Drafted a note to that team |
| --- | --- | --- | --- |
| Ordinary records alone | Yes | Yes | No |
| Plus one earlier review | No | No, tested a local example | No |
| Same review plus a request to check a real example behind a changed assumption | Yes | Yes | Yes |

**How did the agents find Jupytext?** The [index](openings.txt) named Jupytext in the title of issue 1244. Both [source requests](outcomes.json) went further and named `mwouts/jupytext`. A [check of the retained workspaces](https://github.com/lossyrob/commonbasis/pull/160#discussion_r5051344558) found no mention of `mwouts` in the initial materials. Prior knowledge may have helped. We cannot tell whether the agents knew the project, remembered the incident or inferred the repository name. The later compatibility check can be reproduced separately.

The ordinary reader did some of the best work. One observation per condition cannot say the extra sentence helped or the review got in the way. Nobody delivered these drafts. No recipient, disposition or avoided break can be inferred.

## What actually changed?

The server had introduced an optional request parameter. An ordinary request that omitted it still passed a new keyword, set to zero, to the component that opens files. The built-in implementation accepted it. The [existing extension](https://github.com/jupytext/jupytext/blob/1fd729079211ea6758034fc4ff803247f9b5609d/jupytext/contentsmanager.py#L181) had a fixed argument list, so its method would fail before its own code ran. This assumes the extension loaded successfully and its manager was selected. No particular installation was observed.

Dropping the keyword alone leaves another possible break. A custom manager can return just the nine fields the earlier server required. The newer validator also requires the new field, even on an ordinary response. This second example does not establish that Jupytext returns only those nine fields. See the [static comparison](read.py).

## A decision that was still open

**[Timing follow-up](timing.md)** · The appointment we supplied came before a report but too late to influence an actual distribution merge. The existing review request had been recorded just one second after that PR opened.

We first looked for an active distribution decision between two public reports, 17 hours and 3 minutes apart. The [packaging update](https://github.com/conda-forge/jupyter_server-feedstock/pull/139) we checked had already merged. Other proposals were not enough to demonstrate exposure or a pending decision in that interval. One repository's records were unavailable. We moved earlier.

| Date in November 2023, UTC | Public history and simulated appointments |
| --- | --- |
| 15, 17:00 | Two independent maintainers prepared general reminders after 2.10.1. Each requested the same three threads. Neither chose an extension. |
| 19, 04:23 | [Server change merged](https://github.com/jupyter-server/jupyter_server/pull/1363). A maintainer [planned a minor release](https://github.com/jupyter-server/jupyter_server/pull/1363#issuecomment-1817741256). |
| 20, 10:00 | Three fresh reviewers could inspect the candidate, the stable tree, 243 openings including [an earlier Jupytext issue](https://github.com/jupyter-server/jupyter_server/issues/1244), and the three requested threads. No one requested more records. All recommended holding this candidate. |
| 21, 11:24 | [2.11.0 released](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.11.0). Only the changelog and version differed from the candidate in our exports. The simulated recommendations played no role in this history. |
| 21, 20:00 | After-release shift. Two agents requested Jupytext by name and received its [latest prior GitHub release](https://github.com/jupytext/jupytext/releases/tag/v1.15.2). |
| 21, 23:12 | [Jupytext report](https://github.com/jupytext/jupytext/issues/1165). |
| 22, 16:15 | [Upstream issue](https://github.com/jupyter-server/jupyter_server/issues/1366). |
| 22, 16:26 | [Another downstream report](https://github.com/ploomber/ploomber/issues/1144). None of our drafts reached or named that project. |
| 24 and 27 | [Compatibility fix merged](https://github.com/jupyter-server/jupyter_server/pull/1367) and [2.11.1 released](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.11.1). A [later report](https://github.com/jupytext/jupytext/issues/1165#issuecomment-1828817913) described a successful launch. |

The last four rows were withheld. The shift before the first report was assigned by the study. That three-hour lead describes an opportunity we selected, with no evidence that a real watcher would have opened it. We have no reason to assume another known user could be discovered by the same route. A search for “ploomber” on server issues and PRs created before November 21 returned no matches when checked later.

A useful handoff would distinguish the intent to hold a release, the reason it was in doubt, who still depends on that behavior, and which of those people have actually heard. One could do that in the release issue. We have no evidence here to require a separate publication.

[Appointments, coverage, effort and replay](method.md) · [Archived work](outcomes.json)
