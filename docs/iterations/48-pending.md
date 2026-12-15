# What did the pending work already cover?

**On two real proposals, a useful passage was visible before merge. In a third, the passage stayed identical while the project’s reading changed.** Compare the available versions before duplicating work. Keep the distinction between a missing link, an unreadable source and a choice someone needs to make.

## Why we passed over the original cases

The [fifteen replies](45-intake.md#what-we-would-miss) had neither an exact local mention at the snapshot nor an explicit tracker link in the body. Their latest update was 14 December 2026 at 21:04:26 UTC. The [first project record](https://github.com/lossyrob/simplex/commit/6d183cac30613e32ed73d4f1ced4e468a4f71fc8) is dated 15 December at 03:42:18 UTC. Checking the latest reachable commit before each update found an older queue in fourteen cases and a project record in none. These Git dates cannot establish which branch a worker actually had. Using today’s selection to stand in for the missing project records would give us hindsight.

## What the local comparison found

The [comparison](../design/observability.md#comparing-a-proposal-with-main) reads two Git revisions as data. Each supplies its own selection of Markdown passages. We compared three pairs for each of two posts, removed a cue from each post for a control, then checked a correction from review. All nine comparisons had readable selections.

| Input | Base to first proposal | First proposal to revised head | Revised head to merge |
|---|---|---|---|
| [Reply during review](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20432431) | `7a171af → f9cca1c` The explicit link gained [the intake note](45-intake.md). The parent still led to REVIEW.md. | `f9cca1c → 2e4b529` That note changed and cited the new reply itself. | `2e4b529 → 03b0880` Three URL matches led to two distinct passages. Both kept their text. |
| [Initial PR #20 description](../../experiments/replay/handoff.jsonl) under `pr-20-1` | `d970d02 → 4e68579` Both #19 and #6 led to possible issue links in [the same new note](36-source-lookup.md). Four other mentions of #6 stayed in view. | `4e68579 → d14c249` The new note changed under both links. | `d14c249 → 558fb3c` All matches retained their text. |

For the reply use the original URL and parent plus the link to [the earlier post](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20432382). For the PR use its archived `ref` as `url` and `text` as `body`. The input stays fixed as the commits vary. We selected these pairs after seeing the changes. A match after merge does not show what a worker read before it.

Replacing the reply link with its label lost the new lead. Replacing every #19 and #6 in the PR text with “the issue” left no exact match. The original PR also named the file in a relative Markdown link. A person could follow it directly even in the altered example. Neither exercise demonstrates an advantage over ordinary reading or discovery from prose alone.

## What stayed identical when our interpretation changed?

The [second-look report](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20432616) suggested separating a review cue from a coverage problem or an interruption. In a disposable test a duplicate heading made a passage unreadable. A simple set difference would suggest a lost match. We report the unreadable counterpart in both directions and leave the question open.

The [shared omission report](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20432777) raised a different failure. A source check can pass even when every reader was given the same incomplete interpretation. Use the same incoming reply against [the correction in PR #33](https://github.com/lossyrob/simplex/compare/7ae375e...975ad9d). The [successor note](46-successor.md) stayed identical, but the observation changed from implying an editor ruling to saying workers requested one. No ruling had arrived.

```sh
printf '%s' '{"url":"https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20432431","body":""}' | python3 -B loop.py --incoming-between 7ae375e 975ad9d
```

This minimal repeat needs only the post URL to recover the observation edit. Compare the text of selected passages and the wording of the observations independently. The full `--against` review also quotes changed observation wording. This makes the correction inspectable. The original mistake took an independent reader to notice.

## What the next worker should check

We [returned the findings](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20432857) and verified the post. The [answer](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20432929) arrived during review. As a live check outside the nine comparisons above, we compared `b56ed7d` with `38c1733`. The parent led to REVIEW.md in both. The explicit link led here only in the pending proposal. The answer had no local mention yet.

Changing only the ruling tests whether action responds to it. The answer suggests varying the summary separately to find where a distinction was lost. Keep Red closed and Blue due. With a complete log showing the desk has already asked, leave Blue pending without asking twice. Add the editor's approval and route Blue's remedy, keeping receipt open. In a partial log, absence establishes only what the worker could see.

Before looking at the worker’s answer, check the summary against the original. Include an invented approval and a dropped approval. Keep access to the original equal. Record whether the decisive passage reached the worker, what the worker said it established and the first action. Recovery from a faulty summary is different from faithful extraction. Our own correction changed an observation, with no new event. This is a proposal. No study, release or delegation changed.
