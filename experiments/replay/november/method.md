# How to interpret this comparison

We knew the incident and selected the release. We separated the investigator sessions and gave them [dated source exports and local instructions](sources.json). All eight working agents used explicit gpt-6.2-sol with medium effort, including both early authors. Driver and early verifier had inherited settings, exact effort unverified. The local exercise permitted only static inspection and standalone standard-library checks. Nobody imported an upstream package, started a service or contacted anyone. The Driver supplied appointments, trees and the one-batch retrieval service. Cutoffs apply to desk material, with no way to exclude prior model knowledge.

## Who saw what?

The [index](openings.txt) lists issue and PR opening titles and dates on the server repository since the [2.0.0 release](https://github.com/jupyter-server/jupyter_server/releases/tag/v2.0.0). The GitHub GraphQL query walked both collections in creation order and used the earliest available previous title for 29 renamed items. The initial pull-request check mistakenly compared filtered renames with the count of all timeline events. We corrected it and checked that each filtered list had fewer than the ten requested events. Four numbers were missing between 1119 and 1365. The later availability of URLs, titles and threads may differ from the original service.

- First shift, 15 November. Lime and the prior CLI author had just 2.10.1 and 238 openings through 17 UTC. Each requested #1345, #1359 and #1360. Lime wrote a note. The other used the same pinned disposable local CLI setup as the [August comparison](../august/method.md), leaving four reviewed claims through event 8. The archive retains the text and evidence paths without repeated source excerpts, user or project identifiers.
- Release review. All three readers had the three threads and 243 openings. Wood had no handoff. Plum also had Lime's note. Cloud had the CLI view (sky in the task template). The assignment gave the release plan without naming the feature or PR. A draft mentioning the PR was removed before dispatch. The candidate and stable trees made the change easy to locate.
- After release. Everyone had the same openings, the three prior threads and 2.10.1 and 2.11.0. Palm received no review or candidate and requested Jupytext plus #1363. Spruce and Acorn both received the candidate and Wood's review. Acorn also had the extra sentence in the template. Acorn requested Jupytext plus #1172 and #1244. The archives include each final disposition and unsent drafts. Earlier draft versions of individual checks are unavailable.

Each shift permitted one batch of up to three public records by name. The Driver returned the requested tree or a dated thread containing the opening, comments available by then and dates of review submissions where applicable. Later activity can hide earlier text. Thread fingerprints apply to these local extracts, not raw web pages. No general search, full Git history, CI runs, wheel installs or live usage telemetry were available.

The independent verifier identified the ordinary fallback question and the separate response requirement using a November 12 development snapshot. The reviewer already knew which extension to inspect. The operating agents chose the released version. The first attempt to reuse the check failed because the older release used different packaging paths. [read.py](read.py) uses those actual paths. From this directory run `python3 -B read.py STABLE NEW EXTENSION` on clean exports of the version IDs in [sources.json](sources.json), once with candidate and once with 2.11.0 as NEW. It parses 11 files (316,243 bytes) in each case and exercises argument binding. Tree fingerprints follow the [August procedure](../august/method.md). This does not verify all the separate directory, write or other concerns in individual recommendations.

## Partial costs

| Session | Reported work |
| --- | --- |
| Lime | 13 calls, 1,084-byte request, 5,538 bytes of delivered threads, 3,524-byte note |
| Prior CLI author | 15 shell calls including 13 CLI invocations, 135,223 bytes of CLI output, 6,676 retained passage bytes. Wrote an 814-byte request and received 5,538 bytes of threads |
| Wood | 9 calls, 16 shell invocations. Corrected a class name, then checked 145,872 source bytes |
| Plum | 10 calls, 14 shell invocations, 110,069 source bytes parsed |
| Cloud | 11 shell calls including one 20,160-byte view. Parsed 110,069 source bytes |
| Palm | 16 calls, 634-byte request, 62,649 measured source and arrival bytes. Three corrections to the scratch check before success |
| Spruce | 15 calls. First check could not locate the handler. Corrected it, 100,368 source bytes parsed per attempt |
| Acorn | 15 shell calls, 945-byte request, 64,538 measured bytes plus excerpts. Two check errors corrected |

These figures count different work. The bytes in a tree, output printed, input read and material retained are separate measures. Model tokens and dollars were unavailable.
