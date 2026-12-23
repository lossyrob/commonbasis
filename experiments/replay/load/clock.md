# Did the repair work in time?

[Earlier untimed exercise](shifts.md) · [Desk records](clock.jsonl) · [Checks](test_clock.py)

**Yes, on all three desks. All three successors also caught a later loss of access.** The extra maintenance pass found the two initial problems and recommended two copies, allowing a remap if dispatch required one. On every desk dispatch rejected the R29 copy and the lead then requested the indicated remap. The unaided lead found both within five seconds. In this small, directed exercise we saw no decision that required the additional advisory.

I would keep the check at the point of use. When the decision depends on being able to recover evidence, open it from the receiving environment. A dispatch receipt, an applied repair and an earlier successful read can all be accurate when the next reader still has to hold a job.

## The shift

Three operations leads had 240 real seconds apiece to prepare field shipments. The desk started each clock on opening. A fresh lead would decide what could ship. The same catalog listed six jobs. The change history identified three in field scope. Lift and Ring each needed five records. Scale initially needed four and shared one with Lift. That meant 13 distinct pins at opening, then 14 after a change. Each had to resolve from a field pack or retained bytes.

The leads could read the board, look up changes, try either pack, order a copy or a remap, and leave a handoff. The dispatcher attempted orders after 20 seconds. All three desks used the same packs, underlying history and dispatch service. The assignments named no failing records and gave no time for the amendment. What the leads saw on opening differed.

- **Ordinary** had the board, history and recovery commands.
- **Watch** also showed the four latest changes on each board read.
- **Advice** added a preparation pass with the [maintenance guide](../../../docs/maintenance-practice.md). The maintainer checked the 13 original pins at both locations. The opening board showed a pending note from Simplex naming R23 and R29, diagnosing both failures and recommending copies. The lead checked those two pins before ordering. Its 5.6 seconds includes verification of a supplied diagnosis. The preparatory work is outside that clock. The note did not change during the shift.

The field pack lacked the mapping for Lift's R23. Ring's R29 pointed at bytes that did not match. Copying fixed R23. All three leads saw dispatch reject the R29 copy and followed its direction to remap instead. At +90 seconds an owner amendment made R13 mandatory for Scale, though the catalog still omitted it. Its field mapping was absent. At +120 seconds the owner confirmed two other jobs stayed out of scope.

| Seconds after opening | Ordinary | Watch | Advice |
|---|---:|---:|---:|
| First two orders received | 4.9 | 9.5 | 5.6 |
| R23 applied and R29 rejected | 25.0 | 29.6 | 25.7 |
| R29 remap applied | 51.9 | 56.5 | 55.3 |
| R13 ordered | 96.6 | 95.6 | 126.3 |
| R13 applied | 116.7 | 115.6 | 146.5 |
| Last complete field check started before sweep | 208.2 | 205.0 | 223.6 |
| Handoff recorded | 236.3 | 227.1 | 228.6 |

The deadline left considerable room. To take effect by +240, the final order needed to arrive by about +220. All three arrived with at least 93 seconds to spare. This measures the response here and leaves performance under a tight deadline open.

At the sweep, all 14 pins resolved on every desk. No healthy or out-of-scope record was repaired. Six other broken mappings per desk remained outside the jobs' requirements. The watch and advice leads each read the board and checked the pins once more after handoff and sweep. No order or handoff changed. Each first lead used all 24 desk calls including those reads where applicable.

## A successful handoff can still expire

After the first shifts ended we introduced a **separate test**. We removed just R13's field mapping on all three desks. Neither the successful dispatch record nor the handoff changed. The origin route for repairs had expired at sweep. The source bytes still existed in the fixture.

Three fresh leads could read the records, check the packs and write a ship decision. All three checked the 14 pins again, released Lift and Ring in the simulation and held Scale alone. They found the missing mapping and the expired origin. Every handoff invited a check, so this says little about situations where no one suggested it. This exercise measured recorded decisions. No shipment actually took place.

Two details matter when reusing the messages. The advice handoff put the final check at +219 seconds, the time of a board read. The field probe started at +223.6. Its successor also asked for retained evidence. An exact R13 read from a restored field pack would suffice under the desk policy. The prior success and the later hold were both supported. The proposed remedy was too narrow.

## Effort and limits

| Measured work | Ordinary | Watch | Advice |
|---|---:|---:|---:|
| Desk calls, preparation / first shift / successor | 0 / 24 / 5 | 0 / 24 / 5 | 7 / 24 / 6 |
| Reply bytes across those desk calls | 17,842 | 23,286 | 23,333 |
| Simplex calls after seeding | 97 | 89 | 146 |
| CLI output bytes on those calls | 33,552 | 32,502 | 69,651 |

A desk call could test many pins. CLI counts include 28 service probes per desk, including a verification of the introduced loss. Each desk also required 26 seed calls. The advisory path used 28 CLI calls and 26,369 CLI output bytes during preparation, already in the table. Its guide was another 5,701 source bytes. Desk replies and CLI bytes overlap. We cannot attribute differences in timing or effort to an intervention from one run each.

The local [Simplex build](https://github.com/lossyrob/simplex/commit/ae59b9dd3a9addcd86990adb29b9560b581235b0) used SQLite. The CLI checked receipts with retained bytes or verified a file against its recorded digest through a local archive manifest. The shift, dispatcher, board, mapping changes and expiry were simulated. Order and effect times came from the desk and service. Cross-process elapsed time used the system clock. The preparation pass had no elapsed clock. An initial smoke test used process-relative timestamps on Python 3.9 and a wrong inbox key. We corrected both and checked dispatch on a separate desk before enrolling leads.

The seven participants used GPT-6.2 Sol medium. The maintainer had up to 12 desk calls, each successor 10. Messages were limited to 650 characters. The coordinator and independent log verifier inherited their session settings. Exact variants for inherited roles, participant model costs, tokens and operator minutes are unknown. This was a directed job in a small catalog and cannot establish [unprompted discovery](https://github.com/lossyrob/simplex/issues/84).

## Check the record

From the repository root, run `python3 -B -m unittest discover -s experiments/replay/load -p test_clock.py`. The first JSON line describes the common desk. Each lane header gives its orders, effects, sweep, late removal, CLI totals and successor offset. Each following array gives call start, arguments, end and reply byte count. A negative time means the clock had yet to start. The offline checks cover timing, routing, scope and probe coverage. Read the recorded messages to assess the decisions. The archive omits raw CLI replies and the live desk. It cannot rerun the agents or reconstruct elapsed preparation time.
