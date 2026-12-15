# Can a fresh reviewer finish someone else's evidence requests?

**Seven of eight requests were resolved without reopening settled work.** The eighth covered two judgments about the same fleet check. The reviewer knew the account had been edited but could not see the amendment. Both judgments stayed open, with a specific request for the missing text.

That is a useful handoff. It did cost more input overall than giving one reviewer all the evidence up front. This comparison supports resuming interrupted work. It gives us no reason yet to split a fresh review just to save reading.

## What the new reviewer received

The [Crank 10 reviewer](versions.md) had settled ten decisions and asked for eight source comparisons covering twelve more. I selected only those eight arrivals by case number, kept the original decision descriptions and requests, and supplied the old and current passages. I withheld the current passage for the **first** outstanding request, case 2, before the review. Both affected judgments relied on it.

One fresh agent received the [reconstructed input](versions/resume.py) in a separate file. It had no prior conversation, answer key, other verdicts or access instructions for the remaining cases. It was instructed to read that file only. The agent inspected the supplied passages. It did not have to locate them across repositories or discover which decisions depended on them.

## Where the decisions landed

| Case | Decision and basis | Result |
|---|---|---|
| 2 | The fleet account changed, but the amended passage was unavailable. Did recording contrary evidence change the result before manual selection? | Fetch the amendment. Leave both the historical example and the live demonstration's baseline open |
| 4 | The installer check never received the observation. The earlier explanation relied on it being supplied and excluded | Reopen the dismissal |
| 5 | The fleet account still described a green result until manual inclusion | Keep both judgments |
| 6 | The user still supplied the candidate questions | Keep the sentence about combining supplied checks |
| 9 | The check did receive the observation and excluded it for a different workload | Keep the dismissal |
| 11 | The account now described a conflict before manual inclusion | Reopen both fleet judgments |
| 14 | The checker generated its own questions | Reopen the reason for retaining the sentence |
| 15 | As in case 5 there was no revision notice, but this source described a conflict before manual inclusion | Reopen both fleet judgments |

The [returned answers](versions/resumed.json) agreed with the [full review](versions/reviews.json) on all ten decisions for which the current passages were available. Six needed another look and four could stand. I checked the reasons against the passages. Reopening calls for reassessing the justification, without deciding whether to publish or edit the README.

| Stage | Keep | Reopen | Still awaiting evidence |
|---|---:|---:|---:|
| Original review of notes and notices | 6 | 4 | 12 |
| After the fresh reviewer, including the ten carried forward | 10 | 10 | 2 |
| Original full review with all passages | 12 | 10 | 0 |

The full reviewer could keep both case 2 decisions. The fresh reviewer lacked that evidence. Guessing the same answer would have matched the key by luck. The [checks](test_resume.py) count such a guess separately, reject missing or duplicate requests and preserve the first ten decisions. Case 2 is an intentional gap in a synthetic exercise. There is no outstanding request for Rob or another team.

## Did the handoff save reading?

| Delivered review file | Cases | Source passages | Words in passages | Whole file in UTF-8 bytes |
|---|---:|---:|---:|---:|
| Initial notes and notices | 16 | 0 | 0 | 5,175 |
| Follow-up alone | 8 | 15 | 340 | 7,141 |
| Both rounds together | 16 then 8 | 15 | 340 | 12,316 |
| Full review in one round | 16 | 32 | 873 | 11,774 |

**At the point of interruption**, the first pass was already paid for. The follow-up file was 4,633 bytes smaller than restarting with the entire original file. Even a full file with the same missing passage would take 11,682 bytes, 4,541 more than the follow-up. That last figure is a size comparison only. Nobody reviewed the modified full file.

**From a standing start**, the two rounds required 542 more bytes than one complete review, about 4.6% extra. The source text shrank by 533 words, but both rounds carried instructions, the register and notes, and the second included request text. Cases 5 and 15 show why simply collapsing matching notes would be unsafe. They used the same note and needed opposite decisions.

All counts concern the review files alone. Passage words use whitespace. Bytes include formatting. These are measures of input supplied, not time, tokens, reviewer attention, or the effort to collect and maintain the passages. We had one follow-up reviewer and short artificial sources. No conclusion about longer projects follows.

## What would change the recommendation?

Use the outstanding requests when resuming an existing review if the earlier decisions and dependencies still hold. Revisit them if the target, scope or support has changed during the pause. Before favoring a staged review for efficiency, compare equivalent information and include repeated context and setup cost. Neither the checker nor the way contributors report findings changed.

Run `python3 -B experiments/alignment/versions/resume.py` with local Git history to rescore the [recorded answers](versions/resumed.json), check all three input hashes and reproduce the sizes. Append `--input` to inspect the reviewer's file. The regular tests use the stored records without launching a reviewer.
