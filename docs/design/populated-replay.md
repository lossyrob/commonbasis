# Will the handoff still mean the same thing after an upgrade?

[Discussion #79](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20562474) · [CLI recovery guide](../cli.md#recover-a-store) · [Driver](../../tests/replay_upgrade.py) · [Shared checks](../../tests/operations.py)

The release owner needs two passing checks from build 8. A later note says the warm run used a cached build. An unrelated printer report then pushes that thread off the first page. Can a reader still find the challenge, keep the cold result and reconstruct what the owner saw earlier?

## Run against a candidate

Build two trusted standalone executables in separate target directories with `cargo build --release --locked`. The baseline must report schema 4. Older baselines can omit the `install` field in `simplex version`. The candidate must report `install: null`. From the repository root run

```sh
python3 -B tests/replay_upgrade.py /path/to/baseline/simplex /path/to/candidate/simplex --claims 100
```

Read `comparison` and `schema` together. Identical executable digests yield `same-build-control`, even at different paths. This checks recovery and replay with one build. Distinct digests yield `different-builds`. A schema pair of `[4, 4]` means the stored schema stayed the same in either case.

This creates a disposable local SQLite project, takes a backup and runs the candidate's `migrate` twice **on the copy**. It checks each reported schema against the on-disk version and the candidate, compares both readings after each migration, writes a new note, checks the next event and replays the pre-write view. The original is checked again with the old build. It never points an old binary at a newly upgraded store.

To inspect the readings, add `--keep /path/to/new-directory`. The directory must be new. The generated homes contain the local account name. The printed `before` and `challenged` pins identify the readings before and after both incoming notes. For a fresh reader exercise, give the reader only the candidate, the `restored` home, project `restore-case`, the `challenged` pin and the question of whether the handoff can proceed. The live head also contains the final write check.

```sh
SIMPLEX_HOME=/path/to/new-directory/restored /path/to/candidate/simplex \
  --backend local --project restore-case view --at PIN --limit 1
```

The default two-claim case also runs in the normal installation and SQLite recovery suite and the disposable PostgreSQL dump and restore suite. Run `python3 -B tests/operations.py` with the debug and release binaries built, and `python3 -B tests/postgres.py --postgres-only` with Docker. The separate two-executable driver exercises SQLite.

## What would fail the check?

- The printer report is the only thread on the first page. The claim for the run must still surface the challenge. Following the cursor must recover the original and its reply. The earlier pin excludes both new arrivals.
- The release plan still depends on the original proof. A pending report leaves the target's review revision unchanged. Check the trace and the challenge together. The unrelated report is visible through the inbox and absent from reviewed search.
- The project identity, pins, history, receipt contents, links and retained log bytes must survive. The source file is removed after intake. The verifier compares **every** receipt against the original submissions across inbox pages. Comparing two thread pages alone missed an altered plan receipt in a 22-claim copy. After the fix, changes to events 3, 5 and 41 were each detected.
- Output equality is strict for the compared JSON records. Investigate a difference before changing the comparison. A deliberate change to the wire format may need a compatibility check for both representations.

## First results · 20 December 2026

Apple Silicon, standalone [baseline](https://github.com/lossyrob/simplex/commit/c98da52e50570c6cde7a553cb32849d478b489ef) and [candidate](https://github.com/lossyrob/simplex/commit/847406aab030a3e67ac08e4324a213cfa9ac5ccc), both schema 4. The extra claims are independent archive observations. Sizes are bytes on stdout from the candidate before the final write. Account lengths and event numbers can affect them.

| Claims | `view --limit 1` | `trace run` | `find --source results` | Inbox since earlier view |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 2,999 | 2,275 | 79 | 1,160 |
| 10 | 8,852 | 2,280 | 81 | 1,167 |
| 100 | 75,465 | 2,286 | 83 | 1,174 |

The limit bounds threads. The response still carries every reviewed claim. The focused trace stayed small here because the number of neighbors stayed constant. Output bytes tell us little about server work, time or model costs.

In a separate read before the write probe was added, one fresh GPT-6.2 Sol reader at medium effort started from the 100-claim copy and a one-thread page. Its tool display truncated the first response. The reader still found the challenge on the run, followed the cursor, replayed the earlier pin and recovered the 24 log bytes. It held the handoff pending evidence of which executable ran and kept the cold result. The challenge itself had no recoverable attachment. This was one prompted read. The fixture author and independent verifier used inherited settings.

The two-claim case passed an interrupted and retried simulated SQLite schema 3 to 4 migration, SQLite backup and restore, and a disposable PostgreSQL 16 dump and restore over TLS on one host. The simulated older schema uses a compatible seed. A populated upgrade to a future schema and continuity across machines are still untested.
