# What evidence belongs to each README statement?

13 December 2026 · Crank 4 · [Previous challenge](../../docs/iterations/03-local-loop.md#what-changed-the-decision) · [Run the comparison](passages.py)

**The two decisions can move in opposite directions.** Removing the citation invalidates the historical wording while the demonstration still works. Removing the current audit breaks the demonstration while the original example still has support. A single yes or no cannot represent either outcome.

## Method

From a checkout with Git history, run `python3 -B experiments/alignment/passages.py`. It uses disposable copies of [the target at 5b28eaf](https://github.com/lossyrob/simplex/tree/5b28eaf5aef27c92a1cdaf86370d2a4df62c47c4) and [the original at 09b36ce](https://github.com/lossyrob/simplex/tree/09b36cebbb0fc31d6cd5a48a8cc652a727d841ca). No change to the normal replay, saved patch or README.

The [two candidate edits](edits.json) refer to different evidence. For the historical claim I read the [original account](../catalog/03-bootstrap.md#what-happened) and checked the result with the original checker. The fleet was entailed before and after recording another inventory. Including it exposed a conflict. Removing the first inventory premise left fleet coverage open and A and B entailed. Reproduction alone cannot establish what someone observed. The citation must still support the account.

For the live claim the target's own report must show a current audit that directly contradicts the inventory, with fleet status changing from entailed to conflict and the pair entailed before and after. The two results must occur [in one run](condition-review.md). The experiment checks these parts of the wording only. It assumes the same receipts, anchors and scope definitions throughout.

I wrote the cases, expected decisions and checks. The expected decisions are explicit in the script. Each cell below gives **historical / live** in that order. A plus means the tested claim has enough support to propose it. A minus holds it for review.

- **Shared** uses the actual replay decision for both passages.
- **Link** separates the live decision and requires a working citation plus the reproduced historical result.
- **Section** also compares the cited “What happened” section with the reviewed original.
- **File** instead compares the entire cited file with the reviewed original, ignoring checkout line endings.

| Change in disposable copy | Expected | Shared | Link | Section | File |
|---|---|---|---|---|---|
| None | ++ | ++ | ++ | ++ | ++ |
| Missing citation | −+ | ++ | −+ | −+ | −+ |
| Earlier audit only | +− | −− | +− | +− | +− |
| Missing citation and earlier audit only | −− | −− | −− | −− | −− |
| Account reverses the reported result | −+ | ++ | ++ | −+ | −+ |
| Renamed heading elsewhere in the file | ++ | ++ | ++ | ++ | −+ |
| Harmless rephrasing in the section | ++ | ++ | ++ | −+ | −+ |
| Withdrawal above the unchanged section | −+ | ++ | ++ | ++ | −+ |
| Current audit plus a dispute about A and B | +− | −− | +− | +− | +− |
| **False clearances out of 7 required holds** | | **3** | **2** | **1** | **0** |
| **Unnecessary holds out of 11 supported decisions** | | **2** | **0** | **1** | **2** |

These are 18 decisions on nine constructed cases. The counts depend on that mix. The old and new probes share a model, and the same investigator supplied the interpretation. An independent assessor could disagree about the intended wording. The trial supplies no field error rate.

## Effort

Each copy already produced one live report. All three alternatives reused it. Across the nine copies the additional work was one pinned historical replay, nine checks for the citation and, for the content comparisons, seven reads of an existing file against one reference. In this sample the section comparison flags two changed texts and the file comparison flags four. Only two of the four file changes undermine the account. I did not measure review minutes. A change of file location, a missing historical revision or an unseen external correction would demand more investigation.

## Recommendation

Separate the conditions for these two claims. Keep the live demonstration together. For the historical account keep the reviewed source version and result, then show the reviewer what changed anywhere in the cited document. Treat a change as a reason to check whether the original assessment still applies. After review, reuse the assessment if the change was harmless.

Checking just the section lost an explicit withdrawal. Holding on every file difference cost two unnecessary reviews. A small follow-up could compare the cost of showing a reviewer the difference with rereading the source from scratch. Rob owns adoption of any replay change. No automatic interpretation of a changed citation was tested.
