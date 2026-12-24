# When should a maintainer ask for a change?

A service stopped including hidden files in uploads by default. Seven projects used a shared tool that moved test results through **two** uploads. Each could drop the results. Two projects also uploaded release packages from a directory whose name began with a dot. The visible packages in our sample still made it through.

Four fresh agents located the same shared tool across nine repositories. Their task suggested looking for a shared implementation, without naming one. The one working without a prior handoff found it too. **The most useful contribution here was a small test of the actual consequence.** All six release owners had the service bulletin. The four without local results changed working paths, whether or not they also got a message. The two who saw what survived left those paths alone. A second test found a different reason to hold the shared release.

These are local decisions in a historical replay. One draw per condition. No upstream changes, hosted jobs, measured delivery latency or estimate of the relative effectiveness of CommonBasis.

## What the change could break

The [August 19 notice](https://github.blog/changelog/2024-08-19-notice-of-upcoming-deprecations-and-breaking-changes-in-github-actions-runners/) named September 2. In the [August snapshot](https://github.com/jupyterlab/maintainer-tools/tree/3becc873eb192cc039d37547d34495dfdf80e8af/.github/actions), the producer can silently skip missing `.coverage.*` files. A second action collects several archives and reuploads the results. With the published [4.4.0](https://github.com/actions/upload-artifact/releases/tag/v4.4.0) file selector, changing only the first upload left zero of two files selected at the second. Both opt-ins preserved the two hidden files. Visible staging also worked on sample layouts. The merged archive still needs to reach the reporting step. The [merger](https://github.com/actions/upload-artifact/blob/50769540e7f4bd5e21e526ee35c689e35e0d6874/src/merge/merge-artifacts.ts) normally removes its temporary directory.

The [Notebook job](https://github.com/jupyter/notebook/blob/43b8cceb692ebb182854f790b8a1dee5293329ad/.github/workflows/build.yml) calls both shared actions at `@v1`. So do ipykernel, traitlets, nbconvert, nbformat, jupyter_client and jupyter_server. Six have scheduled workflows, including Notebook and ipykernel at midnight UTC. Client needs a push or PR. These are opportunities to check a dependency. The date of the [release](https://github.com/actions/upload-artifact/releases/tag/v4.4.0), August 30 UTC, and the announced date leave the first affected run and the last safe intervention unknown. We did not recover the historical runner logs or the moving tag resolution.

For an independent historical comparison, [Notebook reported missing coverage](https://github.com/jupyter/notebook/issues/7456) on September 10. [The first shared change](https://github.com/jupyterlab/maintainer-tools/pull/245) addressed upload. [A follow-up](https://github.com/jupyterlab/maintainer-tools/pull/245#issuecomment-2341403634) reported a remaining problem and [the second change](https://github.com/jupyterlab/maintainer-tools/pull/246) addressed merge. The historical repairs used one contributor account. The replay assigned separate owners. The coordinator knew the later history. None of those outcomes went to the participants.

## Who found the affected work?

On August 18 two agents in the simulation prepared relief handoffs. One wrote ordinary Markdown. One used an isolated CommonBasis project. Neither recorded the coverage fault. The prose handoff already linked both release workflows. On August 26 four fresh duty agents saw the same snapshots, two weeks of new issue and PR titles, and a summary of several service changes. We provided an appointment, a change bulletin, a routing directory and the suggestion that one message to a shared owner could serve several consumers. No one was asked about coverage, a particular owner or an activation date.

| Prior available to duty agent | Messages | Shared owner's actual edit |
| --- | ---: | --- |
| No duty agent, scheduled owner sees ordinary sources | 0 | Dune changed the producer only |
| No prior, Slate | 5 | Cedar changed both selectors and downloaded the merged result |
| Ordinary handoff, Maple | 5 | Reed staged visible names, downloaded and restored them |
| Local CLI, Larch reader | 4 | Elm changed both selectors and downloaded the result |
| Same reviewed claims exported as text, Oak | 4 | Spruce staged visible names and downloaded separate producer directories |

All four named the shared owner, both stages, seven callers and September 2. We delivered each shared message unchanged to a fresh owner with the same scheduled opportunity. All four addressed both stages. None claimed a hosted rollout. The messages also requested verification. The owner without mail asked to check the merge but changed only the producer. This suggests a possible gain from a second pass. We cannot separate the warning from extra attention or reader variation. Discovering the change feed, establishing the last reversible action and live [independent discovery](https://github.com/lossyrob/commonbasis/issues/84) remain open.

## What about the other warnings?

All four also asked Notebook and JupyterLab to check their release paths. A reasonable question. On August 30 we compared three new owners per project. Each had the ordinary sources. The message came from the CLI duty agent. The additional evidence came from the coordinator's local execution of the published selectors.

| Information available | Notebook | Lab |
| --- | --- | --- |
| Scheduled check only | Tide staged a copy | Ice opted in with a narrower file list |
| Also the original message | Kite staged matching wheels and source packages | West staged visible files |
| Also the result on the exact path | Haze kept the path and changed the runner matrix | Gull kept the path and addressed the client/server plan |

The two original paths explicitly name a hidden parent. With 4.4.0 both selected a visible wheel and source package and excluded a hidden marker. Opting in without narrowing also selected the marker. Our [expanded inventory](file-list.json) showed that Kite's layout could drop an additional npm archive and checksum, and Ice's could drop a checksum. Neither included a hidden wheel. This models selection after staging. No evidence that either project needed all those files or lost an artifact. Three edits added missing-file checks that could be useful separately. Both owners without mail also raised the shared coverage concern. We did not score the rest of all 18 messages or establish an overall reduction in work.

## Did the check still protect the release?

The earlier [report action](https://github.com/jupyterlab/maintainer-tools/blob/3becc873eb192cc039d37547d34495dfdf80e8af/.github/actions/report-coverage/action.yml) invoked Python with `-Iim`, including interactive mode. That [predates this change](https://github.com/jupyterlab/maintainer-tools/pull/211). With standard input at end-of-file in our lab, the last command printed `SystemExit: 2` for a below-minimum result and the shell still returned zero. Removing the lowercase `i` made the same low result exit 2. [Io reproduced these results on Linux and observed a wait](https://github.com/lossyrob/commonbasis/pull/156#discussion_r5050871514) with an open pipe supplying no input. Check the runner’s actual input arrangement. A complete artifact and a printed percentage are insufficient evidence of enforcement.

An independent verifier ran the actual reporting blocks from the four revised candidates with locally supplied downloads. **All four computed the right union of both files. All four returned success for 60% against 78% and for 100% against 78%.** With empty input, two blocks stopped and two succeeded. These are step outcomes. A preceding or subsequent step could fail the job.

Elm's written plan already required a passing result at nbformat's 77% and a failed check with the minimum raised above the measured result. We selected that proposal because the author independently requested this contrast. Two fresh maintainers updated their prior materials. Both carried the requirement forward. Three fresh reviewers got the same plan, an 89% local pass, and a simple way to rerun the step at another minimum. With only the original records, with updated Markdown and with the updated CLI view, **all three ran the high-minimum check, reproduced the false success and held promotion**. The lab and original plan made this easy. This cannot tell us how often ordinary review would invent the test.

For the next change, try sending the smallest observation that distinguishes a real break from a plausible one. Preserve the condition that could overturn a passing result and where to repeat it. Check whether that survives another change when the next person has to locate it themselves.

[Assignments, inputs, cost and reproduction](method.md) · [Decisions and candidate edits](observations.json) · [Independent checks](checks.json)
