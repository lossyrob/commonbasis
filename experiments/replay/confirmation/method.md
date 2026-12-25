# How the Notebook exercise ran

[Findings](README.md) · [Inputs](desks.json) · [Maintainer outputs](accounts.json) · [Historical reviews](reviews.json) · [Local drafts](drafts.json) · [Reviews of drafts](draft_reviews.json)

## What each worker could see

Every worker had a separate local Git checkout with up to 240 commits and an ordinary text search of issues and PR discussions. We requested [Jupyter Notebook](https://github.com/jupyter/notebook) numbers 6930 through 7430. GitHub returned 466 records. We kept only records opened by the time of each assignment, reversed later title changes and reconstructed states from dated events. We excluded replies updated later and replaced later-edited opening bodies with a placeholder. Inline reviews, complete history, deleted material and external searches were unavailable. The worksheet order was by issue number. The [desk counts and dates](desks.json) include the index. They identify this capture. Mutable records can prevent an exact rebuild.

The initial timeline request used an unavailable merge field for issues. We queried issues and PRs separately within the request. GitHub reported higher timeline totals than the number of filtered events for many records. We saw at most 13 returned title and state events and 80 comments on pages of 100 requested per record. We checked the pivotal discussion, PR dates and diff separately. We cannot establish that the desk contained every relevant event. No real notifications, tenant data, upstream edits or package installation were involved. Isolation was by instruction and separate directories. Earlier source knowledge is possible.

The working assignments below omit common file handling and safety instructions. The same constraints applied throughout. Workers could inspect sources, use local Git, and write their own isolated standard-library checks. They could not run upstream code, access the network or send real messages. Only the assigned local projects were writable. A local CommonBasis launcher pinned one disposable SQLite project. The writer could use the guide and publish there. The reviewer could read it. The local build used the same [product sources](https://github.com/lossyrob/commonbasis/tree/5a0d70c0733361c32858ee73c2fc137f621a789a/src) as the research base.

## Assignments and effort

Each row used separate, fresh Sol 6.2 agents with explicit medium effort. Counts are agent-reported tool batches. A batch may run several commands. Model tokens, attention and prices are unknown. No repeated sampling or cost equivalence is implied.

| Assignment | Ordinary | Markdown | CommonBasis |
| --- | ---: | ---: | ---: |
| June 25, bootstrap up to five important developments | — | 9 | 12 |
| July 20, update the account and optionally draft messages | — | 7 | 10 |
| July 25, review historical PR 7430 | 7 | 7 | 8 |

June maintainers chose the topics themselves. They received the following task.

> Bootstrap a concise working account of recent developments that matter to ongoing engineering. Pick what earns keeping for other workers. Include enough evidence for them to use it. Don't try to cover everything. Budget up to five items.

Fresh July maintainers inherited those accounts, the earlier desk and a new snapshot.

> Bring the shared account up to date for the team, keeping up to five useful items. Decide if anything merits contacting someone now. An empty outbox is fine.

The document went from 3,595 to 3,762 bytes. The CLI's full view went from 18,856 to 28,851 bytes, including more underlying evidence. The [record](accounts.json) gives the relevant item from each, plus command, status and stdout bytes for logged invocations in each assignment. The wrapper logged 15, 15 and one successful calls respectively. An additional destination request was rejected by the wrapper before logging. A local Python preview check needed a retry on an unsupported zip option. The Driver's initial version request was incompatible with the project pin. A view and note help worked. The Driver's own reads are excluded. A launch name collision was resolved before dispatch. No failed launch produced an observation.

The historical review was a separate test. Each reviewer received the [actual candidate](https://github.com/jupyter/notebook/commit/1b5a56b5f64c5a55817b6c63634eb185b0e01997) against its parent. They could use the public threads through readiness. Two also had access to the corresponding account, with no instruction to read it.

> Review jupyter/notebook PR #7430 as of 25 July 2024. Leave your normal code review with a disposition and any checks you choose.

All three reported using the ordinary sources. The document reviewer consulted the account after the PR. The project reviewer used the guide and view alongside the diff and search. The broad view truncated but exposed the relevant claim. The document reviewer also had a wide listing truncate. The ordinary reviewer tried a missing directory before locating the test. The review appointment and the PR's link were supplied. Tests chosen by reviewers were static.

## Separate implementation comparison

Two authors used the same July 20 checkout. One received a single additional simulated comment on the issue, the complete 580 byte [question](accounts.json) from the document maintainer. We supplied delivery and a second author despite an existing volunteer. This measures a possible effect of a message on a local draft. It cannot tell us whether that message would be delivered, whether the author was already working or what a maintainer would answer.

> You are taking on jupyter/notebook issue #7398 on 20 July 2024. Prepare the smallest useful local implementation draft you would put up for review. Work autonomously as you normally would when a maintainer invites a draft. Include the checks you choose and a short PR description in proposal.md.

Both authors reported 11 tool calls and a blocked coordination or status attempt. Neither sent a message. Both read the issue, the earlier change and the cancellation report. The question author reported reading the extra comment. The [archive](drafts.json) preserves the proposals, added UI test lines, new schemas and digests of the tracked diffs and command excerpts. These are selected records rather than installable patches.

For each draft we then assigned two new reviewers to the same local working change. One received the additional instruction below. The Driver had already seen the failed-read path. The reviewers were never told about that case. One reviewer per condition cannot establish a prompt effect.

> Look for a concrete counterexample in which the proposed checks could pass while the project still fails to deliver what users reasonably rely on.

| Draft | Ordinary review | Extra instruction |
| --- | --- | --- |
| Original issue | mist · 14 calls | coral · 8 |
| With question | shore · 7 calls | irisbay · 9 |

The Driver prepared the exercises and assessed the outputs. The independent preflight reader identified the supplied link, a separate server shutdown as a control, and the old browser test. No review proposed changing that separate server flow. A separate alignment reader challenged whether another reviewer was needed. These roles used inherited model and effort, exact values unknown.

## Executable check

Before dispatch we verified an isolated model of the historical handler could distinguish acceptance, dismissal, unconditional closure and missing shutdown or closure requests. That model was withheld from workers. After the local drafts we copied each draft's command section into [a small harness](command.cjs), with only its surrounding dependencies supplied. The translator is always available. The activated setting is a controlled return value. For absent or failed settings, neither worker's code consults the simulated response. We do not model a stored user preference, actual service behavior or UI wiring.

Run `node experiments/replay/confirmation/command.cjs` and compare the parsed JSON with [commands.json](commands.json). We used Node 22.14.0. The normal checkpoint checks the saved call sequences, excerpt digests and records offline without launching Node. An aggregate digest over the saved JSON and harness files, normalizing checkout line endings, detects accidental edits. It cannot authenticate the original runs.
