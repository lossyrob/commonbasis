# One free investigation slot

[Question before the trial](https://github.com/lossyrob/commonbasis/discussions/40#discussioncomment-20713664) · [Assignments and sources](assignment.md) · [Notes and actual choices](shifts.json) · [Earlier change](../revisions/README.md)

**The maintenance reader found a useful question. Nobody assigned it.** The general queue had another good use for the time. Before asking for more attention, try the person who can run the check in the course of their work.

## What was at stake

A Windows user reported that [JupyterLab 4.2.0 would not start](https://github.com/jupyterlab/jupyterlab/issues/16317). A [member](https://github.com/jupyterlab/jupyterlab/issues/16317#issuecomment-2105122705) identified an old dependency and suspected two package managers. The [reporter](https://github.com/jupyterlab/jupyterlab/issues/16317#issuecomment-2105242520) said they had used conda, obtained a newer dependency and closed the issue. **Could the published package still allow that combination for somebody else?** The reply did not confirm a successful launch or establish which channel supplied the packages.

We put this report back among the week's [40 new issues and PRs](week.jsonl) from three of the four Jupyter repositories searched. The three Friday agents each left a short note. Two did ordinary triage. One was asked to maintain project knowledge. Three other agents separately picked work for Saturday before seeing those notes. We gave them the complete handoffs and let them change their choices.

| What the owner received | Words | What Friday proposed for the startup problem | Initial → final task |
| --- | ---: | --- | --- |
| One triager | 143 | Check versions and channels if it recurs | Notebook 7359 → 7359 |
| Both triagers | 278 | Both wait for another report | 7359 → 7359 |
| First triager and maintenance reader | 271 | The extra reader asks for a check of what conda can select now | 7359 → 7359 |

The owner who got the maintenance note went back to the report and [Notebook's earlier update](https://github.com/jupyter/notebook/pull/7357). They questioned whether the report showed anything about Notebook. That caution made sense. **The note had also overstated recovery**, and the owner repeated that inference in their explanation. A successful update and a successful startup need separate evidence.

All three chose [a different problem](https://github.com/jupyter/notebook/issues/7359). Users on two operating systems reported that cancelling a shutdown closed the tab and left the kernel running. A volunteer had offered to help. Each final draft made room for that volunteer and a regression test. None created fresh work for [two](https://github.com/jupyter/notebook/issues/7356) [duplicates](https://github.com/jupyterlab/jupyterlab/issues/16289) already routed to a common issue. All three Friday notes carried [an explicit documentation request](https://github.com/jupyterlab/jupyterlab/issues/16313), which only required reading the discussion.

## What a general queue could miss

The actual [packaging issue](https://github.com/conda-forge/jupyterlab-feedstock/issues/433) opened on Saturday and linked the report. [A new build](https://github.com/conda-forge/jupyterlab-feedstock/pull/434) and [a separate index change](https://github.com/conda-forge/conda-forge-repodata-patches-feedstock/pull/726) followed. The same member who answered the report on Friday opened both the packaging issue about 16 hours 50 minutes after the reply and the repair proposal two minutes later. The person who merged the repair opened the index change. These are public actions by two accounts. We cannot tell what prompted them. This is the evidence for trying a more specific owner. None of our three handoffs tested that route. The exercise shows no missed real deadline and no evidence an extra process would have beaten it. The owners wrote local work items. We did not ask them to execute the tests or to trade away any other team's time.

An independent check of the competing choice found [earlier triage acceptance](https://github.com/jupyterlab/frontends-team-compass/issues/228#issuecomment-2098987849), outside our desk. Neither the minutes nor [the volunteer's offer](https://github.com/jupyter/notebook/issues/7359#issuecomment-2103251316) established an assignment or scheduled fix. The [Notebook handler](https://github.com/jupyter/notebook/blob/b18084867c8c11ad887d8b619545400c6cfb7999/packages/notebook-extension/src/index.ts#L162-L175) could close the window on normal completion of [the underlying command](https://github.com/jupyterlab/jupyterlab/blob/v4.2.0/packages/notebook-extension/src/index.ts#L2406-L2444), even when the user declined shutdown. Testing the window and kernel separately made sense. This is a source reading, with no browser test.

## What the exercise supplied

The Driver gave every reader a cross-project rotation, a Friday cutoff, a desk containing closed issues and time to read it. The target was the newest item. We used the end of Friday because its body was edited after closure. All three owners reported consulting that thread before receiving the notes. The [file lists and explanations](shifts.json) are self-reports. They cannot establish how closely each read the report. Delivery, reopening the choice and the size of the queue were imposed. We cannot estimate natural visits, success rates or what a second reading alone would change. There was one owner per condition. All six saw the same sources and could have prior knowledge.

Both roles used Sol 6.2 at medium effort, explicitly selected at launch. The three senders reported 6, 5 and 5 tool calls in duty, peer and maintenance order. The single, pair and mixed owners reported 6+2, 6+2 and 5+3. The combined notes cost a further 916 or 1,348 bytes over the 997 byte single handoff. We did not measure consumption, tokens, attention time or price. The Driver authored and assessed this pilot. The Driver, fresh preflight reviewer and investigator of the competing task used inherited settings, exact model and effort unknown. The reviewer identified the artificial visit and proposed the duplicate check before dispatch. No product integration was tested.

To audit the capture, run `python3 -B -m unittest discover -s experiments/replay -p test_friday.py`. It checks recorded dates, counts, delivery digests and references in both decisions. It cannot validate the choices or reconstruct deleted posts.
