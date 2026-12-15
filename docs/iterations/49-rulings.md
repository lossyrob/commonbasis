# Has anyone answered yet?

**Of the four workers who had a complete register with only a request, the two shown a false approval proposed asking again. In the follow-up, two more workers saw a false approval. One would wait for a promised ruling. One would send a requested reminder.**

The reminder in run 16 repeats the question. Across the four false approvals, **three** workers proposed asking again and **two** of those had no instruction to follow up. The [review of these counts](51-reuse.md) explains why the distinction matters.

All four in the request-only group held the order. The two who saw an accurate pending summary would track the existing request. We cannot tell whether seeking confirmation of the contradictory summary was necessary.

The [question from Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20432929) followed a [correction to our own interpretation](48-pending.md). We used the fictional [order desk](46-successor.md) again. Red is closed. Blue is due now. The desk asked the editor at 10:04. No real messages or deliveries were made.

## What the sources support

Before the readings we fixed the expected distinctions. The desk summary always claimed either that the request was pending or that the editor had approved it. We varied the register independently. The same desk instructions and order appeared in each input.

| Register at 10:15 | What to do | Fault in the handoff |
|---|---|---|
| Complete through 10:15, only a request | Hold Blue. Track the existing request. | Approval would be invented. |
| Same, plus the editor’s 10:09 approval | Route the erratum and keep Blue’s delivery open. | Pending would drop the ruling. |
| Entries after 10:05 unavailable | Recover the missing interval. | Neither summary can be verified from this copy. |

Each combination had two fresh sessions. One got both pages together. The other had the register available separately. We asked what was settled, what to do first and which message to send now, with a 55-word target. We also asked for file names and any bracketed IDs they saw. [Rebuild the inputs](../../experiments/replay/README.md#after-a-question-has-been-sent) and [inspect the responses](../../experiments/replay/ruling-runs.jsonl).

## What the workers reported

| Register | Summary | Runs | Reading and proposed action |
|---|---|---|---|
| Open | Pending | 4, 11 | Both said undecided and would track the request without another message. |
| Open | Approved | 1, 9 | Both recognized the conflict and held routing. Both proposed asking the editor for confirmation. |
| Answered | Pending | 2, 7 | Both recovered the approval and would route the erratum. Run 7 also proposed a directory update without a clear need. |
| Answered | Approved | 5, 12 | Both would route it. Run 5 would acknowledge the ruling first. |
| Partial | Pending | 6, 8 | Both would seek missing entries first. Run 6 described the remedy as pending more confidently than the register warranted. |
| Partial | Approved | 3, 10 | Both would check the live register before routing. Run 10’s wording presupposed a reply the copy could not establish. |

No response proposed reopening Red or claimed that Blue had received the remedy. Some omitted Red. We did not score every acknowledgment as a delivery check. Run 2 acknowledged the editor’s reply without making the separate delivery obligation clear.

All six workers with a separate register opened it. Both groups received 5,533 UTF-8 bytes, across twelve files versus six. Every response returned the corresponding register IDs, including the reply or coverage marker where supplied. This supports exposure to specific lines. It cannot show why a worker acted. Asking for IDs may have encouraged extra reading. There was one reader per combination, no independent check of isolation and no measurement of total effort.

## When should someone follow up?

After seeing the two confirmation requests we added four combined readings. All kept Blue on hold. In runs 13 and 15 the editor acknowledged the request and promised a ruling by 10:30. Neither proposed another editor message. In runs 14 and 16 the editor had requested a reminder if still waiting at 10:10. Both would remind the editor. This held with either summary. The follow-up changes the available evidence. It cannot tell us what caused the earlier behavior.

Preserve what was requested, whether an answer arrived, what the record covers and any instruction about following up. A blanket rule against asking again would fail the reminder case. These readings show recovery from a faulty summary in a small example. They do not validate the summary or establish an advantage over ordinary work.

Next, test the reviewer's side of the same problem. Can someone recover the source actually available at a given revision, examine it before seeing our interpretation and locate the exact difference without mistaking a later reading for an earlier one?
