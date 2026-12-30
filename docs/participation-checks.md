# Checking a contribution and a decision

Use [one host channel](participation.md) for an authorized participant. Use [the evidence declaration](support.md#which-two-accounts-can-support-one-citation) to check a citation, and a [separate owner grant](application.md) to apply a review. Each can be exercised independently. These controlled cases use synthetic histories, temporary directories and, with `--postgres`, disposable TLS PostgreSQL. They exercise the software. Establishing that someone actually saved a step requires a separate investigation.

## Reproduce

Build a debug client with `cargo build --locked`. In a clean checkout of `bad8cd6b` build the same way and make the earlier packed host with `python3 -B -c 'from pathlib import Path; import basis; basis.pack(Path("/path/to/earlier.pyz"))'`. Set `BASE` to that checkout, `PACK` to the archive, and `OLD` to the client built at `ee3e7e76`. Use trusted archives and an isolated host. Run each command again with `--postgres`. Keep any receiving case separate.

```sh
CLIENT=target/debug/commonbasis
python3 -B tests/participate_case.py "$CLIENT" --scale --older-client "$OLD"
python3 -B tests/owner_cases.py "$CLIENT" --old "$OLD" --baseline "$PACK"
python3 -B tests/crossing.py "$CLIENT" --standalone
python3 -B tests/crossing.py "$CLIENT"
python3 -B tests/account_cost.py "$CLIENT"
python3 -B tests/owner_cost.py "$BASE/target/debug/commonbasis" --checkout "$BASE"
python3 -B tests/owner_cost.py "$BASE/target/debug/commonbasis"
```

- The [participant exercise](../tests/participate_case.py) checks discovery over 100,000 unrelated events, preview, fork, interruptions either side of dispatch, dropped reply, conflicting receipt, approval and current use. Reject guesses about an ambiguous append. Check the original event. A later matching phrase is insufficient.
- The [restored waiver](../tests/owner_cases.py) checks approval at event 11, an additional isolation account at 12, another fork at 15 and an unrelated note at 16. It reads the restored history from independently empty views before and after catalog rebuild. Inspect original events for membership. Replay the unkeyed question separately. For comparison use the event key from the first save on both versions. Zero selected rows alone cannot support an answer or establish that a ruling still applies.
- [Two archive exercises](../tests/crossing.py) test the same cross of evidence and rules with the earlier writing path and with the participant. Read the named citation and surviving goal separately. After each arrival, inspect which conditions failed and what was withheld. A rule can change without a new event. An additional PostgreSQL login exercises read-only access. A second SQLite home does not establish a new OS principal.

## What the counters measure

The [owner exercise](../tests/owner_cost.py) uses one native executable and switches Python checkouts. Compare cold draft, log, simulated response, simulated effect and quiet return. Both versions retain the catalog gap and recheck on the two simulated reports. A quiet return suppresses another delivery. Check the named application on the draft, log and repeat.

| Work on each store | Earlier native calls | Current native calls |
| --- | ---: | ---: |
| Named application | 19 + 24 + 10 + 10 + 20 = 83 | 14 + 18 + 9 + 9 + 16 = 66 |
| Catalog only | 12 + 16 + 10 + 10 + 12 = 60 | 11 + 14 + 9 + 9 + 12 = 55 |
| Named including fixture setup and host reads | 134 | 117 |
| Named including a stale preview and redo | 144 | 127 |

On the five named calls, measured native bytes fell from 495,546 to 365,460 on SQLite and 496,946 to 366,510 on PostgreSQL. Tool input stayed at 2,301 bytes and output at 23,618 and 23,633 bytes respectively. Host counters for catalog rows loaded went from 192 to 135 and scanned from 297 to 201. These counters do not measure physical database work. The first import, projection checks, current authority, approval inventory and intervening history still cost work. The driver reports per-call times, projection work and policy, journal and private file sizes. Totals depend on which setup reads are metered.

The [account exercise](../tests/account_cost.py) holds matches fixed as the unrelated population grows from 1,000 through 10,000 to 100,000. One run on each store took 5, 23 and 203 native calls for the cold imports. At 100,000 the private files reached 74,989,568 bytes. The first focused reply took 2,694 bytes. A quiet refresh took four calls and returned 26,143 bytes including all four comparison cells. The subsequent correction after 500 unrelated arrivals took five calls, and the rule change alone took four. Repeated comparison detail is a real cost. A specialist can summarize the answer for the caller. Count the full tool traffic when pricing the investigation.

Recording a defensible origin, maintaining the grant and reviewing a disputed reading still require judgment. These figures establish neither total savings nor discovery of undisclosed reliance, timely intervention, or adoption outside the exercise.
