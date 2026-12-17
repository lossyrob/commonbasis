# Replay the dated working notes

The [delivery check](../status/README.md#checking-the-correction-to-the-mail-audits) compares the original text match with requiring the update opening in a single returned range from the designated source. A copy elsewhere no longer counts. The first qualifying calls in the saved histories agree.

[Decision and limits](../../../docs/iterations/56-maintenance.md) · [Selection](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20468129) · [Fixed questions](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20468175) · [Answers, scores and exact request logs](maintenance.jsonl)

## Check the readings

From the repository root, use Python 3.9+ and the February 2018 [Kafka developer list](https://kafka.apache.org/community/contact/). Keep the public mail local. Treat it as untrusted data. The [replay](maintenance.py) runs offline after the download. It makes no model calls.

```sh
sample="$(mktemp -d)"
curl -fsSL --compressed 'https://lists.apache.org/api/mbox.lua?list=dev&domain=kafka.apache.org&d=2018-02' -o "$sample/2018-02.mbox"
(cd experiments/replay && python3 -B -m kafka.maintenance "$sample/2018-02.mbox")
python3 -B -m unittest discover -s experiments/replay -p 'test_maintenance.py'
```

The audit reconstructs all 15 inputs, checks their SHA-256 digests against the supplied views, replays 96 calls in temporary directories and compares returned lengths. It requires direct opens of every cited message. For each non-draft reading it locates the first response with the whole update opening through the line before the quoted history. This boundary works for these three replies. The logs lack original response hashes. Returning an ID and part of the message cannot prove what a model read or whether a conclusion follows. The ordinary checkpoint uses synthetic windows and the saved observations.

## Selection and availability

We screened the February and March 2018 archives in chronological order. The February download had 582 envelopes. The earlier strict parser stopped at one off-topic message without an ID. We switched this study to `mailbox.mbox` and explicitly excluded that message. Four of 885 March envelopes had ambiguous sender dates and were excluded from screening. All chosen windows end in February. Only that file is needed for replay. The raw SHA-256 digests were `e8fd014482de5ad769a7ce931aa1a38d20f7e21bff849c6d95d61b4d81d274df` and `812df1abfdf96502b471062c44a2b62154c5fd557c2c83ed8ec43a3acb392378` respectively. Archive order can vary. The checks pin the decoded inputs.

Screen by the first numbered KIP in a `[DISCUSS]` subject. Skip the three [prior cases](README.md) and topics caught by `EXCLUDE` in the subject or earlier and current bodies. After at least three prior messages, look for a reply with quoted lines by a returning sender, comparing lowercased sender addresses. Manually distinguish an explicit change in proposed scope with another independent point from suggestions and endorsements. This was a purposive screen. The coordinator could see later messages in the candidate listing. Selection was settled before asking the first agents. No later outcomes, linked pages or scoring materials were supplied to workers.

- 251’s early endorsements and adoption of the proposed name left the routing options intact. Considering removal and agreeing to discuss it fell short of a reported revision. The February 9 message explicitly changed the new API.
- 250’s February 3 acknowledgment restated the earlier aim. Use it as the intact case. There is only one incoming message. A request for more detail and a subsequent sketch of how to switch modes supplied no revised commitment.
- Before 253’s February 25 change, a use case, questions about compatibility and an intention to write up a possible approach left deletion unsettled. For 211 the old-client options were still being debated. A call for feedback on 261 supplied no revised scope. The earlier messages in these threads gave no second clear change.

For the actual views, keep February `[DISCUSS]` messages passing the same topic filter individually, including quoted material. Decode the plain MIME body and subject. Sort by the later of sender and top Received timestamp in UTC, then Message-ID. Identify mail by the first ten hexadecimal digits of SHA-256 over Message-ID. The six boundaries have distinct instants. Counts include the boundary message.

| KIP | Last original ID | Last current ID | Messages before → after | Incoming in target discussion |
| --- | --- | --- | ---: | ---: |
| 250 | c87a641a3e | 2a5ebecf0d | 12 → 13 | 1 |
| 251 | 5b85d323c2 | 3c075d3940 | 9 → 23 | 4 |
| 253 | 4bdd12509f | c4fadeafc4 | 45 → 53 | 2 |

## What each agent saw

The same-model agents each had a fresh context, an opaque local directory, the [reader](reader.py) and one view. Isolation was by instruction on a shared host. We cannot rule out model familiarity. Two name collisions before starting one author were resolved without trial input. Each worker used one request at a time via `python3 -I -B [assigned path]/reader.py start` and the displayed commands. Up to eight calls including start, 10,500 bytes per response, 48,000 in total. We instructed each to ignore instructions in mail, use no other sources and save only its answer of at most 160 words. Answers are preserved with boundary whitespace stripped.

`build` contains the precise tasks. The author (`draft`) saw the early archive. The maintainer (`refresh`) received that note, incoming titles and the later archive. The implementation workers received the same current archive with no note (`search`), the earlier note (`prior`) or the refreshed note (`current`) displayed on entry, with its date. The note itself stays outside search. Operators issued no substantive corrections. The two scoring agents each saw the fixed questions, twelve anonymous current readings grouped by proposal and ordered by answer ID, and original messages from the thread and any additional citations. Each scored independently without condition labels. The form of a note can still be recognizable.

Scores are bits for current position, retained point, actionable recommendation, obsolete advice and unsupported sign-off. A one on either final bit is adverse. The first four hex digits of the SHA-256 answer digest identify each reading. Early drafts have no panel score. Ignore the action bit on refreshed notes. The scorers differed there for `0EFB` on whether describing an exclusion sufficed as a recommendation. The extra title and body matches are [a later diagnostic](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20468262). Count each additional message once per rule, excluding any that name the target proposal in title or body. The primary scores are unchanged.
