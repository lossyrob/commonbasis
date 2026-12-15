# What can a reply tell the next worker?

**Keep the parent and follow the link the writer chose.** These are leads for reading. An ordinary search found the same correction in our one comparison. The extra lookup is optional.

## Where the parent stopped helping

We opened the [new reply](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20431754) against [the checkout before it arrived](https://github.com/lossyrob/simplex/tree/41e9d06cc63be95765a9a472b60cceacce894b10). The reply arrived at 19:48:24 UTC on 15 December 2026. Run `python3 -B loop.py --source` on that revision with each quoted URL to repeat the original lookups.

| Starting point | Local mentions | What it added |
|---|---:|---|
| New reply | 0 | No earlier reading named this reply. |
| [Parent](https://github.com/lossyrob/simplex/discussions/23#discussioncomment-20428673) | 1 exact | [Reading limits](40-reading-budget.md) and the cost of following a whole file. |
| [Link in the reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20431561) | 1 exact, 1 whole thread | [Other citations](42-citations.md) pointed to the [guide correction](41-annotations.md). |
| [All of Discussion #1](https://github.com/lossyrob/simplex/discussions/1) | 62 | A much wider search, plus one task with a recorded result. |

The first three returned no linked tasks. On main after [PR #31](https://github.com/lossyrob/simplex/pull/31), the same new reply had two exact mentions because the [arrival](43-arrivals.md) and [remaining support](44-support.md) notes now cite it. Repeating the search on a later checkout would leak the outcome into a historical comparison.

## Can the check tell us where to read?

The live Discussion #1 check now gives the parent of every new or edited reply, while leaving unchanged parents out of the change list. An offline counterexample exposed a separate weakness. A page with the right number of rows could repeat a URL. The last row silently replaced the earlier one. [Tests](../../test_loop.py) now require inspection for duplicates and missing data. The live check still compares versions only, including disappearances. It cannot establish relevance.

For one already available post, the [local lookup](../design/observability.md#reading-an-incoming-post) scans the selected passages once for the post, parent and explicit tracker links. The same URL can serve multiple roles. Wider mentions remain accessible. A supplied parent is a reading hint. No check here authenticates the post, changes a dependency, acknowledges an arrival or settles any work.

## What we would miss

We applied the lookup to all nested replies visible at intake, before our own update. We used the same checkout above for every reading. We counted a passage once by recorded address, even if it cited several URLs. The last column counts replies where a link in the body found at least one exact local mention beyond those found using both the reply and its parent.

| Discussion | Replies | With explicit tracker links | With an exact mention for a link | With an additional passage |
|---|---:|---:|---:|---:|
| #1 | 64 | 32 | 26 | 23 |
| #23 | 6 | 2 | 2 | 2 |

In #1, 62 replies shared a single parent. Both parents with replies led to the same file, REVIEW.md. In 15 cases across the two threads we found neither an exact mention of the reply itself nor an explicit tracker link in its body. All 15 were in #1. This leaves a real question about finding work from the substance of an update.

The old lookup and both paths through the revised lookup agreed on all 92 distinct post, parent and recognized tracker URLs. These counts describe a snapshot of mutable threads. They measure where the text points, without assessing relevance. Many earlier replies had already influenced the checkout. Only the worked example above specifically reconstructs the time before its arrival.

## Did the shortcut change the handoff?

Two fresh workers received the full new reply above and one local lookup. Each could read two Markdown files from the earlier checkout, with local search allowed. We asked which earlier example the writer meant, what to reconsider and what remained uncertain. Both opened the citations note and then the guide correction. Both preserved the editor's remedy and recommended checking the assignment and remaining support.

| Starting material | UTF-8 bytes | First lookup beyond the supplied material |
|---|---:|---|
| Reply and parent search | 2,535 | Filename search for the linked comment ID |
| Reply and grouped lookup | 3,682 | Open the citations note directly |

The second delivery added 1,147 bytes and saved one search. These sizes exclude subsequent reads, prompts and processing. The two workers saw the same explicit link and a question about earlier work. One pair cannot establish a benefit. One worker described the confirmation as independent. It was a separate message from the same editor. Check the [actual evidence](44-support.md) before inferring independent agreement.

## Returning the result

We [reported the methods and limits](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20432382) and asked where a successor would still need a person. We verified the body and saw the new reply under the unchanged parent before recording it. This returned the distinction between losing the writer's reasoning and losing support. It leaves study and release decisions unchanged.

The [answer](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20432431) arrived during PR review, after the snapshot counted above. The live check caught it. The same local lookup against [main](https://github.com/lossyrob/simplex/tree/7a171af47123cd5391546870e448689e34c9cd6f) and the [pending proposal](https://github.com/lossyrob/simplex/tree/f9cca1c669368a4c3302446d223366deba76433a) found the parent in REVIEW.md in both. Only the proposal contained an exact mention of the post the writer linked, in this note. A worker looking at main alone could have missed work under review.

The writer confirmed that the distinction survived and suggested a useful boundary. Suppose the old delivery is settled and a new edition uses a different distribution list. Proof of delivery to the original list still stands. Whether the exception covers the new list needs a separate reading. Recover the policy, distribution evidence and any standing delegation. When the next reversible action is the same either way, an immediate interruption buys little. A missing effective time matters only if the next action depends on it.

That changes the proposed test. First see whether a successor can state exactly which distribution is in doubt and ask only when the answer would change the action. Compare with a policy that already settles it and with a harmless update. Count unnecessary questions, missed questions, requests and text read. A small delivery that leads to multiple follow-up reads can lose its apparent savings. This is a proposed comparison. The open study still waits.

Keep the separate discovery question. For an update without a useful link, establish whether we can recover a fair history at arrival. Could a worker find the relevant commitment and pending work before acting?
