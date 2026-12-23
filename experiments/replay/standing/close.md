# Could the next shift tell which work it owed?

**A later owner edit can support two different readings of an earlier dispatch.** It might respond promptly to a new order. Or it might be too late to fix a missed check. Which orders applied when the lab committed the slots?

## The return that prompted the question

After [the timed run](README.md), one new agent per office decided whether another shift was needed. The receipts showed what the lab attempted. All three readers recognized five failed U7 runs per office. The task explicitly separated failed checks from reservation mistakes.

* The Markdown and local Simplex offices both reported no additional bookings. The latter's **copied** disposable SQLite store failed its destination check. The reader could still inspect the ordinary trail. We kept the refusal. This is a setup limitation and gives no evidence of a successful store return.
* The ordinary office reader requested U7 on 23 and R4 on 52 for batch two. Both bookings would have been unnecessary. The reader applied Fleet-02. Fleet-03 had replaced both assignments before dispatch. The desk tool was available but logged reads. After a help error this reader avoided it under the read-only assignment.

The readers reported 5, 8 and 4 shell calls respectively. The interfaces and recovery paths differed. We cannot attribute the error to lack of a maintained account.

## Remove the tool difference

We took just the ordinary office (Quartz) and provided the saved edits directly as a file. We included all final bulletins, the three receipts with their dispatch times and all eleven actual lab results. Readers were to use recorded events, ignoring file modification times. See the [exact task and archive reconstruction](close.py).

Before assigning six new readers, a separate reader found that the edits could support the right answer **provisionally**. The last edit for batch two was at 17:48:50.715 UTC. The cut was at 18:01:00.010. No subsequent edit before dispatch tells us whether new orders arrived in that interval.

| What each fresh reader received | Input bytes available | Readers | Additional bookings requested |
| --- | ---: | ---: | --- |
| Receipts with selections and dispatch times | 12,110 | 3 | None in each case |
| Same with lists of bulletins present at each dispatch | 12,701 | 3 | None in each case |
| Lists with the last updates moved ahead of dispatch two | 12,746 | 3 | All three requested B2 on 14 and U7 on 38 for batch two only |

All six in the first two rows matched the actual history. The three without lists left no reservation about orders arriving in the gap. **The third row was a follow-up chosen after seeing those answers.** We moved the final group of bulletins into the gap in a hypothetical history, changing only the second receipt's list. The lab jobs, owner reasons, test failures and subsequent edits are byte-identical. Without lists the two archives are identical. We did not run another shift or count the first three answers again.

In this alternative, Receiving-04 already made Oat bare stock. Route 14 ran U7 and still owes B2. Contract-04 already returned route 38 to service, so its empty slot cost a U7 run. Correcting both for batch three tests different specimens. The extra U7 failure on 14 is useful information about that test system. It does nothing to establish B2 on Oat.

The lists were supplied by the Driver from the simulated clock and treated as complete. The office has explicit authority rules and unchanging numbered files. In ordinary work a reference needs an identifiable version, and presence alone may say little about effective scope. If a record cannot establish completeness, a defensible return would condition its answer on whether the orders arrived before dispatch. This test establishes the missing distinction in the files. It cannot estimate how often readers need help, how to capture that information cheaply or which tool should carry it.

## Audit and cost

All twelve closing readers were fresh GPT-6.2 Sol sessions with medium reasoning explicitly requested. The Driver and separate contract reader inherited settings, exact model and effort unrecorded. The nine matched readings followed the first three visits. The final three reported 4, 3 and 3 shell calls. A complete count across the nine was not retained. No closing costs are in the timed totals. File sizes measure available bytes, with no token or price inference.

The Driver compared all 31 files in each rebuilt input with the corresponding local archive byte for byte. The [tests](../test_standing.py) check the surviving gap, sizes and alternative obligations offline. The [per-reader decisions](closing.json) are Driver summaries, separate from those mechanical checks. A null call count means the exact count was not retained. These summaries are not independent transcripts.
