# What evidence belongs to each README statement?

13 December 2026 · Crank 4 · [Previous challenge](../../docs/iterations/03-local-loop.md#what-changed-the-decision) · [Run the comparison](passages.py)

## What a reader is being promised

**This can wait.** The only pending choice is how Simplex should recommend edits to its own README. The current checker stays in place. No publication or change to the next experiments depends on deciding this today.

The README is our small test of a much larger problem. A project can change until an old statement becomes misleading. Can an agent spot exactly which statement needs attention without making someone review everything?

Imagine a team claims its software reached every server because it reached A and B. Then someone reports a third server. Two proposed sentences about this example need different support.

| What the sentence tells the reader | What would support it | How it could fail |
|---|---|---|
| In the old experiment, recording the new report left the checker saying all servers were covered. Someone had to explicitly include the report. | The linked account still documents this, and running the old checker reproduces it. | The link disappears or the author withdraws the account. A working demo today cannot fix the citation. |
| Today a reader can run a demo that exposes conflicting server lists while still confirming delivery to A and B. | One run must show both results. | A stale list hides the conflict. Two runs that each show half the promise could mislead the reader. |

**Recommendation.** Give the two sentences separate checks. Keep both parts of the second sentence in one test. If the linked account changes, an agent should read the difference before relying on it again. A changed heading alone need not involve Rob.

**Where Rob adds value.** Before adopting this as the default, decide whether the risk of recommending an unsupported edit justifies extra review of changed sources. Keeping the simpler shared check is an option. Agents can run the tests and measure the extra effort. The comparison below shows what the checks caught. It does not measure the cost of that review.

[Inspect the nine examples and costs](passages.md#method) · [See the proposed wording](edits.json)

## Experiment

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

**Check each proposed sentence against what it promises the reader.** The [example above](#what-a-reader-is-being-promised) explains why the decision can wait.

- For the account of the old experiment, keep the reviewed source version and result. Show the reviewing agent what changed anywhere in the cited document. Reuse the assessment if the change was harmless.
- For the demo a reader can run today, require a single run that both exposes the conflicting server lists and confirms delivery to A and B.

Checking just the section lost an explicit withdrawal. Holding on every file difference cost two unnecessary reviews. A small follow-up could compare the cost of showing a reviewer the difference with rereading the source from scratch. Rob owns adoption of any replay change. No automatic interpretation of a changed citation was tested.
