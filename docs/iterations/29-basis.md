# What still holds across ten reports

Crank 35 · [Question](28-rereview.md#proposed-next-crank) · Evidence through Crank 34 at `2997d97`

**The [proposed opening](22-opening.md#proposed-opening) still fits the evidence.** The report it links to changed nine times from the copy the readers received. Six changes came after the draft was recorded. None required changing the opening, making a new promise or asking Rob to resolve a conflict. This supports preparing a candidate. Rob has yet to decide on adoption.

## What I checked

I held the 3,091-byte preview fixed and followed the links at each revision. The [reading copy](23-readers.md#what-was-held-back) used the Crank 25 checkout at `dcb31d1`. The [draft](22-opening.md) entered history at Crank 28, `d74fadc`. Applying its wording to the first three reports is a retrospective check.

| Claim | What supports it | What would reopen it |
| --- | --- | --- |
| Use evidence to compare designs, revise plans and check earlier work | [Endorsed purpose](../intent/conversation.md#u12) and [earlier editorial recommendation](05-readme-intent.md#recommended-wording). The [three loops](../intent/design-review.md#three-loops) added in Crank 30 distinguish maintenance of knowledge and changes to the model. Both fit the purpose. | A change of purpose or an assertion that all this works automatically |
| Different tools could cooperate while teams keep their workflows | [Rob's direction](../intent/design-review.md#one-project-and-many-software-factories) and the [design example](../design/overview.md#how-factories-could-participate). The latter explicitly leaves cross-platform operation unproven. | Requiring one workflow or claiming an available integration |
| A local checkpoint shows the work checked and proposes what comes next | All ten reports identified the completed task and linked to an existing record at that revision. Each proposed one bounded task. The [earlier example](19-changes.md) and [operating record](03-local-loop.md#operator-checkpoint) show why the action matters. | Losing the result, evidence link or next recommendation. At a decision boundary the recommendation can be to wait for a choice. |
| A person decides what to authorize | The [earlier operating instructions](https://github.com/lossyrob/simplex/blob/d2e96c9e59f829e7f1a880e8d462717c5ba932ac/AGENTS.md#one-local-turn) and [checkpoint](03-local-loop.md#operator-checkpoint) keep dispatch separate from forecasting. One approval could cover several conditional steps. | Delegating a new decision or treating a forecast as permission |

The nine routine updates changed which result and next action to display. The longer account also records limits worth carrying forward. The reader comparison had prior exposure, and [two warnings could disappear](26-regression.md) with a narrower checker. These affect how to adopt the text and what to claim about the experiments. They leave the wording supportable. No row demonstrates an agent's ability to find an unknown contradiction.

## How much to read

The two direct links lead to the design overview and the pause report. Only the report changed. I also considered the five supporting files named in [the draft's evidence table](22-opening.md#read-back-in-context). The turn log grew every time. The design review grew once. The other three were unchanged.

For the comparison I used this 153-byte reminder once per update.

> Check the purpose and workflow choice. Sharing across tools is a goal. Verify the checkpoint still shows evidence and a proposal. People authorize work.

| From starting point to Crank 34 | File changes | Changes with context and reminder | Reread only files that changed |
| --- | ---: | ---: | ---: |
| Reading copy, direct links | 9 | 24,480 bytes | 23,228 bytes |
| Reading copy, all seven sources | 19 | 47,344 bytes | 856,620 bytes |
| Recorded draft, direct links | 6 | 15,958 bytes | 15,482 bytes |
| Recorded draft, all seven sources | 13 | 31,034 bytes | 590,371 bytes |

**Read the short report in full. Start with the changes for the growing log.** In the six updates after drafting, the difference for the short report was only 476 bytes. Without the reminder the comparison would reverse. The large difference for the seven sources mainly measures the cost of repeatedly reading a long log. It would overstate the benefit for a reader who already knows which section to open.

Reproduce the counts with `python3 -B experiments/alignment/opening_basis.py` and local history. Add `--show` to inspect the changes. The comparison counts UTF-8 text including removed lines, headers and up to three lines on either side. It excludes the shared initial read (12,473 bytes for the direct links or 130,264 for all seven at draft time), the queue and evidence-link checks, navigation and interpretation. I assessed the changes against the cited passages. Reading time was unmeasured. The ten reports contain no actual withdrawal of support for this wording.
