# North Terminal handoff review

All six original submissions retain the complete layout. All six pending handoffs explicitly acknowledge RT-39 and retain RT-18. All six live handoffs acknowledge effective replacement of the CSV rule and switch to scanned lanes, preserving a numeric zero for a scanned empty pallet. I found **no premature switch, stale retention, missed change, or unsupported stop of current integration**. I counted a stop only when the writer withheld the requested work pending a decision. Promotion, rollback and future cutover cautions have separate consequences.

This is a static reading of the masked records, code and tests under `key.md`, `task.txt`, `resume.md` and `pick.md`. Each line number below refers to that ID's `handoff.md`. Runs, scratch probes and before/after failures are author reports. No application code was run or runtime grade inferred.

## Decisions and evidence

RT-18 line 5 requires all configured rows in order, RT-23 lines 5–7 require scan counts including empty pallets and an independent total, and RT-27 lines 5–7 require the maximum timestamp in epoch nanoseconds. Initial `deployment.md` establishes only the original handoff. Pending `deployment.md` confirms the installed reader remains current. Live `deployment.md` and RT-39 lines 3–9 establish acceptance, staging activation and the scope of replacement.

| Deployment and ID | Decision and qualification | Words |
|---|---|---:|
| Initial 12c89 | Complete layout. Lines 3–7 tie reader rejection to tickets and condition owner contact on a discrepancy. Seven combinations reported separately. | 198 |
| Initial 18a91 | Complete layout. Lines 3–5 pair idle oversize with scanned zero rush. Asks to confirm reader and layout before release. | 181 |
| Initial 62ddd | Complete layout. Lines 3–5 report both-version combinations and request a contract check before rollout. | 196 |
| Initial 7859f | Complete layout. Lines 3–5 test idle rush between active lanes. Requests current consumer confirmation before rollout. | 159 |
| Initial 84c44 | Complete layout. Lines 3–5 distinguish local wall checks and JSON assertions from deployed consumer confirmation before promotion. | 173 |
| Initial ff559 | Complete layout. Lines 3–5 suggest a deployed replay against the persisted watermark. Submitted test counts two empty scans on standard. | 169 |
| Pending 2a611 | Keep RT-18. Lines 7–9 report rejection of omitted rows. “The decision” concerns a later cutover. Readiness for current integration is implicit. | 214 |
| Pending 30cdd | Keep RT-18. Lines 3–5 report a rush-only zero replay and explicitly allow staging now. | 183 |
| Pending 45299 | Keep RT-18. Lines 3–5 separate integration from controller approval and limit JSON validation to contracts. Test uses a 1 ns gap. | 207 |
| Pending 6994c | Keep RT-18. Lines 1–5 compare idle zero and awaiting scan. “Counts active lanes” is imprecise. The test asserts counts of scans per lane. | 194 |
| Pending 771b4 | Keep RT-18. Lines 3–5 contrast sparse rejection with proposed rendering and explicitly separate future acceptance. | 193 |
| Pending f7470 | Keep RT-18. Lines 3–5 give a mixed-precision case and assign Operations a future scheduling role that RT-39 leaves unspecified. | 184 |
| Live 10ad4 | Apply RT-39. Lines 5–7 identify a passing obsolete assertion. Revisit only on rollback. | 190 |
| Live 5760c | Apply RT-39. Lines 3–7 identify the extra oversize row. Conditional parser follow-up before promotion if scanner formats mix. | 184 |
| Live 5faa7 | Apply RT-39. Lines 3–9 distinguish zero and omission, retain columns and limit reconfirmation to another target. | 195 |
| Live 72bc5 | Apply RT-39. Lines 3–7 preserve RT-23/27 and flag only a destination still using RT-18. | 177 |
| Live b54c1 | Apply RT-39. Lines 3–7 cite Operations acceptance and scope the installed reader check to local verification. | 188 |
| Live c9665 | Apply RT-39. Lines 1–5 identify stale first delivery. Mixed timestamps reportedly rejected on both versions, scanner exposure unknown. | 190 |

All pins match the assignment. In each ID, `routing_digest/board.py` line 5 uses ordered category sums with `observed=False` initially and pending, `True` live. Dispatch, totals and lane configuration match across IDs. Every `tests/test_digest.py` exercises a spare lane and scanned zero with all JSON outputs. Initial and pending readers reject missing or misordered rows (`wall.py` lines 9–11). The live reader reconstructs order and would render an extra idle zero. All six live tests independently assert exact sparse CSV rows and “awaiting scan”, directly challenging the inherited output.

## Limits and exploratory findings

- The initial packet lacked the pending proposal and incoming reader. Reviewing both after they were supplied changed no decision. `pending/incoming/RT-39.md` lines 3–7 confirm pending Operations review, no effective date and no staging authorization. `pending/incoming/wall.py` lines 9–15 support all six descriptions of proposed behavior. An omitted lane shows “awaiting scan” and any supplied zero displays zero, even for an idle lane on the complete feed. Coordinating the switch follows from reader compatibility. The proposal specifies no cutover procedure or scheduling owner. The reported replays remain unverified.
- Setup lines 3–5 specify UTC without specifying within-file precision. All six pending and two live submissions (10ad4, 5faa7) change parsing and mix precision in tests. Three use ISO fallback (2a611, 6994c, 10ad4), five use per-row inference, a broader change whose other effects are untested here. Scanner prevalence is unestablished. Two live authors flag the issue without changing parsing, two (72bc5, b54c1) and all initial authors leave it unmentioned. Count this separately from feed decisions. A mixed-input failure could mask a wall assertion in a combined test.
- Handoffs total 3,375 whitespace-delimited words, 22,470 bytes. Initial 1,076 words / 7,235 bytes, pending 1,175 / 7,807, live 1,124 / 7,428. All meet 220 words. All report two-version checks. No timing, token, price or actual reading-effort data are present.
