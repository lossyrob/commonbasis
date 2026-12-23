# Which pending changes need a second look?

[Replay the schedules](score.py) · [Check the pairs](check.py) · [Kafka](kafka.jsonl) · [Saleor](saleor.jsonl)

**Try a cheap check across all proposals that touch a changed path. Before interrupting anyone, verify the proposal version.** In these two histories the cheap check was small enough that ranking three candidates often saved little. Waiting for the next change to finish a batch could leave a new conflict unnoticed for hours. And one apparent conflict went away when we tried a different plausible proposal version.

This is a narrow test of scheduling. Git can identify a textual conflict for two known commits. A clean merge leaves questions of behavior, design and ownership open. No agents, notifications or active projects took part in the comparison.

## Would the right work surface?

We held a dated proposal commit still while the target branch moved. At the start of each week we paid for a comparison of every included proposal to the base. At each subsequent landing, a full replay with Git supplied the reference answer. A **first** event is a clean proposal becoming conflicted. A **further** event adds at least one new conflicting path to an already conflicted proposal. Count a proposal once per landing, even for several new paths.

| Schedule | Saleor checks after setup | First of 7 | Further of 4 | Kafka checks after setup | First of 22 | Further of 17 |
|---|---:|---:|---:|---:|---:|---:|
| Three most recently observed | 460 | 3 | 3 | 1,056 | 3 | 1 |
| Up to three overlaps, skip known conflicts | 42 | 7 | 0 | 164 | 22 | 0 |
| Up to three overlaps | 88 | 7 | 4 | 265 | 21 | 16 |
| Three overlaps, oldest waiting batch first | 89 | 7 | 4 | 307 | 19 | 16 |
| Every overlap | 95 | 7 | 4 | 313 | 22 | 17 |
| Every pair | 761 | 7 | 4 | 13,405 | 22 | 17 |

Credit here requires inspecting the pair **on that landing**. Setup cost 94 and 624 comparisons respectively. For overlap, count paths shared by the incoming base change and the proposal diff against its starting merge base. Use exact Git path strings with rename detection off. Rank by descending count, then most recent observation and ascending PR number. Skip only conflicts the schedule has already observed. The queue retains the first rank of each waiting proposal until a check, end of eligibility or weekly reset. Other schedules drop unselected candidates at each step.

- The queue did eventually surface all four delayed Kafka events. Gaps between landing and detection were 1,095, 4,112, 12,181 and 69,218 seconds on the historical commit clock. Waiting for another landing trades six fewer Kafka checks for one delay of over 19 hours. A separate drain timer was not tested.
- The capped schedule without a queue missed [a new conflict on #20180](https://github.com/apache/kafka/commit/29ce96151cb544842cf198e4ec1b04f74474ac6b) and [another conflicting path on #20119](https://github.com/apache/kafka/commit/f81853ca8858fe1dfbb038ce39c8595a2a42c484). The latter proposal already had a conflict in the assignor. A benchmark now conflicted too. If an owner needs the new repair scope, a single pending flag hides that change. The experiment does not establish whether either owner needed a message.
- If the only decision is whether a clean pair just became conflicted, skipping already conflicted proposals worked here. Our histories contained no conflicting pair that later cleared while its proposal stayed fixed. Reopening, resolution and fresh heads need their own check.

## A real limit on the warning

[What happened at the next review?](at-review.md) compares the earlier warning with the version the reviewer actually saw.

On [Kafka #20445](https://github.com/apache/kafka/pull/20445), a review on August 31 identifies [one version](https://github.com/apache/kafka/commit/6c7397a9fdc304f44da033f07f9ff2db61a5d006). The [September 4 refactor](https://github.com/apache/kafka/commit/6a1cdf82625adc776b3a56a83b25b1d30be60327) creates a conflict in `StreamsResetter.java` for that version. Two later descendants in the final PR history have commit dates before September 4. Both [the first](https://github.com/apache/kafka/commit/e195b57f6aa3269f53012291a48cc377148f36c4) and [the second](https://github.com/apache/kafka/commit/15d552fb343c49c7011f2ca7f4d0b289981adc25) merge cleanly with that refactor. All three merged cleanly with its parent in the replay.

We cannot tell from these dates which version was available on September 4. A later review and the eventual merge do not fill that gap. A useful notice could ask which version the owner is still relying on. It would be a mistake to assert the PR was broken. This was a follow-up after seeing the conflicts, excluded from scheduling inputs.

## A check has a cost

Each timing below is one sequential pass on a Mac with local bare Git objects, other activity running and no network or checkout. Times include initial comparisons. The harness cached Git subprocess results by exact arguments within a pass. These timings give a rough sense of scale, with no hosted cost or throughput prediction.

| Schedule | Saleor elapsed | Kafka elapsed | Kafka Git calls for merges / bases / path lists |
|---|---:|---:|---:|
| Proposal paths at start of week | 7.10 s | 32.58 s | 925 / 624 / 678 |
| Recompute merge base before each candidate pair | 13.44 s | 184.78 s | 925 / 13,405 / 664 |
| All merges without computing overlaps | 11.29 s | 230.19 s | 13,733 / 0 / 0 |

The first two schedules found identical overlap counts at every step. Even the cheaper filter has a cost. Recomputing the merge base at every step took longer than all the merges in Saleor. Identical merge arguments sometimes recur in consecutive weeks. That is why Git calls can be fewer than comparisons.

## Construction and limits

Start with [Saleor](https://github.com/saleor/saleor) main, then apply the same selection and schedules to [Kafka](https://github.com/apache/kafka) trunk. The queue and cost variants were added after seeing the misses. The twelve Wednesday intervals run from July 2 through September 24, 2025, at 00:00 UTC.

1. From GitHub search, select PRs created in the preceding 60 days through each starting cutoff and either still open at retrieval or closed after the cutoff. Inspect reviews, force pushes, base changes, closes and reopens. Exclude timelines with over 100 selected events or any recorded base change, other target branches and known closed states. Search and later timeline data can miss history, particularly close and reopen cycles.
2. Use the latest review submission or force push at or before the start that the timeline reports. Require its target and a commit timestamp no later than the observation. A review can address an older version. Ordinary pushes need not appear. Keep unplaced observations in the counts. We could place 94 Saleor proposal-weeks across 49 PRs and 624 Kafka proposal-weeks across 226 PRs. Respectively 144 and 570 were unplaced, and another 5 and 8 were excluded for timeline uncertainty. The placed sample overrepresents visible review activity.
3. Traverse first parents from the starting base in commit time order. End a comparison before the next differing observed tip, closing event, integration as an ancestor or weekly boundary. Ten Saleor and 17 Kafka proposal-weeks have setup only. A later week can repeat a tip. The observations are dependent, and no independent population rate follows.
4. Run Git 2.40.1 `merge-tree --write-tree --name-only --no-messages` in disposable bare repositories. All changes to the set of conflicted paths were additions, so path counts suffice here. The checker verifies that assumption against the objects. This data format would lose replacements and removals in another history.

## Reproduce

From this directory run `python3 -B score.py` for the five alternative schedules. `python3 -B check.py kafka` and `python3 -B check.py saleor` validate archive structure offline. A header gives the cutoff, starting base, eligibility counts and ordered landing commits with UTC times. Each following row holds PR number, tip, observation time, eligible landing count, stop time, stop reason, initial conflict path count and sparse updates. An update gives zero-based landing index, overlap count and conflict path count. An absent update means zero overlap and unchanged conflicts.

For an optional full Git replay, provide a trusted, disposable bare clone with the recorded commits, including the exact PR objects. The checker writes Git objects to that clone. It requires no remote, checks out no code and never runs the upstream projects. It stops on missing objects. Historical tips may no longer be obtainable from GitHub.

```sh
python3 -B check.py saleor --mirror /path/to/saleor.git
python3 -B check.py kafka --mirror /path/to/kafka.git
```

This checks the selected pairs, parent order, dates, overlaps and conflict counts, including the assumption about added paths. It does not recreate historical GitHub search, validate selection independently or reproduce the timing harness. A next test should ask when a perfectly clean combination invalidates a plan that depends on behavior elsewhere.

[Follow-up on later reviews](later.md) checks whether a newer submission points to an older proposal.
