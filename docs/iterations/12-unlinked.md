# Can we find a claim that has no link beside it?

14 December 2026 · Crank 18 · [Previous question](11-consumers.md#proposed-next-crank) · [Current recommendation](../../experiments/alignment/selection.md)

**Yes. Keep the records we already use for repeated checks.** They let us follow one sentence from the current README into a draft where it makes a different promise. A broader text search reached the same passages. For a one-off review of three short documents, I would read them. This case gives me no reason to build a larger index.

The more consequential problem is what happens **after** finding the sentence. In a temporary copy, the author withdrew the account of an experiment. Depending on how the withdrawal arrived, Simplex recommended both edits, withheld both, or asked about just the historical one. The real account is intact.

## How the same change got three answers

The [current README](https://github.com/lossyrob/simplex/blob/38826ce72a8e1cfdae467fba93cc18684e19463b/README.md#L9-L13) asks readers to suppose A and B pass. It describes how the checker behaves when someone records a conflicting server list. The generated draft changes the lead sentence to say what happened **in the original experiment**. Repeating the experiment can establish the behavior. It cannot settle why someone withdrew their account.

| What received the same withdrawal | What it advised | Consequence |
|---|---|---|
| [Normal replay](../../experiments/alignment/README.md#where-the-decisions-happen), only the source file changed | Propose both edits. The diff was byte-for-byte unchanged. | Misses one necessary review. It reads previously supplied reports. |
| Same replay, also given a [direct correction](../../experiments/alignment/README.md#try-a-correction) to the account's receipt, `c03` | Send both edits for review. | Finds the historical issue. It also withholds today's demo until someone checks whether the source matters to it. |
| [Separate check of the short recommendation](09-commitment.md#from-intent-to-a-plan), with its previous record and a fresh run | Inspect the changed account. Keep the conditional demo. | One unresolved evidence request. The check speaks for the short note. It cannot vouch for the generated draft's exact language. |

**My disposition in the copy.** Ask once whether the author stands by the original observation or has a corrected account. Until resolved, withhold that attribution in both the draft and the short note. A description of reproducible behavior remains available. Read the adjacent sentence about information never reaching the decision with the new lead sentence. It too can sound like testimony about the original run. Preserve the saved patch as a comparison.

## What still has support

I ran both catalog versions (`09b36ce` and `44b874a`) with only the checker and its model in each copy. Neither had access to the report or the friction note. I ran the live comparison with the impact code and synthetic inputs added. This checks independence from the withdrawn prose. The runs share a model and assumptions.

| Current or proposed wording | What the evidence permits |
|---|---|
| Current example and [manual selection summary](https://github.com/lossyrob/simplex/blob/38826ce72a8e1cfdae467fba93cc18684e19463b/README.md#L25) | Both checkers kept the original fleet result after recording the extra observation. Including both inventories exposed a conflict. The manual selection description holds for that catalog check. Broader claims about automatic discovery would require other evidence. |
| A and B in both versions | Removing the inventory premise left fleet coverage open. The separate pair check still passed under its assumptions. The [saved results](../../experiments/catalog/results.md#if-b-passed-on-this-build-could-we-close-the-pair) matched fresh output. The other prose receipt came from the [same commit](03-local-loop.md#what-each-source-can-establish) as the account. Its independence is unknown. |
| Live demo in the draft and short note | One [live run](../../experiments/alignment/README.md#what-the-impact-check-found) showed the conflicting inventory and preserved the pair result **assuming B passes on this build**. The short note says this explicitly. The draft relies on the earlier setup. I would repeat the condition in its summary so it survives quotation. This wording issue predates the withdrawal. |

## Did the records earn their upkeep?

I selected the three documents in advance. I counted three uses in each README (example, pair and summary) and two in the short note (history and demo). The [claim records](../design/knowledge-model.md#one-question-per-passage) led to three anchors including the pair, which has no active watch. I followed the proposed replacements by claim ID and used the note's saved source reference. This was a separate lookup for the experiment. The normal replay does not do that search on a file change.

| Prose returned | Uses reached out of 8 | README setups reached out of 2 | UTF-8 bytes |
|---|---:|---:|---:|
| Filename only | 3 | 0 | 967 |
| Filename with two lines either side | 6 | 1 | 2,111 |
| Records, matching lines and short note | 8 | 0 | 2,486 |
| Read all three | 8 | 2 | 6,969 |
| Broader search with context | 8 | 2 | 4,145 |
| Records with context | 8 | 2 | 3,450 |

The two-line search missed both summaries on line 25. It still reached the two historical citations, so it missed **zero withdrawal requests**. It omitted the chance to compare the draft summary with the more precise short note. The records reached every counted use while dropping both lines that set up the hypothetical. Finding all eight could still leave a reader without the premise.

I added the last two comparisons after seeing those omissions. Searching for the folder name `catalog` as well as the filename, or adding two lines around each recorded passage, brought both setups back. The records then saved 695 bytes of returned prose. Software also read 6,287 bytes of existing structured inputs. This measures neither total effort nor maintenance time.

Across all methods, asking separately for each historical citation would duplicate one request. Suspending every use would create six unnecessary holds at full coverage. My reading yields one shared request, zero duplicates and zero additional holds due to withdrawal. The proposed wording clarification is separate. No request was sent.

## Reproduce the comparison

Run `python3 -B experiments/alignment/consumers/unlinked.py` from a checkout with both revisions. See `experiments/alignment/consumers/unlinked-plan.md` for the initial scoring plan. The script renders the pending README from the normal diff in a disposable copy. It checks the same withdrawal used in [Crank 17](11-consumers.md) and supplies an explicit notice only for the correction path. Sizes count distinct returned document lines and line endings. The search terms are literal. One investigator interpreted a known example. This cannot measure independent discovery or performance on a large project.

## Proposed next crank

**Which wording should an agent actually use today?** Produce one reviewable preview of the two README passages against the real, intact checkout. Use the existing recommendations and show where the generated patch disagrees. Check the preview in a disposable copy, including the adjacent prose. Show exactly what would be withheld on withdrawal and what stays usable. Bring back the smallest proposal for getting that answer into ordinary work, including the option of keeping a short note. Stop before adopting a new default, editing the README or checker, or publishing anything.

### After the field report

The [work-side examples](../../feedback/discussion-1.md#discovery-and-maintenance) sharpen the finish condition. Read back the draft a reader would actually get, both in context and as the summary alone. Does it preserve the assumption about B? If the account is withdrawn, does any surrounding sentence still present that observation as historical fact? Compare against the existing patch and identify any difference that changes what can be recommended. A better source note alone cannot demonstrate that the draft changed. A disposable preview cannot show that anyone would have published a mistake.
