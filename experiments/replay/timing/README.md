# How soon does a change reach a returning reader?

[Observed trace](observed.jsonl) · [Recompute](score.py) · [Reproduce](run.py) · [Related decision exercise](../load/clock.md)

**A missed signal leaves the reader waiting for another wake.** Ten missed signals were recovered at the next delivered message, 0.08 to 645.34 seconds later. The eleventh was the last publication in our chosen window. The signal-only reader still lacked it when observation stopped. A periodic read recovered it. On this schedule, combining signals with occasional reads exposed more states before the next update than checking every 30 seconds. The 30-second timer still had the shortest worst delay.

This is evidence for keeping a recovery path when using notifications. The right interval depends on what can happen before the next check. A reader that has caught up may still have missed the chance to intervene.

## What ran

We took all 88 first-parent commits through [#120](https://github.com/lossyrob/simplex/pull/120) and replayed their committer-time gaps at 100× speed. Each commit generated one synthetic receipt and one reviewed update to the same claim, carrying the Git ID. These are real repository intervals with artificial publications. We used a temporary local SQLite project and the proposed [#121 CLI](https://github.com/lossyrob/simplex/pull/121) at `351cb271fc09a9f853a070151e75f02646d0c60e`. This tests a possible reader, without assuming adoption.

Four independent positions shared one serial process and clock. On every wake each reader used `history --after-revision` and `inbox --after` at the history pin. We verified identity, event continuity, the exact sequence of Git IDs and that each page was complete before advancing. No interval needed a second page. We supplied the signals directly, deliberately omitting every eighth including the last. There was no network or external watcher.

| Reader | Checks (empty) | CLI calls | Output bytes | Within 30 s | Within 60 s | Before next¹ | Unseen at stop |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Every 30 seconds | 302 (249) | 604 | 232,272 | 88 | 88 | 52 | 0 |
| Every 300 seconds | 30 (10) | 60 | 131,510 | 14 | 22 | 19 | 0 |
| Signals | 77 (0) | 154 | 147,504 | 82 | 84 | 77 | 1 |
| Signals + 300 seconds | 107 (27) | 214 | 159,998 | 82 | 84 | 79 | 0 |

¹ Of 87 publications with a successor, how many did the reader retrieve **before the next publication finished**? A batch can deliver multiple revisions safely yet arrive too late for any action on an intermediate state. These are possible opportunities. We did not assign a deadline or measure a dependent decision.

| Reader | Median seconds | 95th percentile | Longest observed |
| --- | ---: | ---: | ---: |
| Every 30 seconds | 15.070 | 29.110 | 29.976 |
| Every 300 seconds | 132.600 | 277.531 | 299.985 |
| Signals | 0.014 | 30.984 | 645.338 |
| Signals + 300 seconds | 0.028 | 33.942 | 257.211 |

Delays measure wall seconds from completion of publication to completion of the first successful read of that revision. The 30 and 60 second cutoffs illustrate different deadlines. Percentiles use nearest rank among delivered updates. The signal-only row excludes the undelivered update from delay statistics. Its 645-second maximum cannot bound that wait.

That last wait is censored by our cutoff. In the source history the [next first-parent commit](https://github.com/lossyrob/simplex/commit/8804bad7db239c9970c07f005c8f6f884303c5ad) followed 1,912 seconds later. At replay speed publication 89 would have supplied a signal about 19.12 seconds later under the same loss rule. We stopped injecting publications at 88. The longest measured waits came before long quiet gaps.

The 876,542 seconds of source history occupied 8,765.42 seconds of scheduled writes. The scheduler admitted wakes through 300 seconds beyond the last due time and stopped at the last scheduled wake, +9,060.022 seconds. A separate audit recovered all four positions at 88. It gets no credit in either table. Signals ran before timers on ties, and signal-only ran before the combined reader. The small median difference includes that order. Delays also include shared local load. The scheduler serialized reads and writes, so these results cannot estimate a concurrent service.

## Change the pattern of lost messages

The following are **calculations**, using the same due times and zero processing cost. We removed 11 of the 88 messages each time. Each row reports the range across placements. The last column uses the same 300-second recovery timer, which left zero missing in every placement.

| Loss pattern | Placements | Signals within 60 s | Missing at stop | With timer within 60 s |
| --- | ---: | ---: | ---: | ---: |
| Every eighth, rotate start | 8 | 83–88 | 0–1 | 84–88 |
| One contiguous block | 78 | 77–85 | 0–11 | 77–85 |
| Seeded scattered losses | 256 | 81–88 | 0–4 | 82–88 |

An outage covering the last eleven publications stranded all eleven on the signal-only route. A zero-cost timer can guarantee eventual retrieval here because the project remains available, positions persist and a poll follows the final publication. It cannot guarantee retrieval before a particular decision. For an impending action, check its current sources directly. The next useful measurement is time to a correct intervention including missed decisions, unnecessary interruptions and work to investigate.

## Check it

From `experiments/replay`, run `python3 -B timing/score.py` and `python3 -B -m unittest timing.test_timing` offline. The trace contains elapsed seconds, exact commit IDs, reader positions and CLI stdout sizes. Its scheduled IDs and due times were checked against Git. An initial test fingerprint used literal backslash-n separators. We corrected it from Git with LF separators. The observed trace is unchanged.

Optional repeat on macOS with a full checkout and a trusted build of the specified CLI:

```sh
python3 -B timing/run.py /path/to/simplex /path/to/simplex-cli /tmp/new-observation.jsonl
```

Use a new output path. Default timing takes about 151 minutes. Increasing `--factor` compresses the writes and changes the comparison. The harness uses a fresh home and the local backend. The original run used macOS arm64 and CPython 3.9.6. Common setup used three CLI calls (469 bytes), writes used 264 (238,356 bytes), and the excluded audit used eight (2,868 bytes). The four reader rows charge only their own calls. Bytes are stdout, independent of token use. No agents were evaluated for these measurements. The author inherited the coordinating session's settings. Exact model variant, effort, token costs and operator time were unavailable.
