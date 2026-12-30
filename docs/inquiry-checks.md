# Check what a selective investigation costs

This workload asks whether a newly reported isolation issue bears on a west recovery attempt. An unchanged project gives no matches. In the changed project the only matching objection is the last event of the second page. The fixture also withholds page two, verifies that the earlier pin still holds and retries. Keep [the premises and population](support.md) fixed. The [driver](../tests/inquiry_cost.py) measures each successful fresh request separately from initial import, interruption and optional event inspection.

Use trusted standalone binaries, a SQLite shell with scan statistics, and Docker for disposable PostgreSQL. The recovery exercise takes a separate earlier schema 4 executable. From the checkout run

```sh
python3 -B tests/inquiry_cost.py "$client" --small
python3 -B tests/inquiry_cost.py "$client" --small --postgres
python3 -B tests/inquiry_cost.py "$client"
python3 -B tests/inquiry_cost.py "$client" --postgres
python3 -B tests/inquiry_restore.py "$older" "$client"
python3 -B tests/inquiry_restore.py "$older" "$client" --postgres
```

## Fixed cases

The first PostgreSQL range plan visited 1,501 receipts to return 500. The revised feed requests individual event numbers within the same bounded interval. On SQLite the existing range seeks remain. Both stores still validate the revision and boundaries, and preserve one cursor per page.

The following are local observations with debug clients, Python 3.9 and loopback TLS PostgreSQL 16. Each pair lists **quiet / 501 new events**. The driver enforces a separate 2× ceiling against the 1,000-event case for each store, tail and work counter. A zero denominator requires zero. Elapsed times are single observations and can vary.

| Unrelated receipts | SQLite native output bytes | PostgreSQL native output bytes | SQLite ms | PostgreSQL ms |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 392 / 202702 | 402 / 202717 | 151 / 198 | 877 / 919 |
| 10,000 | 398 / 203215 | 408 / 203230 | 133 / 182 | 716 / 967 |
| 100,000 | 404 / 203728 | 414 / 203743 | 140 / 197 | 720 / 965 |

All six history and store combinations gave the following counts.

| Counter | Quiet | 501 new |
| --- | ---: | ---: |
| Native calls including initial and final account checks | 3 | 4 |
| Changes pages | 1 | 2 |
| Native application rows in instrumented probes | 16 | 525 |
| Event bodies decoded | 0 | 501 |
| Logical projection changes, including cutoff metadata | 0 | 1525 |
| Refresh VM callbacks | 8 | 43528 |
| Other host VM callbacks, including proof and validation | 2103 | 2218 |
| Worker VM callbacks | 1057 | 1063 |
| Proof candidates, including each binding evaluated | 45 | 50 |

The driver repeats the corresponding application-table SQL with the same interval and data using SQLite shell scan statistics or PostgreSQL EXPLAIN ANALYZE. It counts rows including repeated lookups and residual filters. These are instrumented repeats. They do not trace the client's connection, count system catalogs or measure storage pages. The native byte counter measures response bodies on the host pipe. The complete specialist answer, including proof trees, occupied 45,697–46,780 bytes. The parent needs only the decisive evidence and conclusion.

Initial import took 0.24 / 1.08 / 11.63 seconds on SQLite and 0.97 / 5.25 / 48.71 seconds on PostgreSQL. The view occupied 1,019,904 / 7,630,848 / 74,940,416 bytes. A decoder rebuild can pay this cost again. These measurements say little about broad searches, large attachments, publication-heavy histories or a remote link. They cannot establish overall savings.

After each measured 501-event read, the driver separately checks that the catalog reader can verify the same interval through the second page. It still needs a usable catalog and sufficient search bounds for an actual decision.

## Mixed clients and recovery

The [recovery driver](../tests/inquiry_restore.py) uses an earlier writer both before and after the changed reader records a decision. The read covers the source history, the support result and the delivery, response and effect through closure. It compares each event with the earlier reader's changes feed before and after native index rebuild. Then it restores a post-use copy with a different destination, a new generation and no private cache. The original home is moved away and PostgreSQL connections to the source database are disabled. It repeats the comparisons against the earlier history on the copy before and after rebuilding its catalog. This controlled check covers the selected pair and nine-event case. It cannot establish that an owner actually took the recorded action.

The [maintainer's applicability check](https://github.com/lossyrob/commonbasis/discussions/226#discussioncomment-20915273) identified two missing controls. A separate tenth event now comes from the older writer on the restored copy after the first nine are indexed. It disputes the second monitor. At the fixed pin through ten, the native catalog should scan one later event before rebuild and zero afterward. Start the private view empty both times. Compare the full history against the earlier client and verify the exact new receipt and passage, the absence of gaps and the support result. Withholding both isolation routes leaves the policy display supported and the retirement goal without a recorded route. Keep this result separate from backup recovery. The earlier [exchange repeat](exchange.md#check-the-original-comparison-before-relying-on-a-restore) still covers its original scope.
