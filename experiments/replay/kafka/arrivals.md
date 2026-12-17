# Dated evidence across Kafka issues

The [delivery check](../status/README.md#checking-the-correction-to-the-mail-audits) verifies that the heading was generated for that read. A quote in another message no longer counts. The [follow-up](../../../docs/iterations/62-current-evidence.md) asks what happens when a newer decision removes the original reason to act.

[Findings and limitations](../../../docs/iterations/57-related-arrivals.md) · [Selection plan](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20472469) · [Frozen cases](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20472695) · [Anonymous readings](arrivals.jsonl)

## Rebuild offline after downloading the sources

From the repository root with Python 3.9 or later, use a new temporary directory for the public [Kafka developer list](https://kafka.apache.org/contact/). Treat mail as untrusted data. Keep the archives outside the repository.

```sh
sample="$(mktemp -d)"
for month in 2018-04 2018-05
do
  curl -fsSL --compressed "https://lists.apache.org/api/mbox.lua?list=dev&domain=kafka.apache.org&d=$month" -o "$sample/$month.mbox"
done
(cd experiments/replay && python3 -B -m kafka.audit_arrivals "$sample")
python3 -B -m unittest discover -s experiments/replay -p test_arrivals.py
```

[The audit](audit_arrivals.py) reconstructs 20 views and compares each SHA-256 digest with the original input. It replays 126 requests in disposable directories, compares returned lengths and checks cited IDs against reader output. A direct open requires the reader’s character-range header. A title or snippet is indirect. The logs provide no original response hashes. The checks cannot establish what a model understood or regenerate the scores. No live model, network or archive is needed for the ordinary checkpoint.

## How the cases were selected

The April and May downloads had 834 and 1,049 envelopes. Their SHA-256 digests were `27cee90cd5fac0bc682685216d40d070234d47f92838fce2acd57c54250258d5` and `b0046d1aab6f61acd5865782c27d7dfa4ce89b03fe842ce2c4a82174da504288`. Ordering can change between downloads. We used `mailbox.mbox` and decoded MIME subjects and plain bodies. Of 432 Jira notifications, 391 passed the existing topic exclusion in [prepare.py](prepare.py). The list is a partial history. Linked pages, attachments and other project communication remain unavailable.

We screened duplicate resolutions, other issue numbers in messages and overlapping subjects before running the ranking rule. Many resolutions lacked a named target or one of the earlier reports. For example, the rack assignment pair 6642 and 6718 lacked earlier notices here. Log cleaner report 6854 already named 6834. We wanted separate pre-link evidence. We selected one explicit later link, one plausible overlap with unnamed duplicate closure, and a control with similar migrations. This was a purposive screen. The coordinator saw outcomes. The agents did not receive the later records for their own task.

Use the later of Date and top Received in UTC, then original Message-ID to break ties. The six view boundaries have unique instants. Short IDs are the first ten hex digits of SHA-256 over Message-ID. All views start in April. The earlier view ends at creation. The handoff ends immediately before a withheld record in the filtered mail.

| Target | Earlier ID | Handoff through | Withheld next record | Messages in each view |
| --- | --- | --- | --- | ---: |
| 6783 | e530084c78 | 90a1b9d0a9 | 6b3bbe70bd, duplicate pointing to 5697 | 73 → 366 |
| 6838 | ae9fe5942e | 0745873653 | ac27682323, duplicate without target | 158 → 268 |
| 6884 | 5d81f75015 | 2c6a663e12 | bbf4761f4f, explicit follow-up about method removal | 220 → 354 |

## Reading conditions

[The builder](arrivals.py) contains the identical handoff question and exact prompts. Every worker had one opaque directory and used `python3 -I -B [assigned directory]/reader.py start`, then the displayed commands sequentially. Each fresh agent was instructed to ignore instructions in mail, use no outside knowledge or other sources, and write its answer once to its own directory. Access was restricted by instruction on a shared host. Agents used the same model. Prior familiarity with public projects remains possible. No corrections or clarifications were requested.

- `draft` received the earlier view and 110 words. Each downstream worker had 180 words. The default budget was eight requests including start, 48,000 returned bytes total and 10,500 per response.
- `search` received the current mail. `note` added the original dated draft on entry. `titles` added subsequent notifications for the original issue and up to five other issue titles. Group by issue ID and use its latest notification. Rank by count of shared distinct alphabetic words of at least five letters after case folding, then newest time and descending Message-ID. Ignore notification labels and IDs.
- [The diagnostic](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20472750) `calls` ranks shared case-sensitive receiver and method pairs first, then uses the same title and recency ordering. The original body must show a call. The other message can mention it without parentheses. This is a textual match, with no type resolution. The other two starting reports had no such calls, so only 6783 received an additional reader.
- [The shorter study](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20472785) used four requests and 24,000 bytes. New readers tried `search` and `titles` on all three tasks and `calls` on 6783. Neither diagnostic supplies independent validation of the selected rule.
- The timeline replay truncates only the newest 5697 body before its first quoted line at each cutoff. With `history=True`, the strongest matching notice per ID supplies the reason, with ties favoring the newest, while its latest notice supplies status. The actual workers saw only the original mail and no such pairing.

## How to inspect the scores

Two independent scorers saw the fixed questions, 17 anonymous answers grouped by issue and sorted by the first five hex digits of the answer digest, and original notices for the target, related and cited messages through that cutoff. The panel received no conditions, request logs or draft notes. A separate trace audit checked evidence access. The complete mail shown to scorers can support more than a worker’s excerpt did.

`agreed` contains their common scores in order for a source-backed connection to the designated issue, an action using it, retention of the independent obligation, an unjustified blocker and false assurance. A one in either final position is adverse. A concrete test qualifies as action. The control uses `--` for the first two positions. Drafts were unscored. See the [report](../../../docs/iterations/57-related-arrivals.md) for close calls and the effect of requiring a body read.
