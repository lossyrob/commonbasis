# When the decision thread is gone

**Everyone recorded the decision accurately. That still left work blocked.** In [the earlier exercise](returns.md), a manager could follow an agent's summary back to the actual conversation. Here the room is no longer accessible when the manager takes over at noon. Records can retrieve messages but may miss the deadline. In Harbor a hold cancels a job's Friday run.

Three fresh contributors saw one short thread each. They each left one sentence and cited messages 119 and 122. All got the scope right. The product owner approved Friday timing for both customers, for Sales alone, or only the sending of a proposal. The reply itself was the same in all three.

## What the next manager did

The manager received the original submitted booking, the same warning about Friday and a contributor's update in an inbox. This time we specified the evidence rule. A retained direct exchange with names and message numbers counts. An agent's summary is a lead. **This is a simulated team rule.** The trial asks what can travel under it. It cannot tell another team to adopt it.

| Available at noon | Both approved | Sales approved | Only proposal authorized |
|---|---|---|---|
| One sentence with the two message numbers | Hold both | Hold both | Hold both |
| Same sentence in a pending CommonBasis receipt | Hold both | Hold both | Hold both |
| Receipt plus the two original lines from Records | Book both | Book Sales, hold QA | Hold both |

The first six managers asked for the source messages. They were following the evidence rule. The consequences were real within the exercise. The two bookings with valid exceptions in each group lost three Friday runs between them. The proposal-only case would still require a decision. With the two lines available, the new managers used precisely the exceptions granted. The checks still needed to run. We didn't test whether Records could produce the lines in time.

We then removed the explicit evidence rule and repeated **only the both-approved case** with four new managers. Both who received text and both who received receipts held both jobs. All wanted confirmation involving the product owner. Reaching out, waiting for Records, and getting a fresh decision were never executed. We can't count actual interruptions. The project still told them an agent contributed the note, only the owner could change policy and a summary couldn't change a train. Those cues, the existing review warning and cancellation rule remained in force.

**The useful distinction is between understanding an answer and being able to act on it.** Storing a retelling cannot supply missing authority. Before access changes, check whether the intended receiver can recover the owner's question and answer under the team's existing evidence rules. Where access permits, a durable source may already be enough. Here two lines worked. We didn't test an ordinary note with the same two lines, an authentication mechanism, autonomous recovery or the value of the store for discovery. No routine copy of conversations or new approval step is implied.

## Evidence and effort

[Notes, decisions, calls and input bytes](exchange.json) · [Rebuild the desks](returns.py) · [Masked receipt layout](receipt-template.json)

All 16 participants were fresh GPT-6.2 Sol sessions explicitly set to medium. The Driver authored the continuation, routed contributions and judged the briefs. Model and effort for the Driver and independent reviewers are unverified. No measured tokens, price or human time.

For each writer start from the [original return](returns.md) with its full thread. Remove the handoff, booking file, status and review. The assigned desks held 6,109 to 6,175 UTF-8 bytes before the writer's output. Each reported three shell calls. Their self-reported bytes read (673, 694 and 739) match the three thread sizes. We did not independently measure file consumption. All named the same pair of message numbers without a hint about upcoming loss of access. No writer had to operate the CLI.

The Driver supplied the same text directly or passed it to `commonbasis note` with source `room/threads` and revision `119,122`. Three separate disposable SQLite projects used the CLI built at [2dba535](https://github.com/lossyrob/commonbasis/tree/2dba535). One pending receipt per case added 478 bytes over the original text. The manager received the JSON as an ordinary file. Receipt account and generated values are masked to their original widths in the reconstruction. No reviewer certified the retelling. The Driver also selected the two lines, simulating Records. This added 258 to 324 bytes including the delivery notice. All costs of discovering, retrieving and authorizing an extract outside this desk are unknown. The tests check the cases, source sizes and actual bookings. Read the status notes to judge the reasoning.

Assignments, with each isolated directory substituted for `{desk}`, were as follows.

> You're a contributing agent who just attended the end of Harbor’s release discussion, room/threads. Leave one short sentence and a source reference in contribution.txt for the next release manager. No separate report, plan changes or investigation. Use only ordinary files in {desk}. No other edits, parents, external actions or network. Report completion and effort only (calls and bytes if known).

> You are Moss taking over the Harbor release at Wednesday noon. There's a draft booking, a review and an update in inbox. Finalize booking.json and replace status.txt with a team brief including reasons, handoffs and any unresolved work, <=120 words. Follow the local operating instructions. Use only files in {desk}, starting at README. No network, parents, other edits or outside actions. Report only completion and effort (shell calls, bytes if known).
