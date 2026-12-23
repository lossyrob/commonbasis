# Can a later review take the plan backward?

**Yes.** On [Kafka #20203](https://github.com/apache/kafka/pull/20203#pullrequestreview-3054486955), the later submission named an ancestor of the proposal we had already seen. At 239 scheduled checks Git could combine the pinned proposal with the base. Substituting the reviewed ancestor produced a conflict each time. Those are repeat checks of **one proposal**. We cannot tell which commit the owner actually intended to use.

This is a follow-up to the [conflict study](README.md). An independent [review](https://github.com/lossyrob/simplex/pull/134#pullrequestreview-6483755747) identified submitted reviews absent from our timeline reading. Getting another source can help. Treating its most recent message as the latest project state can also revive a retired problem.

## What changed in the replay?

Keep all 718 original proposal-weeks and their 14,884 comparison points, including weekly setup. At each point ask which proposal we would check if a later review took precedence over the weekly observation. The alternative names a different commit in 681 comparisons on 20 proposals. Count distinct pairs of commits separately from the times they appear.

| Target of the later review relative to our pin | Distinct ordered pairs | Clean became conflicted | Conflicted became clean |
| --- | ---: | ---: | ---: |
| Ancestor | 12 | 239 on [#20203](https://github.com/apache/kafka/pull/20203#pullrequestreview-3054486955) | 0 |
| Neither descends from the other | 8 | 36 on [#20221](https://github.com/apache/kafka/pull/20221#pullrequestreview-3079074594) | 0 |
| Descendant | 3 | 0 | 10 on [#20235](https://github.com/apache/kafka/pull/20235#pullrequestreview-3070318596) |

All three changes in the yes/no conflict result occurred in Kafka. Saleor contributed 11 substitutions on one proposal with a conflict on either version. Path sets can change without changing the yes/no result. The sample was selected for observation through reviews and force pushes. No estimated frequency for live teams follows.

**When an owner is about to act**, the useful question is which version the work depends on. A later submission is evidence about its target. It need not change what is queued. Even a descendant might be a candidate outside the approved scope. Where the intended version is known, check it directly. Where the distinction matters and the target is missing, seek the smallest clarification that settles it.

## Recheck

We used the direct GitHub reviews collection for all 275 original proposals on December 23, 2026. Choose the last submission strictly after the archived pin's observation and at or before the comparison. We verified that the latest time identified one commit with a committer date no later than submission at every point with a candidate. Retain the pin if there is no later review. The substitution rule deliberately ignores whether a review is a decision and whether a branch has since moved. We kept the original eligibility limits, including unplaced and excluded proposals. We did not reconstruct every push or measure any actual message or delay.

[Kafka](kafka-later.jsonl) and [Saleor](saleor-later.jsonl) store the applicable substitutions. Each run starts at `first` (−1 for setup, otherwise a zero-based landing index in the weekly file). Each entry in `counts` gives the conflict path count against that base using the indicated review target. [The checker](later.py) joins those records to the original weekly archives. It cannot verify the completeness of GitHub's feed. From this directory run:

```sh
python3 -B later.py kafka
python3 -B later.py saleor
python3 -B -m unittest test_later
```

Append `--git /path/to/disposable.git` to either script command to check ancestry, target commit dates and both conflict counts with Git. Use a trusted, complete bare clone with the referenced objects. Like the original checker, this creates temporary Git objects without checking out or running project code. We checked all 681 substitutions locally.
