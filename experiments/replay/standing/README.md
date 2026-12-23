# What if the old plan runs unless an owner changes it?

**Seven owner visits followed mail. We scheduled an eighth. Together they replaced twelve visits.** The extra visit mattered. It corrected one reservation before outdated mail arrived. All four desks participated in each group. Each targeted office also needed five maintenance visits, including setup and a delivery check.

| Method | Owner visits | Maintainer visits | Owner shell calls | Maintainer shell calls |
| --- | ---: | ---: | ---: | ---: |
| Check every owner | 12 | 0 | 55 | 0 |
| Targeted, Markdown | 8 | 5 | 33 | 22 |
| Targeted, local Simplex | 8 | 5 | 40 | 28 |

The direct and Markdown groups each reported 55 shell calls. The local Simplex group reported 68. The 22 and 15 fewer owner calls in the targeted groups came with 22 and 28 maintainer calls respectively. These are agent visits and self-reported shell calls. One shell call can include several commands. We cannot convert them into model cost or human minutes. Under either targeting method, spending five maintainer visits to save four owner visits might make sense when an owner's attention costs more. This office gives no evidence of a unique benefit from a store.

## What the messages changed

In each targeted group, five delivered messages reached reservations that still needed work. The correct owner edited the plan after each one. Two other messages interrupted owners whose plans were already correct. Both were stale instructions when delivered. The owners kept the right choices. The seventh send, to Opal, failed. The eighth was the successful retry on the later receipt visit. We can verify the sequence. The simulation determined who returned to work, so we cannot infer that those people would have missed the change on a real project.

**The useful distinction is between a promise to send and the receiving plan.** Both maintainers saw the failed delivery and the unchanged reservation. They each tried again once, without repeating the request that had succeeded. One group had a written handoff. One had a local Simplex account and pending notes. Both also had access to the same transport history and current board. Neither discovered the need to run the receipt check on its own.

## What the lab actually ran

Each group made all 12 scheduling decisions correctly **with the visits provided**. Five of the six needed changes in each targeted group followed mail. The Driver's ordinary visit supplied the sixth, Bay's correction on 52. Neither maintainer returned between the last update at 17:48 and dispatch at 18:01. Without the supplied visit Bay would have had U7 saved, an instruction to use R4 and a requirement for B2. We did not observe that choice in this run.

The twelve direct visits changed six reservations. Seven visits after mail changed five per targeted group. All four stale messages across the two groups were opened. The owners cited Fleet-03 and kept their already correct selections. That tells us little about the effect on a plan that still needed work.

Three groups × three batches × four routes gave 36 decisions, including three deliberate stand-downs. The [archived results](runs.jsonl) cover all 33 jobs dispatched. We ran the [historical checkout procedure](../first-use/recurrence.py) with two workers on macOS and Git 2.40.1. We kept automatic CRLF conversion on for a fresh installation (B2) and upgrades from two different proposals to the same destination (U7 and R4).

* All 15 U7 runs exposed the same three test failures. All nine R4 runs and all nine B2 runs passed. This is repeated execution on three fixed histories. It says little about the frequency of failures across real projects.
* Keeping the initial selections frozen would have left six of 12 decisions correct. Allowing only the ordinary Bay update would have left eight correct. Both calculations miss four required runs of the failing path. These are replays of saved choices. No unattended group of agents was observed.

### Time and attention

We set the clock to start the first batch at 17:29 UTC on December 23, 2026. The final signed updates for the next two batches arrived at 17:48 and 18:03. The three dispatch deadlines were 17:39, 18:01 and 18:15. Actual execution then took about 113, 70 and 97 seconds respectively from first job start to last completion.

| Wall seconds from final bulletin until the plan was correct and stayed correct | First | Second | Third |
| --- | ---: | ---: | ---: |
| Every owner | 64.7 | 44.5 | 63.4 |
| Targeted, Markdown | 287.0 | 283.6 | 559.1 |
| Targeted, local Simplex | 282.5 | 267.4 | 564.3 |

**These times measure the schedule we imposed.** Ordinary visits could start immediately. Outgoing mail waited for scheduled release. We released mail at 17:33, 17:52, 18:07 and 18:12. The last delivery gave Opal three minutes to act. We intentionally held second-batch mail until after Bay's own visit and dropped the initial third-batch mail to Opal in both targeted groups. This tests the consequence of a delay and a loss. The timings cannot rank tool speed.

## How the office worked

Four reservations repeated automatically until the responsible desk changed one. Each slot covered a new specimen. An active route needed a check even if the last one failed. A signed contract established service, Fleet assigned lots and Receiving certified the installation on each lot. The registry controlled who owned the reservation. A support contact could be someone else. A separate reader derived the correct plan from five [snapshots](station.py) and confirmed the change to Pine before the timed run.

| Group | Who revisited the schedule? |
| --- | --- |
| Quartz | Every owner before every deadline, using ordinary signed files. |
| Cobalt | A maintainer using those files and a Markdown handoff. Owners returned for delivered mail plus one ordinary Bay visit. |
| Indigo | Same visits, using a disposable local Simplex project for the maintainer's handoff. Owners used ordinary records and the same mail tool. |

The Driver launched a fresh agent for each visit using explicit GPT-6.2 Sol at medium effort. The Driver and contract reader inherited settings with exact model and effort unrecorded. Each targeted group had a setup visit and three visits on changing sources. We also scheduled a return to check receipts after the third send. Owners could leave a correct reservation alone or save it again. An owner called for mail had to open that mail. No instruction said which reservation to change. We recorded opens. They show the tool returned the message. We cannot tell which argument persuaded the owner.

### The second batch, in order

1. The registry swapped the owners of routes 14 and 23. Two changes of lot and a stand-down made the saved tests on 23, 52 and 38 wrong. Both maintainers independently contacted the three right desks, including the new owner on 23.
2. While the messages waited, a signed bulletin restored the original requirement on 23 and moved 52 to a different lot. A scheduled visit by Bay in each targeted group picked B2 for 52 before mail arrived. We supplied this visit to distinguish an already corrected plan from one that happened to become correct again.
3. At delivery the messages for 23 and 52 recommended the wrong tests. The message for 38 still applied. Both groups kept R4 on 23 and B2 on 52, and stood down 38. All owner visits in this batch were new sessions. The saved plan connects Bay's two visits. In Cobalt, Bay described the Oak request as a draft. Requests-01 was a draft, but Fleet-02 had also assigned Oak before Fleet-03 took precedence. The correct selection does not certify the entire explanation.

This is a real clock in a synthetic office. Timing includes the coordinator's scheduling and agent availability. The delays and losses were imposed. A scheduled process exposed the records, released mail and dispatched saved reservations at each deadline. It did not identify owners or compose messages. The Driver called owners back from the delivery log. An outage at one desk was chosen before any messages were sent. None of this establishes unattended discovery in a live project.

## What a check immediately before contact could do

An independent direction reviewer suggested replaying the state **at mail release**. The [comparison](shadow.py) reads each original send, looks at changes since it was composed, and reconstructs what was already saved at release. It treats the latest plan and the latest signed authority as separate inputs.

* If any signed bulletin changed in transit, remove instructions and ask the recipient to check. In each group this would have neutralized both wrong instructions and one that was still right. The same three desks would have been interrupted.
* Map service, lot, image and current owner, then compare each required action with the saved plan. That would have left only one second-batch recipient, Opal, in each group. We manually encoded those relationships from five snapshots. No measured savings include maintaining that map in a changing project.
* Neither rule settles failed delivery. Immediately after the third batch's initial release, route 38 was still wrong in both groups. Rechecking delivery and the receiving plan left just that route for retry.

These are comparisons on the actual history. We did not run operators under either proposed rule. A fallback when interpretation is expensive is to send a dated question and let the owner inspect the current source. Test that on a real decision before adopting it.

## What survived the handoff

[The next shift](close.md) asked a different question. Given the completed lab work, do we owe any replacement checks? Two histories support identical edits and results but different answers. Three readers given the changed bulletin list found both missing checks in the alternative history.

## Inspect the run

[Office sources](station.py) · [Desk operations](desk.py) · [Activity](activity.jsonl) · [Lab results](runs.jsonl) · [Shell calls](calls.json) · [Local Simplex calls](client.jsonl)

From the repository root run:

```sh
python3 -B -m unittest discover -s experiments/replay -p test_standing.py
cd experiments/replay
python3 -B -m standing.measure
python3 -B -m standing.shadow
```

The checks use the offline archive. They do not run participants or derive the answer from prose. Times are wall seconds from the first update. Each `mail` entry joins its original `send` by group and message ID. Its stage is the delivery stage. A save can confirm an unchanged choice. In `calls.json` numbers are maintainer calls and nested groups are owner calls. The extra ordinary visit in the second batch is `own2`. In `client.jsonl` we recorded the command name, exit and stdout byte count, excluding a coordinator destination check before setup. One preview failed and was retried during setup. The 37 agent wrapper calls returned 80,380 stdout bytes in total. Neither stdout bytes nor source size measures tokens read. Some commands were grouped. Both targeted setups had ordinary source access.
