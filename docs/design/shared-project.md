# What can the next agent learn without the original investigator?

Simplex v0 engineering design for [Discussion #79](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20522693) and [issue #80](https://github.com/lossyrob/simplex/issues/80). The commands below are proposed, not available yet.

**Start with a binary we can build, install and replace on two machines.** Give both agents one project reference. With the investigator offline, each should be able to find the same reviewed account, inspect the evidence and leave a finding. After review, a third agent should be able to explain what changed, what still holds and what remains open.

Git identifies the software and cited source revisions. A running PostgreSQL project has one reviewed head. Correcting an interpretation needs no checkout, Git handoff or new software release. Keep the [existing files](project.md) as examples of what the answers mean, not a second product.

## What to borrow from Telex

| Start with | Leave out of v0 |
| --- | --- |
| [One Rust command and embedded agent guide](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/README.md#for-agents), structured output, [build identity](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/build.rs) | A daemon, messaging, plugins, a second backend or a dependency on Telex |
| [Versioned installs](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/src/install.rs), [local upgrades](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/src/commands/upgrade.rs) and binary rollback | Public release discovery, automatic downloads or a running updater |
| [Release checks](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/.github/workflows/release.yml) on the actual package, including an upgrade from the previous version | The full signing infrastructure, companion binaries and every platform in Telex's matrix |

### Get to the first usable build

Start with one Cargo package at the repository root. Commit `Cargo.toml`, `Cargo.lock` and a pinned stable `rust-toolchain.toml`. Keep `src/main.rs` thin: parse arguments, call operations in `src/lib.rs`, format results and map errors to exit codes. Embed `SKILL.md` and ordered SQL migrations in the binary. Put black-box CLI and disposable PostgreSQL cases in `tests/`. Preserve the existing Python commands and checkpoint.

From a clean checkout of the agreed commit, with Rust and the platform linker installed:

```sh
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo build --release --locked
```

Run `version` and `skill` against the **newly built executable**, not a prior copy on PATH. Both work offline. `version` reports package version, full source commit, dirty or unknown status, target, build ID, output format and supported schema range. `skill` explains how to start without a search term and how to leave a one-line note. Neither command opens a project. Test that the embedded guide matches the command surface.

Start CI on Windows and macOS, using the actual target architectures of the first two machines for install checks. Run database cases against disposable PostgreSQL. Follow [Telex's required test mode](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/CONTRIBUTING.md#running-the-conformance-suite): local offline tests report skips; the database job fails if it did not exercise PostgreSQL. Build other targets when a consumer needs them.

### Install, upgrade and go back

1. **First install.** Run the trusted local binary's `install` command. Place a stable launcher on the user's PATH and keep the executable in a per-user directory keyed by build ID. The same binary can act as launcher. Keep connection settings outside version directories. No database or repository access is needed.
2. **Upgrade.** Run `simplex upgrade --from <local-package> --sha256 <expected-digest>`. Verify the archive before extraction, then check target and build identity. Stage into a new directory, check the staged `version` and `skill`, then atomically switch the launcher's current pointer. Serialize switches. Never replace a running executable. Reject conflicting bytes for an existing ID. On failure keep the previous selection.
3. **Rollback.** `simplex rollback` selects the previous verified build for new invocations. `simplex version` distinguishes the running build from the selected one. A binary switch does **not** roll back data. An incompatible client must refuse project operations and explain which versions are needed; offline diagnostics and rollback still work.

Separate database changes from binary installation. `simplex migrate` explicitly applies embedded migrations under a database lock, verifying checksums and recording the schema revision transactionally. Never migrate on read. Prefer additive changes that keep the previous client usable. Before an incompatible change, document backup, migration order, minimum client and recovery; do not promise binary rollback across that boundary. Test interrupted and repeated upgrades and replay a prior pin after migration.

### While the repository is private

**Default to independent native builds of the same reviewed commit.** Both sides can iterate without transferring executables or giving the CLI GitHub credentials. Compare build metadata and behavior, not cross-platform hashes. A local development build is not a published release.

Use the same packaging script locally and in CI. Package only the executable, license notices and a manifest with version, commit, target, toolchain, build ID and schema range. Produce `simplex-<version>-<target>.zip` on Windows or `.tar.gz` on Unix, plus SHA-256 for each archive. Run fresh install, upgrade, rollback and a corrupt-package check on the exact artifacts.

No tag is needed for daily builds. For a shared release candidate, check that the `vX.Y.Z-rc.N` tag matches Cargo and resolves to the reviewed commit. Reject dirty or unidentified builds. Record the tested platforms, hashes, schema prerequisites and rollback limits in the release notes. Publish the tested bytes, never a rebuild under the same name.

| Recipient | Delivery |
| --- | --- |
| Can read the repository and build | Build the pinned commit locally. Keep one build per required target, not one per agent. |
| Can read the repository but needs a binary | When repeated distribution warrants it, attach verified packages, checksums and upgrade notes to a draft [GitHub Release](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases). Verify the uploaded bytes before publishing privately. Download with authenticated GitHub tooling; use the same local installer. |
| Cannot use GitHub on the destination | For an explicitly authorized transfer, use an approved restricted OneDrive location for the package only. Verify the expected digest from a separately trusted record before installation. Do not sync the live install directory, credentials or project data. |

A checksum detects changed bytes, not who built them. If Defender flags a binary, [leave it quarantined](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/SECURITY.md#windows-defender-alerts) and resolve the alert before use. Do not move it through another channel to get around the block. Before public distribution, revisit signing, notarization, attestations, supported targets and release downloads. No public endpoint or visibility change is needed for v0.

## Open a project on a second device

Use an existing authorized PostgreSQL connection with TLS. A repeatable synthetic fixture creates the initial project, parentless revision R0 and sample evidence. A project reference such as `simplex://db.example.org/lab/kafka` identifies host, database and project, never credentials. Accept `--project` or `SIMPLEX_PROJECT`. Resolve the project key to a stable UUID. No provisioning or membership CLI is required.

**Assume one trusted identity across sessions.** Capture the database principal and a run label for provenance. Shared credentials mean shared powers, including the ability to read pending notes and publish. Run labels are not isolation or independent corroboration. Ordinary agents submit findings; only the designated maintainer should publish. That is a working agreement, not an enforced role boundary. Keep publication a separate explicit command. No automatic alerts or authority to change product intent.

### Start without a search term

```sh
simplex skill
simplex pin
simplex browse --at R0
simplex gaps --at R0
```

`pin` reads the reviewed head and a separate inbox cutoff together. Example:

```json
{"format":1,"project":"J1","revision":"R0","parent":null,"through":40,"pending":0}
```

`browse` enumerates all reviewed records, including disconnected ones, with intent, conditions, decisions and work first. `gaps` lists open checks, missing evidence or work links and changed inputs. Return recorded reasons, not generated answers. One row from each:

```jsonl
{"id":"demo","kind":"work","label":"Compare topic changes","scope":"Offline demo only","reviewed":"R0","evidence_through":"build-8"}
{"id":"demo","reason":"open_check","question":"Which executable ran?","via":"execution"}
```

Follow `links execution --direction both --at R0` to the consumer `demo` and report `E7`, then `passage E7 --at R0` to the text, source revision, selector and digest. `get` reads one record. `search` matches text and locators. Keep mentions distinct from dependencies. A cutoff is not a live freshness check. No recorded work does not mean no obligation.

Return versioned JSON with project, revision, stable ordering and next cursor or null. Bind pagination to the project, revision and filters. Report explicit errors and exit nonzero. Keep observations separate from passages. **Delivery is not evaluation.** An evaluation names the question, scoped inputs, check, result and limits. Changed inputs warrant [rechecking](probes.md), not a verdict of failure.

## One sentence is a complete contribution

```sh
simplex note "Two demo jobs wrote to the same output file."
```

**The contributor is done.** No claim lookup, source collection, classification or follow-up required. Return a durable receipt F1 after commit. As in the [handoff protocol](agent-protocol.md#leave-a-note) and [sample receipts](../../experiments/alignment/contributions.ndjson), preserve the original wording. Accept a source, revision, target or earlier receipt if handy. Never implicitly read a file or fetch a link. The CLI supplies the project, principal, run label and request ID; the database supplies time and event order.

While the maintainer is offline another session can discover F1 without an assignment:

```sh
simplex inbox --state pending,needs-source
simplex note "Both jobs name out.txt; overlap unknown." --source jobs.conf --corroborates F1
```

Keep F2 separately. A claimed corroboration is not a verdict. A correction uses a new receipt with `--corrects F1`. For a known record a contributor can optionally `propose --base R0 --target demo --because F2 "Check output isolation before the demo."` None of these actions changes R0.

The inbox lists unresolved receipts oldest first, including untargeted notes. Reading never consumes them. Pin each scan to an event cutoff; `events --after 40` finds later arrivals and dispositions. `receipt F1` shows the original and related findings. Do not share read cursors between agents.

## The maintainer supplies the evidence

Recover context, compare independent and conflicting sources, and find affected decisions. Leave missing evidence at `needs-source` with the next check. If no edit is warranted, record `no-change`, grounds and when to reconsider. Keep competing accounts and withdrawn proposals in history. A withdrawal is not erasure.

For F1 and F2 the maintainer finds the configuration. The two jobs name one path. That warrants a new question about isolation, not a conclusion that writes collided. **Separate receipt disposition, evidentiary judgment and the change to the plan.** Both notes can be processed, the reported collision unverified, and a new condition adopted.

```sh
simplex review F1 F2 --base R0 --change change.json --preview
simplex publish --expect R0 --change change.json --digest D1
simplex changes R0 R1
```

Only the maintainer prepares the candidate. The CLI should assemble receipt versions, source metadata and digests from explicitly selected inputs. The maintainer checks the passage and supplies the interpretation. A shortened transaction, not a contributor form:

```json
{
  "base":"R0","receipts":[["F1",41],["F2",42]],
  "sources":[{"id":"E9","from":"F2","locator":"jobs.conf","revision":"build-8","selector":"L3-L4","bytes_file":"passage.txt"}],
  "grounds":["E9"],"reason":"Both jobs name the same output path.",
  "holds":"The standalone APPEND result is unaffected.",
  "unknown":"Whether the jobs overlapped or overwrote a result.",
  "next":"Compare concurrent runs with isolated outputs.",
  "put":[{"id":"isolation","kind":"condition","text":"Each demo reads its own output.","status":"open"}],
  "add":[["isolation","motivated-by","E9"],["demo","requires","isolation"]]
}
```

Preview shows changed records, added and removed links, affected consumers and the exact evidence to retain. Bind D1 to the canonical candidate including passage digests, not local filenames. Publish verifies the bytes again. A mismatch requires new review. Insert E9, its bytes, links, reviewed explanation and receipt dispositions together or not at all. An unavailable source stays explicit; never invent evidence to close a question.

A third client can read `changes R0 R1`, `history demo --at R1` and `passage E9 --at R1` without the inbox, source machine or Git. R0 has no E9. Preserve what changed, what held, exclusions, uncertainties and next checks per affected conclusion. A correction alone neither clears a wait nor interrupts an operator.

## Storage and failure rules

Keep two histories in one project: arrivals and reviewed revisions. Use immutable snapshots of small records and links; share retained evidence by digest. Reconsider copying metadata and serializing writes only if size or contention warrants it.

| PostgreSQL relation | Contract |
| --- | --- |
| `project`, `request` | Stable project UUID, unique key, head and last event. Store operation, canonical input digest and committed response by project, principal and request UUID. |
| `receipt`, `event` | Stable receipt, original text, principal, run, server time and optional references. Append numbered events for submissions, corrections, dispositions, withdrawals and publication. Derive state from the last applicable event. |
| `revision` | Project, revision, parent, reviewer, publication event, candidate digest, receipts, grounds and explanation. |
| `record`, `link` | Project, revision and stable ID; typed versioned body, label, scope, last review and evidence cutoff. Link endpoints exist in the same snapshot. Index both directions and text. Carrying a record forward does not refresh it. |
| `evidence` | Project-scoped SHA-256 and exact bytes. Source records retain locator, revision, selector and availability. Missing or ambiguous is not absent. |

Keep source, observation, evaluation, assessment, intent, condition, work and decision distinct. Link work to owners, prerequisites, waits and proof. Record the decision's scope and authority separately. Bind evaluations to exact input versions. `put` replaces a body or adds a record; `add` and `remove` change named edges. Carry other records forward.

Generate a request UUID before sending, expose it on stderr and reuse it on retry. After uncertain delivery, use `receipt --request K1` or repeat with `--request K1`. Check for a committed retry before stale-state checks. Identical input returns the same result. Changed input fails with `request_conflict`. Exclude transport metadata and run labels from the digest. Different keys preserve separate reports even if text matches.

Lock the project row for short write transactions. Allocate event numbers under that lock. Check the expected head, selected receipt events, references, hashes and preview digest before publishing. Advance the head and save the retry result in the same transaction. Return `stale_base` or `receipt_changed` on conflict; preserve the losing proposal and require fresh review. No automatic rebase. Withdrawn proposals stay withdrawn. Unselected arrivals remain pending.

## First build and handback

1. **Installable CLI.** Deliver the crate, locked build, checks, embedded guide, packaging and local install path. Show two independent builds of one commit, upgrade from an earlier build, failed activation leaving it usable and rollback with an invocation still running.
2. **One shared reading.** Deliver the schema, migrations, synthetic seed and pinned reads. With only a project reference, recover the same scope, open check and passage digest on both devices. Preserve the old cursor across a revision. Replay migration and interruption cases.
3. **Complete the first milestone.** Submit F1 and F2, add a missing-source lead and simultaneous reports, lose an acknowledgement and retry. Preserve separate reports but no duplicate retry. Publish the example; recover both pins on a third client. In separate runs race competing reviews, withdraw one between preview and publication, change evidence after preview and force rollback after evidence insertion. Check no partial revision or orphan evidence survives.

Use the [Kafka example](../iterations/77-instance.md) to challenge an existing conclusion too. A fresh report can describe an old executable. Narrow `execution` to what actually ran and leave the independent APPEND result intact. For the history control the fixture supplies tracker state, each proposal's tip, its own merge base and file presence at each. The agent distinguishes absent at both from present then deleted. Missing history is unknown. A withdrawn proposal stays out of open work. The CLI needs no Git or tracker integration.

Return build manifests, installation and upgrade results, seed and short client transcripts. This demonstrates continuity, not improved discovery. No live project import or change to the Python checkpoint is needed.

**Deferred beyond v0.** Membership administration, granular database permissions, provisioning automation and payload redaction. Before retaining real material, decide what may be stored and how to handle removal across notes, evidence and copies. Keep provenance separate from availability so a later reader can tell when replay is limited.
