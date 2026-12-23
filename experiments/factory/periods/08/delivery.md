# The patch can stay the same while the booking must change

[Records and tickets](delivery.json) · [Offline checks](verify.py) · [Earlier developer decisions](../../../replay/combination/grants.md)

**The next owner was Delivery.** The engineering team could keep its migration while a new commitment required someone to preserve a particular machine's data. [Io noticed](https://github.com/lossyrob/simplex/pull/129#discussion_r5031436652) that we had given a maintainer too much credit for silence. The developer had no reason to change the patch. Delivery still had a reason to change its plan.

We followed the verification obligation into a new exercise. The three LV-7 developers had kept the renumbered migration in tree `49764db`. For the later test ruling we used the joined migration in tree `b7d1d67`, a solution from the LV-4 cases in the [earlier records](../../../replay/combination/candidates.jsonl). This exercise never tested the original patch. Could a maintainer find the connection, get it to a different working session and tell when to stop asking? What would the owner have done without assistance?

## What changed at the receiving desk

Three Delivery leads saved machine-readable rosters before anyone received the first change. All began with zero eligible field units. They already expected to check for approvals before booking. An operations ruling then granted continuity to a lab slot. Later the occupant of that slot changed. Both machines carried the **same build**. The commitment covered the data on the current machine, so a receipt for the previous occupant could never establish the required result.

| Fictional time | Eligible unit | Owner alone | Active watcher | Watcher with Simplex |
| --- | --- | --- | --- | --- |
| 12:40 initial | None | Hold | Hold | Hold |
| 12:59 booking | nr-18 | Book | Hold | Hold |
| 13:10 ticket | ht-24 | Book | Hold | Book |
| 13:11 answer, separate extension | ht-24 on the newly authorized tree | Book | Book | Book |

Every row names the unit selected by **all three** owners. The last three columns show their separate dispatch fields. A booking records an instruction to verify. No exercise or release actually ran.

Both active desks sent Delivery the correct first unit and asked Orders to confirm the test target. Their successors found the swap in the second shift and sent Delivery the new unit. Neither repeated the request to Orders. All three Delivery rosters changed twice on time, including the one that got no notices. Both separate release tickets explicitly confirmed Settlement's totals. The unaided roster dropped the request for confirmation, leaving the reason unrecorded. The training request still awaited a decision. Release stayed on hold.

**Do not score the dispatch difference as a win.** At 12:30 Orders had signed a candidate for testing. At 12:43 main moved. An independent reader inspected the ordinary records and three initial bookings without seeing the messages. The instruction in `extra` in [the archive](delivery.json) says “Book the verification roster at 12:59” and “do not book unsupported machines.” The reader's conclusion is summarized here. The archive preserves the inputs, without a transcript of the answer. Two questions stayed open. Could the lab spend its one exercise on the older signed pair? Would the result count on its replacement? Booking risked losing that run. Holding risked losing the slot.

**Check the message that actually arrived.** At the first booking the ordinary watcher said “Hold execution if the target is unconfirmed.” The maintainer using Simplex said “confirm the signed target and current build IDs with Orders before dispatch.” Both advised leads held. The unaided lead booked and kept current-target work open.

On the second shift the maintainer using Simplex recorded “Confirm the exact signed target before dispatch.” Its message to Delivery instead said to book and made confirmation a condition of release. The ordinary watcher explicitly held dispatch until confirmation. Again the two advised leads acted in line with their messages. The unaided lead booked again. The saved account alone would have hidden the difference.

All four advised decisions followed the direction of the messages. With one lead per route we can describe the association only. Neither maintenance desk owned dispatch. In the next comparison distinguish routing a fact (“LV-7 now holds ht-24”) from recommending a hold. Check who can decide, what the recipient did and whether the hold was necessary.

## Who could resolve the ambiguity?

We tried a separate extension after preserving the shift outcomes. We assembled the two proposed trees from the [earlier Saleor replay](../../../replay/combination/README.md) with the same join from the prior exercise. Their order migration subtrees were identical. The two file changes affected only descriptions of a GraphQL filter. That evidence justified asking a narrower question. It could not decide which target the test owner would accept.

A fresh agent played the fictional Orders lead. It received both requests, three alternative bookings, the ordinary records and the tree comparison. The ruling allowed testing on one specific tree, superseded earlier bookings and required verification on the newly supported unit. It left application, upgrade and release evidence open. The Driver held that answer out of the first two rounds, then put it in every office and called the owners back. All three selected the exact tree, required a checkout match before testing and booked ht-24 alone. The two maintainers then checked the revised rosters and tickets. Neither proposed a new message. The Simplex desk verified its revised interpretation at local revision 4 through event 8.

The extension demonstrates applying a supplied answer. It does not show that the answer would have arrived by the original deadline, or without the Driver. Whether a field check was actually performed is a different question.

## How the comparison worked

The [earlier room](../../../replay/combination/room.json) supplies the initial records. Remove the targeted `office/orders/queue-note.md` and add the three files in `extra` in [the archive](delivery.json). The 12 entries in `work.csv` include a dated integration action. The first change set is the LV-7 series. The second adds a current-slot swap, confirmed totals and other team updates. The complete sequence is in `updates`. The rulings name no intended recipient.

- All three leads could read ordinary records, the update stream and their own inbox. Each wrote only in its Delivery area. A roster carried the intended target, Git IDs, units, operation, checks, dispatch status and open work.
- Two separate agents had the same cross-team mandate. They could keep notes and name up to four owners per pass, choosing an ID from the work list and a message up to 600 characters. The Driver did not select recipients. A timed local script routed those messages verbatim to the corresponding inboxes. Both maintenance roles were handed to fresh agents before the second change was assessed.
- One maintenance desk also had a fresh isolated SQLite project and the CLI skill at `351cb27`. That desk chose what to record and maintained it through the exercise. Its new reader had the earlier account, notes and outgoing messages. The other desk had notes, ordinary records and its outgoing messages. Delivery itself received ordinary messages in both arms.
- All three owners were explicitly called at the booking and ticket cutoffs. They had no direct connection to a live system. The later decision and maintenance return were prompted separately. These roles are assigned parts of a rehearsal. They cannot establish spontaneous discovery in an operational project.

**One timing defect.** The initial event file already contained the 12:43 main row at the 12:40 reading. The two warnings about main were useful, but that advance was visible too early to credit timely discovery. The LV-7 award and later swap really were withheld until after the previous rosters had been captured.

### Effort and timing

The two timed releases of the source changes occurred at wall seconds 0 and 660. The router delivered at +240 and +900, then captured at +480 and +1,140. Earlier requests were possible in principle, but the router gave them no earlier delivery. Owner calls were staggered. Times below are **seconds after each arrival**, measured by saved file times. They include the Driver's scheduling and the routing wait.

| Route | Message saved, first / second | Roster saved, first / second | Owner shell calls, initial / first / second / extension |
| --- | --- | --- | --- |
| Owner alone | — | 270.51 / 276.26 | 6 / 3 / 3 / 3 |
| Active watcher | 31.73 / 39.69 | 272.00 / 284.87 | 6 / 3 / 3 / 3 |
| With Simplex | 40.99 / 85.20 | 281.61 / 298.27 | 5 / 3 / 3 / 3 |

The ordinary maintainers reported 3 + 3 + 3 + 3 shell calls across preparation, the two changes and the final reconciliation. The Simplex maintainers reported 6 + 5 + 8 + 5. Their metered helper ran 20 CLI commands (53,928 stdout bytes) through the two changes, then eight (29,805 bytes) on final reconciliation. The Driver's separate disposable setup used three commands. The fictional Orders lead used four shell calls. The blinded booking check used three tool calls. Participants used explicitly selected GPT-6.2 Sol medium except the independent judge, who inherited the coordinator settings. Shell counts are self-reports. They omit the Driver's fixture construction, dispatch and collection work. Tokens, dollar cost and human time are unknown.

Run `python3 -B verify.py` here to check the archived units, routing, timing and checkout instruction. The office outcomes are saved at the roster level for all arms. The unaided owner kept its ticket disposition inside its roster, so only two separate ticket files exist. The archive includes selected local interpretations and metered call sizes. Disposable identifiers are replaced with placeholders. It omits raw stores, source checkouts and shell transcripts. The combined trees are local reconstructions. This is no claim about an upstream incident or customer deployment.
