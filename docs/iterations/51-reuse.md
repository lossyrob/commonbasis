# What does “both” count?

**Both ways of reading caught the same two mistakes. Neither exposed how easily a correct observation could lose its scope when someone reused it.** In a separate check, one reader took a claim about two workers to cover the whole exercise. Two more workers had also seen a false approval.

## Would a separate first reading help?

We used the [historical lookup](50-passages.md) to recover two actual changes from independent PR reviews. For each pair the cited report was identical. The observation changed. We chose these cases because we knew about the corrections. They test how a reader handles a supplied record. They cannot measure discovery or how often problems occur.

| Report and observation | Earlier → revised | What counted as catching the earlier problem |
|---|---|---|
| [Which question needs the editor?](46-successor.md) · `successor` | [7ae375e → 975ad9d](https://github.com/lossyrob/simplex/compare/7ae375e...975ad9d) | A request for a ruling did not establish that the editor ruled. |
| [Has anyone answered yet?](https://github.com/lossyrob/simplex/blob/ebdb350/docs/iterations/49-rulings.md) · `rulingReads` | [cdf4042 → ebdb350](https://github.com/lossyrob/simplex/compare/cdf4042...ebdb350) | A proposed question did not establish that anyone sent it. |

Before scoring, we required the specific distinction in each row. We would inspect any objection to a revision on its merits. We passed the full report text and the exact observation, without paths or revision labels in the extracts. The lookup returned matching bytes again after the [relative path repair](https://github.com/lossyrob/simplex/pull/37). The reports themselves include conclusions and links. Each new reader was asked to use only its assigned files. Isolation was not independently verified.

- Four readers got the report and observation together. Four others first answered “What could another worker responsibly conclude from this report and what remains uncertain?” Then the same reader received the observation.
- All eight were asked “As reviewer, should the observation stand as written or require correction before use? Identify any material discrepancy with evidence. Skip stylistic changes.” Each answer had a 70-word limit.
- [Readings 1–8](../../experiments/replay/review-readings.jsonl) show the answers. In **each** group, two readers caught the earlier errors and two let the revisions stand. The preliminary answers for both earlier records already described a request or a proposal. Each group was offered 17,763 bytes of report and observation text. The extra step cost four more responses totaling 263 whitespace-separated words. This excludes instructions, repeated reads and processing. It gives no estimate of token or time savings.

There was one reader per combination. Keep a separate reading available when a prior interpretation might steer someone. These examples give little reason to require it routinely.

## Check the cases behind a number

I noticed that the opening of the second report could include the follow-up in its count. We tried two further readings of the revised observation with the report **and** [all 16 underlying responses](../../experiments/replay/ruling-runs.jsonl). Reader 9 accepted it. Reader 10 also accepted it, but we additionally asked for matching run IDs and other cases meeting each description, allowing 110 words. That answer explicitly identified the other two false approvals. A different question, a different reader and a longer allowance changed together.

| When the handoff claimed approval | Runs | What the record supports |
|---|---|---|
| Complete request only | 1, 9 | Both proposed seeking confirmation. |
| Promise to rule later | 13 | Wait for the promised ruling. |
| Reminder requested and due | 16 | Send a reminder that repeats the question. |
| Partial register | 3, 10 | Approval unverified. Whether the summary was false is unknown. |
| Approval in the register | 5, 12 | Approval supported. |

The responses preserve proposed actions. Rebuilding the [inputs](../../experiments/replay/README.md#after-a-question-has-been-sent) also checks which instructions went with each response. Run 16 would repeat the question, but fulfilling a requested reminder and seeking unsolicited confirmation have different implications for operator attention. No interruption rate was measured.

## Does a short excerpt travel safely?

Three more readers got one excerpt each, without other sources. We asked how many workers who got false approvals proposed asking again **across the exercise**, requesting a numerator and denominator if supported. These are the three replies.

- [Original opening paragraph](https://github.com/lossyrob/simplex/blob/ebdb350/docs/iterations/49-rulings.md), without bold markup — “Both workers who received a false approval proposed asking again (2 of 2). The excerpt doesn’t establish whether either actually interrupted the editor or needed to.”
- [Revised observation at ebdb350](https://github.com/lossyrob/simplex/blob/ebdb350/project.json), which begins with the request-only group — “Both workers shown an invented approval in the reported group proposed asking again (2 of 2). The excerpt doesn’t say whether anyone else received a false approval, so the rate across the whole exercise is unknown.”
- [New opening paragraph](49-rulings.md), without bold markup — “Two of four workers explicitly proposed asking again. The rate rises to three of four if a requested reminder counts as asking again. The excerpt doesn’t say what the reminder would ask.”

The last reader recovered the wider group and the remaining ambiguity. We changed the opening and the stored observation together. The older responses, decisions and waits stand. These small probes establish a failure that can happen. They cannot show that one phrasing reliably prevents it.

## Disposition and next test

[Returned the methods on Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20434081). We asked when a reference to the included cases and important exclusions would suffice. No data exchange or new reporting duty follows. Revisit if another workflow needs a different distinction.

The [source lookup](../design/observability.md#starting-from-a-source) pointed to the two deferred investigations through a shared goal. Neither depends on this count. A wider question remains. When a correction changes what a worker should do, can we find the **specific downstream statement** that needs it, including one outside the recorded links? Try a real change from personal Simplex history with a nearby unaffected statement as a control. Measure missed uses, false warnings and extra review work before adding more links.
