# Should a conflict warning keep holding the next revision?

[Archived observations](at-review.jsonl) · [Recheck](at_review.py) · [Original selection and its limits](README.md#construction-and-limits)

**Keep the pair that failed. Check the pair the owner is about to use.** In a replay of Kafka and Saleor pull requests, 55 proposals showed a textual conflict. For 19 of them we could identify a review within the following week. At those reviews, carrying the original hold forward would have blocked 18 clean pairs. Dropping it whenever the proposal changed would have missed one conflict.

This is a comparison of two ways to carry a warning forward. We did not send warnings or observe whether a warning delayed real work. A clean pair here means only that Git could combine the two histories.

## One disagreement that matters

A [request to resolve conflicts on Kafka #20385](https://github.com/apache/kafka/pull/20385#issuecomment-3248580711) was followed about 13 minutes later by [an approval conditional on the build](https://github.com/apache/kafka/pull/20385#pullrequestreview-3179967273). The reviewed revision differed from the proposal in our earlier observation. Combining that reviewed revision with the reconstructed trunk at review still conflicted in `ConsumerPerformance.java`. The [next distinct reviewed version](https://github.com/apache/kafka/pull/20385#pullrequestreview-3189946313) two days later combined cleanly. Approval, passing CI and resolving a conflict are different facts. The approval alone tells us little about which tree a maintainer should hold.

On [Kafka #20199](https://github.com/apache/kafka/pull/20199#issuecomment-3155220456), the author [reported a repair](https://github.com/apache/kafka/pull/20199#issuecomment-3159776077). Git still found the conflict in `ClusterInstance.java` when we used the old proposal against the later trunk. It vanished when we used the [revision at the next review](https://github.com/apache/kafka/pull/20199#pullrequestreview-3098380225). Repeating the old check could have reinforced a stale request. We cannot place the exact repair at the time of the author's reply.

## Which comparisons could we score?

For each PR, start at its first conflict in the [earlier weekly windows](README.md). Include conflicts already present at a weekly opening. Stop at closure, the first subsequent recorded pull request review, or seven days, whichever comes first. Inspect the commit attached to the review. It may differ from the PR tip at that instant.

| Project | First observed conflict | Review | Closed first | Neither in seven days | Conflict on reviewed pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kafka | 45 | 16 | 3 | 26 | 1 |
| Saleor | 10 | 3 | 2 | 5 | 0 |

All 19 reviews named a different proposal revision. The same Git command gives these outcomes over the 19 observations.

| Pair checked | Conflicts |
| --- | ---: |
| Earlier observation and earlier base | 19 |
| Earlier observation and base at review | 19 |
| Reviewed version and earlier base | 1 |
| Reviewed version and base at review | 1 |

Changing the base alone would have retained every hold. In this sample both checks using the reviewed version agreed. That coincidence does not justify skipping the base check on a new project.

**Comparison with clean starts.** We also started once per PR at its first weekly appearance, whether conflicted or clean. Of 275 entries, 134 had a usable review, 30 closed first, 108 exhausted the window and three reviews lacked a usable dated target. Among 126 initially clean entries with a usable review, 43 still named the same proposal and the 126 reviewed pairs were all clean. Nine review events occur in both samples. Do not add the two sample sizes.

**Selection matters.** Teams may seek another review specifically after fixing a conflict. Five of the 19 reviewed commits have committer dates at or before the initial conflict observation, including #20385. Restricting to later-dated commits leaves 14 clean pairs. A committer date cannot tell us when a change was pushed. One of the 19 is [a review submitted by the proposal author](https://github.com/apache/kafka/pull/20061#pullrequestreview-2982026532). Excluding that event leaves 17 clean pairs and one conflict. These checks cannot tell us whether the first alert was warranted, the warning caused a repair or the remaining 36 proposals were safe.

## How to check

The 13 weekly windows start on Wednesdays from July 2 through September 24, 2025. The [Kafka](kafka.jsonl) and [Saleor](saleor.jsonl) records supply the earlier observation, its date and the base at the weekly opening or first conflicting landing. A new week's reading can expose an existing conflict. Treat the first observed conflict as a simulated alert, never as a real message.

On December 23, 2026, we reused the archived public GitHub timelines from that study. Within each eligible PR's timeline, take the first `PullRequestReview.submittedAt` strictly after the start and at most seven days later, unless a `ClosedEvent` occurs first. Exclude an ambiguous tie, missing review target or commit dated after the review. The recorded `exit` retains these limits. We looked up the review links, states and author matching for the conflict group on GitHub. The state is what the API returned at collection. The two comment examples were selected after the counts were known.

We use the first commit at or before the review time walking back along the target branch's first parents from the October anchors in [the checker](at_review.py). This approximates a base. GitHub review records do not prove the exact pair then selected by CI. We fetched 62 missing public Git objects by exact ID before drawing conclusions. All 153 usable observations across the two overlapping groups were checked with Git 2.40.1 in disposable bare mirrors.

Run from this directory:

```sh
python3 -B at_review.py kafka
python3 -B at_review.py saleor
python3 -B -m unittest discover -p test_at_review.py
```

For independent Git checks, append `--git /path/to/disposable.git` to either script command. Use a complete bare clone containing the corresponding anchor and the cited proposal and review commits. Fetch additional PR commits if available. The checker writes temporary Git objects, makes no network requests and does not reconstruct GitHub timelines. To recheck the later #20385 comparison separately, use `git merge-tree --write-tree --name-only --no-messages af03353f718249553b1d675a240eca06c8e7b5f1 fc9894209b69c362f0501bf6f6b8e39b7ec04eed` in the Kafka mirror.
