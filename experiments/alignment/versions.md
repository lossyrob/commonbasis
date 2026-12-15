# When does a reviewer need the source again?

Imagine an agent receives exactly the same note as yesterday. It says a fleet check stayed green until someone added contrary evidence by hand. Yesterday's reasoning seems safe to reuse. But has the person who ran the check since corrected their account?

In two cases the agent saw exactly the same note and no news about the source. In one the original account stood. In the other the author had corrected it. **The agent asked to check both sources. That was a good outcome.** The system could have hidden a real problem by treating either request as a completed review.

## What the reviewers did

Two fresh agents reviewed the same 16 invented arrivals based on [three prior findings](receipts.md#which-decisions-should-reopen). One saw the old and incoming notes with any notice of a source revision. The other also read the original cited passages and their current counterparts. Each had to keep the prior judgment, reopen its justification or say what evidence to fetch. The question was whether the reasoning needed review. The README itself could still be right.

| First pass | Review needed and requested | Correctly left alone | Missed changes | Unnecessary reopenings | Decisions left open for evidence |
|---|---:|---:|---:|---:|---:|
| Notes and revision notices | 4 | 6 | 0 | 0 | 12 |
| Notes, notices and source passages | 10 | 12 | 0 | 0 | 0 |

There were 22 decisions because each of six fleet cases affected two judgments. Of the 12 decisions left open, six needed review and six could stand. The first reviewer asked for **eight source comparisons** across those 12 decisions. The second received all 16 pairs. The eight additional pairs did not change a first-pass judgment the first reviewer had settled. The inputs were 5,175 and 11,774 UTF-8 bytes respectively. We did not measure time, tokens or the cost of a second round.

### Where the difference mattered

| Cases | What the reviewer could tell | Outcome |
|---|---|---|
| 1, 10, 13 | Same meaning under new wording, unchanged source | Both kept all four decisions |
| 3, 7, 12 | The incoming note reversed a premise | Both reopened all four decisions even though the old source still stood |
| 8, 16 | Identical retry with confirmation the source was unchanged | Both kept the two decisions |
| 2, 6, 9 | Source changed, note stayed the same | The first requested the changes. Rereading showed all four decisions could stand |
| 4, 11, 14 | Same visible pattern, material source corrections | The first requested the changes. Rereading reopened four decisions |
| 5, 15 | Same note and no revision signal | Rereading kept both decisions in 5 and reopened both in 15 |

**The finding we had dismissed.** A reviewer had [set aside the installer example](routing.json) because a listed observation was excluded by workload. In case 4 the amended account instead said the observation had never been supplied. That undermined the reason for dismissal. The source reviewer reopened that decision without assuming a particular README edit. In case 9 a rewritten account still described workload exclusion. The original dismissal stood.

**The two fleet decisions.** An amendment to the [reported behavior](contributions.ndjson) challenges both the historical example and the baseline used to explain today's demonstration. It does not by itself reverse the worked example or today's executable result. The [retained sentence about combinations](edits.json) also has a decision behind it even when there is no patch. These were the dependent judgments supplied to both reviewers. Neither had to discover unknown consumers.

## If a system forced an answer

I rescored the first review under two hypothetical defaults. Silently keeping every unresolved decision would miss six of the ten required reviews. Reopening every unresolved decision would add six unnecessary reviews. Neither describes an error the agent actually made.

**Recommendation for design review.** Let an agent request the missing version once for all affected decisions. Preserve that request until the comparison is completed or explicitly blocked. A known unchanged source can support reuse. Silence from a source cannot establish that it is unchanged. If lookup is cheap, supplying the passages up front may be simpler.

The open question is whether a later agent can finish those eight requests without losing a decision or spending more effort than providing the sources at the start. This run ended before any second round. It adds no rule to the checker or new duty to contributors.

**Crank 12 follow-up.** A [fresh reviewer resumed the eight requests](resume.md). One current passage was withheld. The comparison distinguishes the remaining effort after an interruption from the total input across both rounds.

## Inspect the comparison

The [study and answer key](versions/study.py) were written before either reviewer started. Both received the same instructions and register, with separate numbered input files and no prior chat, key or other review supplied. Each read its assigned file and returned one table. Isolation relied on instructions. The coordinator wrote the cases and the key and scored the [recorded answers](versions/reviews.json). There was one reviewer per method. The results show what these reviewers could decide with those inputs, without establishing a general advantage or how often a real source changes silently.

Each answer lists the case number, affected decisions, actions in the same order and a short reason. The decisions are the historical example (`H`), live baseline (`L`), prior dismissal (`D`) and retained combinations sentence (`K`). In the action column, `K` means keep, `R` reopen and `F` fetch. In case 4, for example, `D` received `F` from one reviewer and `R` from the other.

The original passages come from the revisions cited by [the notes at 0151dd3](https://github.com/lossyrob/simplex/blob/0151dd32463dece0c17d1ea7c7fc762b534119b1/experiments/alignment/contributions.ndjson). Synthetic amendments represent later corrections to a maintained account of the same event. The pinned Git objects never change. The experiment assumes that an explicit unchanged notice is reliable. A misleading notice, missing dependency or inaccessible source would reopen the recommendation.

Run `python3 -B experiments/alignment/versions/score.py` for the counts and the two forced choices. With Git history, append `--inputs` to rebuild both review files in memory and check their SHA-256 hashes. To inspect either input, run `python3 -B experiments/alignment/versions/study.py change` or substitute `sources`. These commands reproduce the evidence supplied and the scoring, without rerunning the reviewers.
