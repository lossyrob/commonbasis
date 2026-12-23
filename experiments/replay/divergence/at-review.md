# Should a conflict warning keep holding the next revision?

[Archived observations](at-review.jsonl) · [Recheck](at_review.py) · [Original selection and its limits](README.md#construction-and-limits)

**Keep the pair that failed. Check the pair the owner is about to use.** In a replay of Kafka and Saleor pull requests, 55 proposals showed a textual conflict. We could identify a qualifying review within seven days for 19 of them. Every one concerned a different version. Carrying an old warning forward would have blocked 18 clean pairs. Clearing it on any change of version would have missed one conflict, Kafka #20385. Five closed before review and 31 exhausted the week. Those 36 remain unscored.

**Correction after [Io's review](https://github.com/lossyrob/simplex/pull/135#pullrequestreview-6484217695).** Earlier versions treated every entry in the GitHub reviews collection as an observation of a commit. A reply can be associated with the commit on which a thread started. We now exclude comment-only submissions with a blank summary and no new thread. This reinstates the timeline counts. [Which replies changed the result?](later.md#what-counts-as-a-review)

This is a comparison of two ways to carry a warning forward. We did not send warnings or observe whether a warning delayed real work. A clean pair here means only that Git could combine the two histories.

## One disagreement that matters

A [request to resolve conflicts on Kafka #20385](https://github.com/apache/kafka/pull/20385#issuecomment-3248580711) was followed about 13 minutes later by [an approval conditional on the build](https://github.com/apache/kafka/pull/20385#pullrequestreview-3179967273). The reviewed revision differed from the proposal in our earlier observation. Combining that reviewed revision with the reconstructed trunk at review still conflicted in `ConsumerPerformance.java`. The [next distinct reviewed version](https://github.com/apache/kafka/pull/20385#pullrequestreview-3189946313) two days later combined cleanly. Approval, passing CI and resolving a conflict are different facts. The approval alone tells us little about which tree a maintainer should hold.

On [Kafka #20199](https://github.com/apache/kafka/pull/20199#issuecomment-3155220456), the author [reported a repair](https://github.com/apache/kafka/pull/20199#issuecomment-3159776077). Git still found the conflict in `ClusterInstance.java` when we used the old proposal against the later trunk. It vanished when we used the [revision at the next review](https://github.com/apache/kafka/pull/20199#pullrequestreview-3098380225). Repeating the old check could have reinforced a stale request. We cannot place the exact repair at the time of the author's reply.

## Which comparisons could we score?

For each PR start at its first observed conflict in the [weekly windows](README.md). Include conflicts already present at a weekly opening. Stop at closure, the first qualifying submission, or seven days. Use its recorded commit as a proxy. A verdict, nonempty summary or thread opener does not establish what code a reviewer examined or the PR tip at that instant.

| Project | First observed conflict | Qualifying review | Closed first | Neither in seven days | Conflict on the pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kafka | 45 | 16 | 3 | 26 | 1 |
| Saleor | 10 | 3 | 2 | 5 | 0 |

Git found conflicts in all 19 when we held the originally observed proposal still and updated only the base. Using the commit from the qualifying review left one conflict on either base. This coincidence does not justify skipping a check against the current base.

We also started at the first weekly appearance of each PR, whether conflicted or clean. Of 275 such starts, 134 had a usable review, 30 closed first, 108 exhausted the window and three lacked a usable dated target. Of 126 initially clean entries with a usable review, 43 still named the same proposal. All 126 comparison pairs were clean. Nine review events occur in both samples. Do not add the two sample sizes.

**Selection matters.** Teams may seek review specifically after a fix. Five of the 19 commits have committer dates at or before the original conflict observation, including #20385. Restricting to later-dated commits leaves 14 clean pairs. Dates alone cannot tell us when a change was pushed, whether the warning was justified or whether a message caused a repair.

## Preserve the incorrect reading

The [initial challenge](https://github.com/lossyrob/simplex/pull/134#pullrequestreview-6483755747) identified earlier submissions including [#19699](https://github.com/apache/kafka/pull/19699#pullrequestreview-2979416531). Using the unfiltered reviews collection moved 35 entry observations and six conflict observations. Every extra first record was a bare reply. With those included, 21 of the 55 warnings have a record within a week, 15 clean and six conflicted. The five apparent alternatives visible before warnings (`alternate`) were replies too.

The original fields in the [archive](at-review.jsonl) preserve that all-submissions calculation. For `reply_only` rows, `timeline` gives the result excluding those replies (exit, time, target, conflict count), and `comparison` provides additional Git inputs when a replacement qualified. The checker prints both. The [follow-up](later.md) reports how we classified replies. Neither feed supplies a complete push history.

## How to check

The 12 weekly windows start on Wednesdays from July 2 through September 17, 2025. The last ends September 24 at 00:00 UTC. The [Kafka](kafka.jsonl) and [Saleor](saleor.jsonl) records supply the earlier observation, its date and the base at the weekly opening or first conflicting landing. A new week's reading can expose an existing conflict. Treat the first observed conflict as a simulated alert, never as a real message.

On December 23, 2026, we used the original public GitHub timelines for closure times and separately fetched each PR's GraphQL `reviews` collection, checking counts and joining overlapping pages by URL for the one PR above 100. For each selection take the first eligible `PullRequestReview.submittedAt` strictly after the start and at most seven days later, unless a `ClosedEvent` occurs first. Exclude an ambiguous tie, missing review target or commit dated after the review. The recorded `exit` retains these limits. We looked up the review links, states and author matching for the conflict group on GitHub. The state is what the API returned at collection. The two comment examples were selected after the counts were known.

We use the first commit at or before the review time walking back along the target branch's first parents from the October anchors in [the checker](at_review.py). This approximates a base. GitHub review records do not prove the exact pair then selected by CI. We fetched 65 missing public Git objects by exact ID before drawing conclusions. We checked the 164 all-submissions observations and the 153 qualifying observations across the overlapping groups with Git 2.40.1 in disposable bare mirrors.

Run from this directory:

```sh
python3 -B at_review.py kafka
python3 -B at_review.py saleor
python3 -B -m unittest discover -p test_at_review.py
```

For independent Git checks, append `--git /path/to/disposable.git` to either script command. Use a complete bare clone containing the corresponding anchor and the cited proposal and review commits. Fetch additional PR commits if available. The checker writes temporary Git objects, makes no network requests and does not reconstruct GitHub timelines. To recheck the later #20385 comparison separately, use `git merge-tree --write-tree --name-only --no-messages af03353f718249553b1d675a240eca06c8e7b5f1 fc9894209b69c362f0501bf6f6b8e39b7ec04eed` in the Kafka mirror.
