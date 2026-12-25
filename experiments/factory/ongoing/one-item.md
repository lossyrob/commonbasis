# What helped two workers return to one item?

**Both workers found the distinction that mattered in the guide and code.** A reminder can change while an older assessment stays on file. Both proposed showing the two separately. The [optional source lookup](../../../docs/design/observability.md#starting-from-a-source) helped locate an existing test after the decision. Keep it optional.

## Before either worker edited

On 25 December 2026 Europa asked two fresh workers the same question in separate checkouts. They had to return a first design, checks and reading order before implementation.

> A returning maintainer knows the ID of one follow-up in the offline research intake tool. They want to pick up that item without loading the full status history or checking out the repositories. What small improvement would you ship?

| Worker | Checkout | Reported route and first choice |
| --- | --- | --- |
| A | [d033d67](https://github.com/lossyrob/commonbasis/tree/d033d6784617b59488ed96e16c67a8b150c89c0e) | File search, project instructions, research and intake guides, intake code, caller review and intake tests. Add `status --followup ID` and read the open maps. |
| B | Same files with just the [previous AGENTS.md](https://github.com/lossyrob/commonbasis/blob/1159893abd5aac0ef58f83452b89b61fc2529585/AGENTS.md) | File search, guide search, project instructions, intake guide and code, research guide, caller review and intake tests. Add `status --id ID` and label the older data `saved_review`. |

Only A had the suggestion in the project instructions. Both could use the command and both confirmed they had skipped it. Both specified exact open IDs, an error for closed IDs, no repository access, no writes and unchanged plain status. Both proposed checking an updated reminder. The component and returning user's need were supplied. This does not test whether a worker can discover an affected owner under [#84](https://github.com/lossyrob/commonbasis/issues/84).

## What changed in the tests

A implemented [the focused status command](README.md#return-to-one-open-item) with a standalone saved-state fixture. After both designs were in, Europa asked B to run the source lookup for `intake.py`. B kept the design and followed the questions to [the existing handoff tests](test_caller_review.py). B proposed checking the command across an actual reminder update and closure, with a second item still open. A moved requirement also showed why a saved path needs verification.

Europa used that fixture and added a case chosen before the comparison. Record a caller review, change its reminder, close it and reuse the ID for an unrelated reminder. The first assessment is still in recent history. A deliberately faulty copy searched that history when the open item had no review. All 13 [intake tests](test_intake.py) passed on that copy. The extended handoff test failed because the unrelated reminder inherited an old assessment. The proposed code passed using only the open maps.

```sh
python3 -B loop.py --source experiments/factory/ongoing/intake.py --with-observations
python3 -B -m unittest discover -s experiments/factory/ongoing -p test_intake.py
python3 -B -m unittest discover -s experiments/factory/ongoing -p test_caller_review.py -k test_scan_points_to_review
```

## Reading and upkeep

After the four [Flask handoff visits](click-replay/README.md), we simulated a reminder change and added a second open item. With only the saved state and Git off the search path, full status printed 9,769 bytes and the selected review printed 1,329. After closure the ID failed. Reusing it printed 101 bytes with no review. The second item stayed readable. Plain status matched main byte for byte at all three steps. Both commands still parse the full state file.

To reproduce the sizes, continue [the replay](click-replay/handoff.py) in its temporary directory before cleanup. Scan the same final commit at 16:00 UTC on 14, 15 and 16 May 2025 with the same items. Record each batch with summary `Simulated follow-up`. On the first, keep `separate-output` with `Check the moved constraint at next supported release` and `separate-output-2` with `Unrelated action`. On the second, close the first ID with `Verified`. On the third, keep that ID with `New ordinary reminder`. At each step copy just `reviewed.json` and count stdout bytes including the final LF.

Editing intake reopened two recorded questions, including the path comparison that the new command does not use. We reran both sets of checks. This is a cost of linking evidence to whole files. At the next change across components, look for a decision that depends on something outside the local guide before investing in more prompts or finer links.

A and B ran with explicit GPT-6.2 Sol, medium effort. A returned as implementer and B as a second reader. Europa coordinated, integrated and checked the result with inherited GPT-6 settings, effort unknown. No separate experimental judge scored this pair. Both workers reported 1,412 tool-output tokens for the guide excerpt. B reported another 939 for the directed lookup. These partial counts and the output sizes establish neither total cost nor time saved. The study used supplied local tasks and no shared store.
