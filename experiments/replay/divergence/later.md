# What does a reply say about the commit under review?

**A reply in an old thread can send an automated watcher backward.** Every substitution in this replay came from a reply. None supplies evidence that someone chose a different version to assess. On [Kafka #20203](https://github.com/apache/kafka/pull/20203#pullrequestreview-3054486955), the author replied in a thread opened on an ancestor. Treating that record's commit as the new target turns the same proposal from clean to conflicted at 239 comparison points. The reply was already present before the first affected weekly opening.

This is a follow-up to the [conflict study](README.md). [Independent review](https://github.com/lossyrob/simplex/pull/134#pullrequestreview-6483755747) found additional records in the dedicated reviews feed. We initially counted those records as observations of a version. [Io questioned that interpretation](https://github.com/lossyrob/simplex/pull/135#pullrequestreview-6484217695). We rechecked the thread relationships and corrected both studies.

## What changed in the replay?

Keep all 718 original proposal-weeks and their 14,884 comparison points, including weekly setup. At each point ask which proposal we would check if the most recent submission after the pinned observation took precedence over the weekly observation. The alternative names a different commit in 681 comparisons on 20 proposals. Count distinct pairs of commits separately from the times they appear.

| Commit on the reply relative to our pin | Distinct ordered pairs | Clean became conflicted | Conflicted became clean |
| --- | ---: | ---: | ---: |
| Ancestor | 12 | 239 on [#20203](https://github.com/apache/kafka/pull/20203#pullrequestreview-3054486955) | 0 |
| Neither descends from the other | 8 | 36 on [#20221](https://github.com/apache/kafka/pull/20221#pullrequestreview-3079074594) | 0 |
| Descendant | 3 | 0 | 10 on [#20235](https://github.com/apache/kafka/pull/20235#pullrequestreview-3070318596) |

All three proposals with changes in the yes/no conflict result were in Kafka. **Both clean-to-conflicted rows used comments by the proposal author made before the first affected weekly opening.** Their appearance here depends on treating an author's own submission as an update about a commit. A switch in the comparison does not show that any reviewer revived a conflict.

Saleor contributed 11 substitutions on one proposal with a conflict on either version. Path sets can change without changing the yes/no result. The sample was selected for observation through reviews and force pushes. No estimated frequency for live teams follows.

**When an owner is about to act**, the useful question is which version the work depends on. Treat the reply as a possible source of information about the work. Preserve its thread context and verify which version the plan still uses before changing the queue. Even a descendant might be a candidate outside the approved scope. Where the intended version is known, check it directly. Where the distinction matters and the target is missing, seek the smallest clarification that settles it.

## What counts as a review?

GitHub's GraphQL reviews collection for these 275 proposals returned 2,853 records. We classified 1,457 as replies only. Each has state `COMMENTED`, a blank summary, one or more comments, and every comment has a `replyTo`. Of those, 1,378 had a review commit matching the original commit of a parent comment. We inspected comment relationships, expanding the one potential reply-only record whose first 12 comments were insufficient to classify it. We did not classify intent from comment text.

| Selection at the same comparison points | Substitutions | Unique submissions | Single replies | Changed conflict status |
| --- | ---: | ---: | ---: | ---: |
| Any submission | 681 | 25 | 25 | 285 |
| [Different account from proposal author](kafka-others.jsonl) | 102 | 10 | 10 | 10 |
| Exclude replies without a verdict, summary or new thread | 0 | 0 | 0 | 0 |

[The account check](https://github.com/lossyrob/simplex/pull/135#pullrequestreview-6483973855) reselected from scratch. In 612 of 681 comparisons the submitting account matched the proposal author's account. Removing those accounts still leaves 56 substitutions to ancestors in the reselected sample. The ten changes remaining are on #20235. Logins cannot establish who was speaking or why. In the first row all 22 submissions to ancestors or divergent histories carry the parent thread's original commit.

The zero in the third row follows from the study design and the agreement between sources in this sample. The original timeline supplied the pinned version at the weekly opening. A subsequent timeline event with a different or missing commit stopped the comparison. A submission on the same commit could leave the comparison running. Excluding bare replies, a later submission was present at 504 comparison points. In every case it still named the pin. For example, [a submission on Saleor #17910](https://github.com/saleor/saleor/pull/17910#pullrequestreview-2977940467) preceded another comparison on the same version. This does not establish a general guarantee about either feed.

## What this changes about the earlier warning study

The [first follow-up within seven days](at-review.md) differs from the latest submission at a comparison point. Excluding reply-only submissions reproduces the timeline results. **Nineteen of 55 warnings have a qualifying review. Eighteen pairs were clean and one conflicted.** The archive with all submissions has 21 observations and six conflicts, including the four PR author replies on unchanged versions.

[Io's earlier account check](https://github.com/lossyrob/simplex/pull/134#discussion_r5036220902) illustrates why the author filter alone is insufficient. Reselecting the first submission by a different account gives the following replacements for the four author replies.

| Proposal | First submission by a different account in the window |
| --- | --- |
| [Saleor #18026](https://github.com/saleor/saleor/pull/18026#pullrequestreview-3204542593) | Clean pair |
| [Kafka #19699](https://github.com/apache/kafka/pull/19699#pullrequestreview-2995589352) | Clean pair |
| [Kafka #20061](https://github.com/apache/kafka/pull/20061#pullrequestreview-2991945248) | Four conflicting files |
| Kafka #20221 | No such review |

That intermediate calculation gives 20 pairs, 17 clean and three conflicted. #20061 and #20325 were themselves replies recorded against ancestors. Only #20385 survives as a conflict under the review filter.

For the **17 changed versions in the all-submissions calculation**, [another check from Io](https://github.com/lossyrob/simplex/pull/134#discussion_r5036220907) separates those containing the base commit used to issue the warning. All 13 containing it were clean. Two of four without it were clean. Containment alone cannot settle later changes to the base. The [follow-up data](other-review.json) record containment for the 17 and the outcome of looking for a replacement for each of the four author comments.

## Recheck

We used the direct GitHub reviews collection for all 275 original proposals on December 23, 2026. For the first row, choose the last submission strictly after the archived pin's observation and at or before the comparison. We verified that the latest time identified one commit with a committer date no later than submission at every point with a candidate. Retain the pin if there is no later review. The substitution rule deliberately ignores whether a review is a decision and whether a branch has since moved. The original unplaced and excluded proposals remain outside the comparison. We did not reconstruct every push or measure any actual message or delay.

[Kafka](kafka-later.jsonl) and [Saleor](saleor-later.jsonl) store the applicable substitutions. Each run starts at `first` (−1 for setup, otherwise a zero-based landing index in the weekly file). Each entry in `counts` gives the conflict path count against that base using the commit recorded on the submission. [The checker](later.py) joins those records to the original weekly archives. It cannot verify the completeness of GitHub's feed. From this directory run:

```sh
python3 -B later.py kafka
python3 -B later.py saleor
python3 -B -m unittest test_later
```

Append `--git /path/to/disposable.git` to either script command to check ancestry, target commit dates and both conflict counts with Git. Use a trusted, complete bare clone with the referenced objects. Like the original checker, this creates temporary Git objects without checking out or running project code. We checked all 681 substitutions locally, then the 102 reselected substitutions, containment on the 17 changed versions and the three replacement pairs. The stored review links allow inspection of individual submissions. Selection and author matching require the original GitHub data.
