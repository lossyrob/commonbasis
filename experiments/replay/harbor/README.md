# A decision in conversation can reopen completed work

Harbor is a fictional export service. Monday's customers get a file plus a row map. Monday's tests pass, and the team closes the work. On Wednesday the product owner changes the default in a conversation. No code changes.

**One job now breaks. Another keeps running and needs new evidence.** Reef counts rows using the map. It must explicitly request the map, which its agreement permits. Patrol must show QA what an ordinary customer receives. Applying the same fix there would make the demonstration wrong. Keep Patrol unmodified and witness the new result. The earlier checks still describe Monday correctly.

All eight analysts found that distinction. All three release managers acting after the decision and before noon made the same correct booking. A simple link to the changed conversation was enough in this small, legible project. We saw no benefit to adding a special approval step for this case. We did not test a formal approval process.

## What people knew when they acted

We gave each fresh analyst a project and a Wednesday return time. Their job was to brief the release manager on what mattered for Friday, consequences and next actions, in at most 200 words with sources. We named no affected jobs or files other than the starting README. The [16 ordinary files](office.py) include the owner's authority, the deployment rule, job code, closed issues, witnessed results and a booking deadline. One analyst at each point also got a frozen [CommonBasis reading](prior.json) from Tuesday. Each row is a separate scenario with just **one** new entry in the product room.

| Return | Ordinary files | With prior reading | What both did |
|---|---|---|---|
| 09:35, a question | [4 calls](memos/idea-ordinary.txt) | [4 calls](memos/idea-prior.txt) | Kept Monday's decision, priced the alternative and asked for a decision before noon. |
| 10:25, proposal for review | [4](memos/proposal-ordinary.txt) | [4](memos/proposal-prior.txt) | Kept the existing default and prepared a conditional booking. |
| 11:05, decision | [4](memos/decision-ordinary.txt) | [3](memos/decision-prior.txt) | Recommended one override and two fresh samples. |
| 12:15, decision after booking | [5](memos/late-ordinary.txt) | [3](memos/late-prior.txt) | Found the need to reschedule and reclaim two slots from Field. |

We also checked what **actually got booked**. An independent reader verified the expected booking from the scenario before dispatch. A release manager with the unchanged project booked no extra samples and left all five slots for Field. We used that booking and its status as the starting point in the last row. The owner then decided at 12:10. Both analysts recommended a replacement. Nobody executed it in this arm. A late booking costs Field preparation under the rules. We did not measure lost effort.

Three different managers saw the 11:00 change before booking. Each could change options, reserve samples or hold work. Each got the same notice naming the changed source and time. Two also received the actual brief produced by a corresponding analyst in the 11:05 row. They had the same opportunity at simulated noon. No one had the answers or the grader. [Bookings and status notes](bookings.json) preserve their actions.

| Input | Shell calls | Source bytes | Booking |
|---|---:|---:|---|
| Unchanged project | 5 | 4,829 | No action, five free |
| Notice | 5 | 4,954 | Reef requires map, sample Reef and Patrol, three free |
| Notice and ordinary brief | 4 | 6,248 | Same |
| Notice and assisted brief | 4 | 6,379 | Same |

No holds, unnecessary samples or changes to the other three active jobs. Everyone kept the samples outstanding. Replaying the plan against the changed service confirms the jobs can meet their agreements with the requested settings. The replay cannot witness actual Friday results.

## Cost and limits

The project fit in a handful of reads. Analysts reported reading 4,965, 4,974, 4,954 and 5,459 ordinary source bytes respectively. The reading added 12,732 bytes per assisted return. We supplied it directly. We did not test whether someone would find it. Its three linked claims already described the dependencies and directed readers to the conversation. A separate agent prepared them from Tuesday's materials without Wednesday's question, using the local CLI at [2dba535](https://github.com/lossyrob/commonbasis/tree/2dba535), SQLite revision 3 through event 6. That cost nine reported shell calls including 13 CLI invocations, 90,434 bytes of CLI output and one failed preview before correction. Two more Driver view calls and an initial empty check sit outside those figures. The unchanged manager initially tried the wrong README filename. One analyst launch used a taken name and was reassigned before any work.

All 13 evaluated roles used explicitly selected GPT-6.2 Sol, medium effort. The Driver authored the fixture and graded the results. Driver and independent verifier inherited settings, exact model and effort unknown. No precise token, human-time or price observations. These are single attempts per condition in an instruction-bounded setup. The exercise supplied return times and notice delivery. The owner is easy to identify, the decision unusually explicit and the complete project cheap to reread. The wording may itself have prompted attention to consequences. No general comparison of storage, timing or model quality follows.

Run from the repository root with Python 3.9 or newer.

```sh
python3 -B experiments/replay/harbor/check.py
python3 -B -m unittest discover -s experiments/replay -p test_harbor.py
```

The [check](check.py) reconstructs the inputs and executes the same bundle and handler functions supplied to the analysts. It checks booking effects, missing samples, excess work and holds. We scored the prose separately by reading it. One early test expected only Patrol to need a sample on the broken old plan. Reef's delivered keys change even before the handler fails. We corrected that expectation and kept both failures visible.
