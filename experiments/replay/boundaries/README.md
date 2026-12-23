# What does an earlier message buy before joint review?

**All three groups fixed their own proposals before review.** In a small parcel-routing project we gave each of nine implementers one component. They filed drafts under one operating order. During the same session, the order changed. Two configurations in every group needed work. All six were corrected, and all three unrelated displays stayed as drafted.

| Factory | Owner shell calls | Review shell calls | Changes needed at review |
| --- | ---: | ---: | ---: |
| [Ordinary project files](ordinary.json) | 21 | 3 | 0 |
| [Same files and Simplex at intake and review](review.json) | 27 | 6 | 0 |
| [Same plus early messages](early.json) | 28 | 6 | 0 |

Both Simplex paths also used the [same maintenance work](maintenance.json). The initial maintainer reported 13 shell calls and the returning maintainer 14, including preparing messages. Count this once for actual effort. A separate deployment would need its own maintenance. We cannot subtract the cost of preparing mail from the review path. Calls vary in size and the counts alone cannot establish efficiency.

## The work the local tests missed

The [accepted charter](sources.py) moves six depots to a new tag format. A seventh stays on the old one. Configuring every migrating press to emit the new fields and every replacement counter to read them passes the ticket checks. All nine estimates also satisfied the original combined requirements.

A signed amendment at 10:05 changed an account number's handling agreement. The crosswalk and carrier roster identify the affected depots. At Elm the outgoing counter now has to work a relief shift with the new press. At Fir an old sealed case must go through the new counter. Moss no longer needs paired rollback. Billing and possible future work changed too.

We [exercised](matrix.py) the normal states, relief and retained case with five item/count pairs each. With the earlier drafts **all 35 normal readings succeeded and all ten extra readings failed** per group under the new requirements. The drafts still passed their local checks. With the submitted files all 45 worked. Each press wrote and each counter interpreted a tag using the specified modes. These are executable simulations. No real device or production order was involved. Extra aliases where no branch needs them also violate the charter, even if all readings succeed.

## Where the intervention happened

1. Two fresh maintainers used a disposable SQLite project via a local Simplex CLI built at [351cb27](https://github.com/lossyrob/simplex/tree/351cb271fc09a9f853a070151e75f02646d0c60e). The first had the 09:00 files. The second saw the changed office and no proposals, updated the claim and independently chose Juniper and Alder for contact. The signed amendment named neither owner. Hazel, who owned the display, got no message.
2. We froze those inputs before using them. Every implementer could inspect ordinary files. Six also read the [09:00 account](reading0.json). Their [estimate command](bench.py) recorded their JSON draft and exposed the new files as the clock advanced to 10:06. Only the two addressed implementers in the early group received mail in that response. Both later cited the changed order. We know their tools returned the messages. We cannot isolate what persuaded them.
3. Every implementer listed the board again after filing the estimate, including the three ordinary owners. The office grew from 4,484 to 4,957 source bytes. The new names were easy to see. We gave everyone a board command, a visible clock and a separate submission step. There was no second prompt to look for changes. The maintainer did get a scheduled return. All nine workers had to finish an open task.
4. Each group then had one fresh joint reviewer with all three proposals, local check results and the same ordinary records. The last two groups additionally read the [10:05 account](reading1.json). All three saw equivalent proposals without needing us to copy one group's work into another's. All three wanted verification of relief and retained stock, and let the display proceed. The separate executable check above tests whether those decisions were sound.

**Could the reviewers catch bad proposals?** After the tie, we ran a [separate check](sensitivity.json). We used the ordinary estimates as if submission had preceded the amendment. All three ticket checks still passed. Two fresh reviewers saw the very same configurations. One consulted the current account and one used ordinary sources alone. Both held only Elm and Fir and named the two changes. The rest could proceed to verification. They reported six and five shell calls respectively. We did not send these recommendations back to owners or rerun the implementation. There was no earlier opportunity for a message in this ordering.

## Evidence and limits

The JSON files retain the workbench events and written reviews. Times in the logs are seconds from 19:00 UTC on December 23, 2026, distinct from the fictional order times. The team names denote study conditions. The role names refer to the same responsibilities across independent copies. We used the ordinary source texts with one file per key, typed configuration data and a local submission command in place of opening nine real pull requests. The office and account clocks were staged. Workers did not compete with maintainers on a live deadline.

The readings project the review, reasoning, scope, evidence and next check from revision 1 through event 2 and revision 2 through event 4. We omitted local metadata and removed one sentence about queued mail from both later readings, so neither reviewer would assume delivery. The projected readings returned 7,041 and 7,975 bytes per call. All source passages were checked against the ordinary files. The [maintenance archive](maintenance.json) lists CLI command, exit status and stdout bytes, excluding coordinator checks and project setup. The two maintainers made 31 logged calls returning 119,735 bytes. Each also tried a destination subcommand unavailable under the already pinned wrapper. A missing scratch directory and a preview without a selected receipt needed correction. A later preview caught a finance reference error before publication.

Every evaluated role used explicitly selected GPT-6.2 Sol at medium effort. The Driver and independent contract reader inherited session settings, exact model and effort unrecorded. Before any implementation the reader derived the operating matrix and identified two minor ambiguities. We specified the outside depot setting and the display key order. The reader reported three shell calls. A duplicate task name was rejected before launch and retried with a distinct name. Tokens, prices, human effort and real end-to-end delays are unknown.

This small contract supports ordinary review when someone already has the whole office in reach. It cannot measure the incremental benefit of finding the right owner among many workstreams or finding a change after a long gap.

Run `python3 -B -m unittest discover -s experiments/replay -p test_boundaries.py` from the repository root. The tests reconstruct the format behavior, validate source passages and compare the archived data. Evaluation of review reasoning remains a reading of the written decisions.
