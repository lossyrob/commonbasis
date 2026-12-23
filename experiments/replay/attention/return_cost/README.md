# How much should a returning maintainer read?

[Full reader](../recovery.py) · [Selective prototype](reader.py) · [Measurements](runs.jsonl) · [Recalculate](score.py)

**Use the interval to see what arrived. Decide how to rebuild the supporting history separately.** In a small project, asking for each earlier citation individually made recovery slower, even when it saved bytes. In a much longer history with one recently superseded citation, the selective reader cut a 19 MB response to under 9 KB and also finished sooner. This tests a possible use of [#121](https://github.com/lossyrob/simplex/pull/121), without making it part of the maintenance practice.

## The choice

Suppose a release plan still relies on a verification result that has since changed. A maintainer returning on Monday needs the events since Friday, including reports that have not yet been reviewed. To assess the decision, it may also need the version of the result the plan actually used.

Both readers start with a **trusted prior full view** of the same continuous project. Both take a fresh full view and keep its cutoff fixed while recovering related evidence. They use the [same ranking](../recovery.py) with a budget of three groups. This bounds the recommendations, not the work spent finding them.

- **Full** is the earlier recovery reader. It can skip history when unnecessary. When needed it fetches the whole reviewed history. It checks earlier records as well as the interval.
- **One** reads new publications after the saved revision and obtains arrivals since the saved event if needed. It reassembles the exact event interval, checks the resulting claims, reads outstanding reports and follows the versions current work and decisions depend on. For a missing older version it reads a single pinned publication. This also checks that a version named in Friday's view can still be read.
- **Eight and 32** do the same with a backward block ending at each missing publication. They reuse records within that return. No cache persists across returns.

We compared the complete returned objects, including pending reports and version paths, within each group of runs. All matched. The selective reader makes weaker claims about unvisited history. It cannot detect an unrelated old inconsistency it never read. Only a version present in the saved view can be compared with its prior content. For an older citation the reader checks identity and position, with no prior trusted copy of the text. These readers assume trusted pagination and a trusted store. Neither proves continuity across a restore, establishes a missing link or confirms that an owner acted.

## Where the choice reversed

Each cell gives **calls / CLI stdout bytes / seconds** for one return, using medians over four rotations. The server was disposable PostgreSQL on loopback with TLS. Each call started a new release CLI process. The latency includes startup, connection, parsing and local calculations. Bytes exclude protocol overhead and database traffic.

| Workload on first return | Full | One | Block of 32 |
| --- | ---: | ---: | ---: |
| Four plans, 12 earlier steps each | 4 / 64,023 / 0.620 | 52 / 73,397 / 7.928 | 6 / 61,777 / 0.923 |
| One plan, 12 steps after 512 unrelated updates | 4 / 358,303 / 0.621 | 16 / 20,808 / 2.422 | 5 / 31,270 / 0.767 |
| One superseded proof after 4,096 longer unrelated updates | 3 / 19,486,936 / 0.942 | 4 / 8,645 / 0.874 | 4 / 155,988 / 0.875 |

For each backend, across 16 chain cases, the first return used fewer bytes than Full in 11 cases with One, 13 with Eight and 15 with 32. None beat Full on median time in that set. Batching helped when old versions were close to each other. When the plans cited current evidence and the next interval was empty all four used two calls.

**Nothing new had arrived on the second return, but old dependencies still cost time.** With four 12-step plans, One repeated 50 calls (63,563 bytes, 7.656 s) versus three for Full (59,694 bytes, 0.465 s). With one 12-step plan after 512 unrelated updates, One used 14 calls (17,701 bytes, 2.172 s) versus three for Full (356,779 bytes, 0.476 s). These are the PostgreSQL medians for the `unchanged` phase in [the archive](runs.jsonl). Without reuse across returns, the same old citations would incur that lookup work on each visit while those plans stayed in force. An empty change interval by itself cannot make the visit cheap.

We then grew unrelated history while keeping just one superseded dependency. Each cited proof was only two revisions behind the tip when first read. This measures transferring older unrelated history. It does not isolate the cost of looking up a citation far behind the tip. At each size, the maintainer had missed one new proof. On SQLite, One first beat Full on elapsed time at the **512** sample. At 4,096 it took 0.249 s versus 0.424 s. On PostgreSQL the first win came at **4,096**, by 68 ms on the medians. These are observations at six sampled sizes on one machine with other work running. The tests establish no general threshold. A warm process, different network, larger current view, different link density or evidence size could move the result.

### Even a quiet return has two questions

An [additional SQLite check](empty.jsonl) kept one report pending. For 4,096 background updates the median empty history tail took 10 ms, and an empty pinned inbox 8 ms. The pending read took 116 ms and the full view 115 ms. The latter two consult [review history](https://github.com/lossyrob/simplex/blob/351cb271fc09a9f853a070151e75f02646d0c60e/src/store/review.rs#L839-L860) and [the current account](https://github.com/lossyrob/simplex/blob/351cb271fc09a9f853a070151e75f02646d0c60e/src/store.rs#L496), which itself [reads history](https://github.com/lossyrob/simplex/blob/351cb271fc09a9f853a070151e75f02646d0c60e/src/store/review.rs#L916-L928). The measurements do not isolate those costs.

At every size we added a report without reviewing it. **Revision stayed fixed, the event cutoff advanced by one and the pending count rose to two.** The previous pin still showed one. A watcher can use a cheap change check only if it also carries forward unresolved work and its due times. Checking only the reviewed revision loses an arrival. Even a truly unchanged store says nothing about an edit that never reached it.

## Recheck or rerun

From `experiments/replay`, run `python3 -B -m attention.return_cost.score` for the tables or `python3 -B -m unittest test_return_cost` for offline checks. The archive records measured totals, not the underlying claim text or executable. The optional [harness](measure.py) recreates the workloads from scratch. Use a trusted local release binary built at [351cb27](https://github.com/lossyrob/simplex/commit/351cb271fc09a9f853a070151e75f02646d0c60e). The following commands use a temporary local home on macOS.

```sh
python3 -B -m attention.return_cost.exercise "$BINARY"
python3 -B -m attention.return_cost.measure "$BINARY" --case 0
python3 -B -m attention.return_cost.measure "$BINARY" --all
python3 -B -m attention.return_cost.measure "$BINARY" --wide 4096
```

Use `--postgres` on a measurement command to explicitly start the [disposable server](../../../../tests/postgres.py) with Docker. Server setup can print a status line before the JSON records. Start small. The longest run writes thousands of changes and can take tens of minutes. The normal checkpoint reads only the archive. Measurements came from local research scripts. After packaging we checked the same call and byte counts for the 16 SQLite chain cases, the first three SQLite size samples and the first PostgreSQL chain case. The [four optional checks](exercise.py) exercise pagination, a concurrent writer, a reversal, shared old dependencies and damaged replies.

- `case` gives unrelated updates between steps, depth per plan, plan count and earlier unrelated updates. Each chain alternates two statement identities, pinning each step to the preceding version. After saving a view we replace the current steps and add a pending note. We measure that return, an unchanged return, adoption of the newer evidence, then an empty return. A spare seed report also remains pending when no background updates used it.
- `size` gives cumulative background updates to a single claim with a new 4,096-byte passage each time. We reuse one report throughout. At each size we add a proof and plan, replace the proof and run the same four phases. `revision` is the final revision for the case or size. One trial is method, calls, bytes and elapsed seconds. The order rotates through all four starting positions. Setup is outside the timed return.
- `empty.jsonl` is a separate diagnostic with five rotated readings per command at each size. It compares the tail, inbox, pending reports, view and all publications, adds a note and reads both pins. Its measurements are archived separately from the rerun harness.

This is a cost comparison for a maintainer that already knows which project to revisit. We would test a persistent process or a batched lookup against real workloads before adding either to the product.
