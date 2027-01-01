# What does a repeated investigation still cost?

On the [packed account exercise](../tests/decision_case.py) the first work comparison decoded all 523 retained events. Repeating the same comparison from the same earlier journal in two new processes decoded **zero** each time. Each repeat still verified all 523 events, checked 45,947 bytes of saved material, parsed a 2,749-byte interpretation, checked the boundary event separately and made seven native calls. The original lookup had already cost 43,198 bytes to save. The two repeats and a [forced reconstruction](account-reuse.md) are controls outside the 52 requests below.

## Reproduce the main comparison

The 52-request measurements below describe the earlier workload. The [current exercise](../tests/decision_case.py) also checks whether a renamed input affects another action. It opens the amendment and repeats the offer and saved return with its assessed scope. These three additional requests appear separately and count toward the current totals. The earlier replies changed too. Compare runs using the same exercise and display.

Use a trusted native build. The scripts create disposable projects and private views. Run each command again with `--postgres` for TLS PostgreSQL through Docker.

```sh
CLIENT=target/debug/commonbasis
python3 -B tests/decision_case.py "$CLIENT"
python3 -B tests/decision_case.py "$CLIENT" --clean
python3 -B tests/design_scan_case.py "$CLIENT" --all-pages
```

The clean control rebuilds from checked events without loading or saving derived rows. For the cost of the previous reader, keep a separate checkout of [6ab0a5aa](https://github.com/lossyrob/commonbasis/tree/6ab0a5aa0fed696924067e36364ebdb001827092) with the original exercise. Hold the client and that exercise fixed across the two packs. In separate worktrees test the same reuse change before and after [planning support](https://github.com/lossyrob/commonbasis/pull/248). Compare each pack to its own base. The planning case has its own workload.

## 52 requests on each store

These are observations on the original exercise using the same native release build for each pair. Only 39 responses included history counters. An absent report leaves the work unmeasured. A separate observer counted complete retained receipt and publication objects decoded by Python across each reader process, including nested objects, using `JSONDecoder.raw_decode`. It separated native responses, continuity checks and other local input. The observed retained counts agreed with the reported totals. The exercise contained no publications, so calls to `receipt_keys` also counted events indexed, including repeated work for older cutoffs.

| Work | Previous reader | With account reuse |
| --- | ---: | ---: |
| Native calls | 299 | 299 |
| Private inputs read by the guard | 912 | 933 |
| Retained event decodes | 19,407 | 5,333 |
| Events indexed | 23,599 | 2,626 |
| Retained events hashed | 19,416 | 19,416 |
| Separate continuity checks | 37 | 37 |
| Saved derived bytes authenticated | 60,478 | 1,674,614 |
| Lookup bytes parsed | 0 | 1,288,848 |
| Interpretation bytes parsed | 0 | 8,247 |
| Derived rows written | 3 | 10 |
| Derived body bytes written | 8,247 | 335,794 |
| Final bytes in the two private views | 1,671,168 | 1,859,584 |

Counting **local JSON input to Python’s standard decoder** outside the separate continuity check includes parsing the lookup, the interpretation, embedded notes and the request. SQLite went from 9,505,281 to 4,693,424 bytes. PostgreSQL went from 9,508,857 to 4,696,503 bytes. These totals overlap the individual counts. They exclude encoding, hashing time and physical disk traffic. The 52 participant requests and responses used 684,318 bytes on SQLite and 684,384 on PostgreSQL on both paths. Setup, the five catalog reads and the ten-step session are separate.

## What if the history changes every time?

A separate check against [cda7eeae](https://github.com/lossyrob/commonbasis/tree/cda7eeaeaa5b0bc31ed975bb4627046a9e5b9c23) added one receipt before each opening of the same account. Each reader had a separate view of the same project. The order of the readers alternated. Each matching receipt described a purpose. The others were unrelated plain notes.

| Arrivals that match | Retained decodes, previous → reuse | Events indexed, clean → reuse | Extra lookup writes | Bytes written | Lookup bytes parsed |
| --- | ---: | ---: | ---: | ---: | ---: |
| First and fourth of seven | 28 → 16 | 28 → 7 | 7 | 4,635 | 3,737 |
| All 25 | 325 → 325 | 325 → 25 | 25 | 39,107 | 36,288 |

When every receipt matched, the investigation still needed every original. Updating the lookup avoided computing older keys again but added a full lookup write per arrival. Record count alone cannot identify which work will be spared. Compare the [clean path](account-reuse.md) when the original set is small or changes often. These controlled measurements do not establish lower elapsed time, specialist effort or owner attention.

## What does the design reader scan?

A separate fixture used findings 1–521 from the account case and the same two proposal events. It added a 40,066-byte declaration with 10,000 shallow arrays, then one with 32 nested arrays inside a containing object, then an unrelated note. Each operation ran in its own process. The ordinary account and design paths used separate private views. The previous reader supplied the comparison answers.

| Selected events | Design text rows screened | Design decodes / indexed | Account decodes / indexed |
| --- | ---: | ---: | ---: |
| Initial 523 | 523 | 0 / 0 | 0 / 0 |
| 524, wide and shallow | 524 | 1 / 0 | 0 / 0 |
| 525, deep | 525 | 525 / 525 | 5 / 1 |
| 526, unrelated arrival | 526 | 526 / 526 | 5 / 1 |
| Earlier 524 replayed after growth | 524 | 1 / 0 | 0 / 0 |

An independent observer counted the retained text passed to the design reader’s depth check. On SQLite the first repeat scanned 218,811 bytes of input. At 524 it scanned 259,328 and decoded one event to distinguish width from depth. These numbers describe input size. The reader counts two bracket characters across each string and also checks the marker on potential matches. The account repeat used the saved interpretation when eligible. With the deep declaration it parsed the lookup and read the omitted event again. On replay both paths still hashed all 526 retained events.

## Why a comparison can hold

On CPython 3.9.6 a declaration near the interpreter’s recursion limit can be readable through one entry and unreadable through another. [The original design reader](https://github.com/lossyrob/commonbasis/discussions/246#discussioncomment-20970613) could give a different inventory at the very same cutoff after eviction. In the 71-to-73 example the direct reading had 16 gaps. Rebuilding the earlier reading during comparison added one gap and blocked the comparison, then direct replay returned 17.

The repaired reader recovered the original 16 through the same entry. [The registered stdio reader](https://github.com/lossyrob/commonbasis/discussions/246#discussioncomment-20971559) had 18 on its own direct reading. Returning its reference through the other entry still held. One-shot replay showed 16 at 71 and the stdio reader showed 18 at 73. Compare each operation with its own direct reading at equal invocation depth. For this test use the [separate clean pack](account-reuse.md#force-a-clean-reconstruction). A wrapper that adds a Python frame can itself change the observed boundary.
