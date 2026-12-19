# What returned with the saved receipt?

[Period 2](../../factory/periods/02.md) · [Decision and public evidence](README.md) · [Pending CLI proposal](https://github.com/lossyrob/simplex/pull/93)

[PR #93](https://github.com/lossyrob/simplex/pull/93) appeared at 20:23:45 UTC during the study. At 20:26 the Driver found the open PR and switched to using it to prepare this report. All observations below concern [884eec3](https://github.com/lossyrob/simplex/commit/884eec3c072e66cd7cf1d3f2bb49c478c82a0676), separate from the research base.

## One consequential correction

The first interpretation was that a team should test an upgrade to a *later patch*. Independent verification prompted an old-worker check. That evidence moved the request to *before the first migration*. We used the real sequence of findings to draft the downstream section. The Driver already knew the correction and submitted all three notes in order within a second. The timing was staged. No one waited on an actual database rollout.

| Event | Pending finding | Effect |
| --- | --- | --- |
| 1 | [Initial mixed batch](records/initial.jsonl) worked on 5.2.1 and failed on later patches. | Earlier receipt supplied to the writer. |
| 2 | [Conditional update](records/branches.jsonl) was correct again on 5.2.4. | Separate decision still valid. |
| 3 | [Old worker](records/metadata.jsonl) failed against the migrated schema. | Challenges the timing of event 1. Its measurements still stand. |

The Driver read one item with a page size of one through event 2. After recording event 3, looking up the original returned byte-identical JSON. Continuing the old scan returned only event 2. A new scan with `inbox --after 2` returned event 3. A full scan returned all three. This is consistent with [the cursor contract](https://github.com/lossyrob/simplex/blob/884eec3c072e66cd7cf1d3f2bb49c478c82a0676/docs/cli.md). A receipt proves what was submitted. Its continued presence cannot establish that it remains unchallenged.

**What the writer did.** The [assignment](records/assignment.txt) supplied receipt 1, the project and the prior cutoff. The writer opened the guide, queried the receipt, checked for later arrivals, then read the full inbox. They reported checking the old-worker result against the evidence. The [first draft](records/section.txt) asked for compatibility checks before combining the changes, preserved the 5.2.4 result and left actual usage open. The Driver made the first migration the explicit deadline in the [edited report](README.md#what-changed-the-timing). No rescue or repeat.

[Selected client output and calls](records/client.json) replaces UUIDs with event numbers and omits actor and request details. The informational [context](records/context.txt), provisional results, both [worker](records/review.txt) and lab records, and probe scripts were available directly. In the writer's directory `evidence/records/` held the matching files here. `evidence/initial.jsonl` is stored here as `records/initial.jsonl`. Local references inside raw drafts refer to those original workspaces. The driver-side launcher set a private `SIMPLEX_HOME`, backend `local`, project `period-two` and a run label. It logged CLI calls. Source revisions were SHA-256 digests of the exact evidence bytes at submission. The checkpoint verifies those archived copies.

The assignment named the project, included a useful cutoff and went directly to the writer. The earlier review also requested rollback checks. This shows one use of pending information in work we actually needed. It cannot distinguish the value of the CLI from having the same files and context, measure unattended discovery, or justify a rollout.

## Can the next checkout open the sources?

The writer had three files at the paths on the receipts. A fresh checkout of [the first research commit](https://github.com/lossyrob/simplex/commit/21cd6977d33f26903d4e58c25c174831983fe43d) could open **zero of three** from its root using those paths. All three payloads were present under different paths. The checkpoint passed because its test silently used the last part of each filename. The Driver had reorganized the files for publication.

For this archive the Driver added `archive_paths` to [the record](records/client.json). Look up the exact submitted source there, then open the named file under `records/`. For example, event 3 maps to [metadata.jsonl](records/metadata.jsonl). The checkpoint verifies the explicit mapping and compares the stored digest with the file bytes. In a disposable copy we changed just the directory for the third locator. The old test passed. The revised test failed until the submitted path and the index agreed. The original notes remain intact.

This translation is part of the cost of the handoff. The CLI stores a locator without copying the evidence. Even two clients reading the same receipt may need different ways to open a source. This test checks the published copies only.

## Build and scope

We built a clean detached tree on Apple silicon using the pinned Rust 1.95.0 and `cargo build --locked --offline --release` after fetching locked dependencies. The default SDK 27 failed during linking before Simplex ran. A command-local `SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk` worked. No global configuration or upstream file changed.

- Two offline tests passed. The separate PostgreSQL case was ignored by default. The writer used the local SQLite database in another process on the same Mac.
- We also ran the three [contract tests](https://github.com/lossyrob/simplex/blob/884eec3c072e66cd7cf1d3f2bb49c478c82a0676/tests/handoff.rs) successfully with a disposable TLS database on loopback. The normal [launcher](https://github.com/lossyrob/simplex/blob/884eec3c072e66cd7cf1d3f2bb49c478c82a0676/tests/postgres.py) stalled pulling PostgreSQL 16. We stopped the pull after six minutes. We changed only the image argument and pull policy in a temporary copy to a local PostgreSQL 17.5 image with `--pull=never`.

The separate [CI run](https://github.com/lossyrob/simplex/actions/runs/50535485919) on the CLI proposal passed on Linux, macOS and Windows. Only the Linux job ran the separate PostgreSQL step.

All reports remained pending. We used no existing team store. Two devices, background notifications, reviewed publication, automatic routing and comparative cost remain untested.
