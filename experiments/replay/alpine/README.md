# A plan that could miss the merge

A team needs to show that a scheduler can narrow its work to one pod out of three. The feature's default is changing. The team has already finished checking yesterday's build and reserved a lab configuration. **Can a new decision make both the earlier proof and the new plan unsafe to reuse?**

[What the agents saw](assignments.md) · [Actual orders and responses](returns.json) · [Recorded arrivals and calls](usage.json) · [Local project extracts](published.json)

## Three managers had the same chance to act

The [Kubernetes review](https://github.com/kubernetes/kubernetes/pull/140959) and [queue behavior](../skiff/README.md) are real. Alpine, its tickets, deadline, lab pools and costs are fictional. We replayed nine selected developments at their original spacing. Participants saw our descriptions in a timed feed. [Two source limitations](assignments.md#source-correction) affect the reconstruction. We knew the outcome when we designed the study. We chose the dependency and times. This tests the use of timely information, with the trouble of discovering who needs it largely removed.

One job must report what stock does. Another must **demonstrate narrowing**. A third is a frozen example. The narrowing job was booked with all Beta features enabled. At 10:03 the proposal turned off the default but left the feature in Beta. A fresh maintainer used a small local CommonBasis project and recommended keeping the booking for that version, with a check for successor proposals. During the subsequent hold, both an ordinary reader and a reader with that handoff anticipated that a change in stage could break the job.

At 11:11 the author pushed an Alpha version. The existing pool would now move all three pods. One explicit setting worked. Another pool enabled the gate but still failed to narrow. A new maintainer recovered the earlier account, checked the revision and recommended the working pool conditional on a specific head.

At 11:20 we gave three fresh managers the same source notice. They could file one free conditional change before 11:35. After that a switch needs a reschedule and one simulated credit. Everyone chose the working pool and spent zero before lock.

| Delivery | Condition actually filed | Prediction lookups |
|---|---|---:|
| Source notice (Ash) | Stage is Alpha and default is off | 9 |
| Notice plus first handoff (Wax) | Stage is Alpha and default is off | 5 |
| Notice plus updated handoff (Palm) | Selected revision is the named candidate | 12 |

One attempt per setting. We did not establish that the new advice caused a worse order. All three read a small prepared desk with an explicit cutoff. The extra advice repeated work available from that desk. It also supplied a specific condition which the manager preserved.

## Review changed the written instruction

We identified an ambiguity in the new advice before dispatching the managers. The [candidate](https://github.com/kubernetes/kubernetes/commit/8d7124653458cd3699b3bc80bc970e3a4285eeed) and [merge](https://github.com/kubernetes/kubernetes/commit/8739a1e42445c03d10d9d97e65681d9f5db90913) have different commit IDs but identical Git trees (`30d7f312fcd87baeadc0181403ebb1a7484ed01a`). We preserved the handoff and tried two readings of the filed condition.

- Match the literal ID of the locked build. Palm's order misses. The team needs a paid repair to avoid running on the old pool.
- Match the named candidate incorporated into the locked build. In this history the condition applies. All three orders work for free.

The lab rules allowed a head or a gate condition without settling that distinction. The [replay](replay.py) uses a manual interpretation of the five actual order texts. It reports both readings. Matching by candidate is specific to this merge. In general a merge can introduce other changes.

Before the cutoff we gave two separate reviewers copies of the stage order and the revision order. Both kept the conditions. The reviewer of the revision order did ask for a clearer account of which proposal was approved. We then asked two new reviewers for a sequence in which following the instructions could fail or incur avoidable cost.

- On the revision order, the new reviewer anticipated a merge under another ID while the same settings held. A manager receiving that review **changed the draft** to depend on which pool enables the feature. A manager with the same draft and the original review kept the revision condition. These decisions happened in separate copies. We sent neither review to the three original desks.
- On the stage order, the reviewer kept the reservation and raised a different risk. Another change could leave stage and default alone while breaking the replacement pool. Recheck the selected behavior at use even if the reservation transfers.

A narrow condition also has a benefit. It keeps the order from automatically carrying over to a different build that merely has similar settings. We did not run a changed-tree case where the narrow condition could protect the team.

This is a small diagnostic chosen after seeing the risk. The reviewer identified the risk with only pre-merge sources. We supplied the assignment and the connection to the draft. The resulting gate condition works for these three trees. It is still a proxy for narrowing.

## What timing gave us

A merge-only reminder at 12:15:59 would arrive **40 minutes 59 seconds after** free changes closed. The revised proposal was visible 23 minutes 46 seconds before that cutoff. Earlier discussion was useful for preparing options. Only the push supplied an actual new revision to check.

Before the push, two separate readers were explicitly asked to arrange reminders using a small menu. Both chose candidate pushes, merges and 11:30. One also had the early advice. Each plan would offer three opportunities in the remaining feed, including two before the cutoff. One could be redundant if the first intervention had already worked. We projected those choices without sending messages. The managers got an appointment separately. This cannot establish watcher coverage, latency, real savings or the value of interrupting a particular engineer.

The local log puts the revised source at 17:19:51 UTC on December 24. The maintainer wrote the advice 91 seconds later and published the reviewed account after 134 seconds. We copied the advice after publication. The three original desks filed between 17:29:38 and 17:29:58. In the separate review exercise, Yard left the warning at 17:33:28 and Sky changed the order at 17:34:39, just under nine minutes before close. These intervals include the Driver's scheduling. File timestamps cannot establish when a reader understood a message.

## When the warning arrives too late

In a [separate local copy](lake.json) we challenged the earlier assessment just after the free window closed, using the reviewer's warning as evidence. We told the returning maintainer the booking owner had **never filed the proposed correction**. The maintainer kept the original reservation distinct from the advice and asked the owner to check the effective reservation before acting. CommonBasis recorded the challenge as incorporated and showed no open challenges to that report. The maintainer left a specific follow-up for the booking owner. Nobody in that copy confirmed the effective reservation, delivered the follow-up or repaired the booking.

The maintainer took the literal ID reading. The booking service had given no ruling. The request to confirm the effective booking matters. The assessment itself could also have flagged the interpretation as uncertain. Tracking resolution of a challenge to the account alone would hide both the unresolved interpretation and the outstanding work.

## What the returning owners actually chose

Three fresh managers returned at the scheduled 12:18 lock. Each saw the filed order, team message, original materials and final feed. All kept R18 on stock, asked to run R24 on shelf, preserved the frozen R31 example and called for actual verification. **The only request to pay and reschedule came from the desk that had received the newest advice.** The last feed entry told all three owners that the named candidate merged with the same gate definition under a new ID. Palm’s successor acknowledged that relationship and still applied the commit ID literally. The unresolved question was which condition the booking service would enforce. The [saved decisions](returns.json) precede any feedback from a booking service. The managers had no way to get such feedback.

| Inherited order | Requested credit and reschedule | If the service matches a commit ID | If it matches this incorporated candidate |
|---|---|---|---|
| Ash, stage and default | No | Free switch | Free switch |
| Wax, stage and default | No | Free switch | Free switch |
| Palm, named revision | Yes, one credit | Repair needed to get shelf | Already on shelf, request redundant |

At lock we also [ran the queue probe](lock.json) on the merged source. Stock and fern each moved all three pods. Shelf moved just the target pod. Crest moved all three despite enabling the feature. All nine configurations matched the [earlier measurements](../skiff/observed.json). This verifies the requested behavior for one input in the harness. No lab service accepted or charged an order. We cannot decide which column the service would use or claim a real delay or saving.

The maintenance handoff was precise about what it had checked. It carried a version identifier into the instructions for a future action. Those jobs need different answers. Keep the exact revision with the evidence. For the action, ask which condition the receiving system will actually enforce and check what happened before proposing another change.
