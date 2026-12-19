# What can the next agent learn without the original investigator?

Simplex v0 engineering design for [Discussion #79](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20522693) and [issue #80](https://github.com/lossyrob/simplex/issues/80). The commands below are proposed, not available yet.

**A project is the unit of shared understanding.** It connects what people intend, what the evidence supports and what work remains. A project can span repositories, and the same repository can matter to several projects. Neither a checkout nor an agent session owns the project.

Start locally with SQLite. For agents on different devices, configure PostgreSQL and give them the same project reference. With the investigator offline, each should be able to find the same reviewed account, inspect the evidence and leave a finding. After review, a third agent should be able to explain both readings without a transcript.

## What identifies a project?

| Concept | Example | Meaning |
| --- | --- | --- |
| Backend kind | SQLite or PostgreSQL | How Simplex stores and retrieves records. |
| Backend | One SQLite file or one PostgreSQL store | Holds any number of separate projects. |
| Profile | `lab` | A machine-local name and connection settings for a backend. Two machines can use different names for the same store. |
| Project | `catalog` | A name unique within the store and a durable UUID assigned at creation. Each project has its own reviewed head, evidence and contribution history. |
| Revision | R0 | An immutable reading within a particular project. A pin carries the project UUID and revision together. |

`shared` has no special meaning. In `simplex backend add lab ...`, `add` registers a profile named `lab` on this machine. It does not create a project, transfer data or grant access. Two agents share a project when their connections reach the same store and project, not when they pick the same profile name.

### Select the backend, then the project

These examples illustrate setup, not a commitment to the spelling of every command.

```sh
simplex project create playground
simplex backend add lab --postgres "host=db.example.org dbname=simplex"
simplex --backend lab project create catalog
simplex backend default lab
simplex project show catalog
```

On a fresh machine the first command initializes the per-user SQLite store and creates a project without a server. The next two register a connection and create a separate project in an already initialized PostgreSQL store. Registering a profile does not change the default. Choosing `lab` as the default lets the last command omit `--backend lab`. Another device can point its own default at that store and open `catalog` without creating it again.

- **Backend:** explicit selection, then `SIMPLEX_BACKEND`, then the configured default. Use implicit local SQLite only when none is selected. An unknown profile, unreachable database or missing project is an error, never a reason to fall back or create a project.
- **Project:** use a name or UUID in the selected backend. An explicit project overrides `SIMPLEX_PROJECT` for that invocation only. Otherwise ask for a project rather than guessing from the current directory. Agent instructions can supply the reference. No required prefix, repository TOML or machine-wide current project.
- **Handoff:** return the resolved name and UUID. Prefer the UUID for durable handoffs between configured machines. A UUID verifies identity; it does not locate a server. Reject a pin, cursor or retry bound to a different project. Never scan other profiles for a match.

For example, a local `catalog` and a PostgreSQL `catalog` are different projects. Changing the default does not move, merge or synchronize them. Start with one project per operation. Defer repository discovery and cross-project queries until ordinary use shows what needs them. [Design precedents and tradeoffs](project-backends.md) explain why.

## What to borrow from Telex

| Start with | Leave out of v0 |
| --- | --- |
| [One Rust command and embedded agent guide](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/README.md#for-agents), structured output, [build identity](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/build.rs) | A daemon, messaging, plugins or a dependency on Telex |
| [Versioned installs](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/src/install.rs), [local upgrades](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/src/commands/upgrade.rs) and binary rollback | Public release discovery, automatic downloads or a running updater |
| [Named backends](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/docs/guide/src/concepts/backends.md) and shared conformance tests | A backend plugin system or storage synchronization |

### Get to the first usable build

Start with one Cargo package at the repository root. Commit `Cargo.toml`, `Cargo.lock` and a pinned stable `rust-toolchain.toml`. Keep `src/main.rs` thin: parse arguments, call operations in `src/lib.rs`, format results and map errors to exit codes. Embed `SKILL.md` and ordered SQL migrations in the binary. Put black-box CLI and disposable PostgreSQL cases in `tests/`. Preserve the existing Python commands and checkpoint.

From a clean checkout of the agreed commit, with Rust and the platform linker installed:

```sh
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo build --release --locked
```

Run `version` and `skill` against the **newly built executable**, not a prior copy on PATH. Both work offline. Report package version, full commit, dirty or unknown status, target, output format and supported schema range. Identify the actual executable by its SHA-256 computed after compilation. Two builds of one commit need not have identical bytes.

The default guide covers joining a project, reading and leaving a finding. `simplex skill maintainer` covers reconciliation, publication and explicit migration. On schema mismatch report the client and store versions and refer the contributor to the maintainer. Do not suggest changing the database to unblock an ordinary task.

Start CI on Windows and macOS, using the actual target architectures of the first two machines for install checks. Run database cases against disposable PostgreSQL. Follow [Telex's required test mode](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/CONTRIBUTING.md#running-the-conformance-suite): local offline tests report skips; the database job fails if it did not exercise PostgreSQL. Build other targets when a consumer needs them.

### Install, upgrade and go back

1. **First install.** Run the trusted local binary's `install` command. Place a stable launcher on the user's PATH and keep the executable in a per-user directory keyed by build ID. The same binary can act as launcher. Keep connection settings outside version directories. No database or repository access is needed.
2. **Upgrade.** Run `simplex upgrade --from <locally-built-executable>`. Stage into a new directory, check the digest, target, `version` and `skill`, then atomically switch the launcher's current pointer. Serialize switches. Never replace a running executable. Reinstalling identical bytes is a no-op. On failure keep the previous selection.
3. **Rollback.** `simplex rollback` selects the previous verified build for new invocations. `simplex version` distinguishes the running build from the selected one. A binary switch does **not** roll back data. An incompatible client must refuse project operations and explain which versions are needed; offline diagnostics and rollback still work.

Separate database changes from binary installation. `simplex migrate` explicitly applies embedded migrations under a database lock, verifying checksums and recording the schema revision transactionally. Never migrate on read. Prefer additive changes that keep the previous client usable. Before an incompatible change, document backup, migration order, minimum client and recovery; do not promise binary rollback across that boundary. Test interrupted and repeated upgrades and replay a prior pin after migration.

Build locally on each machine from the agreed commit. No archive, file transfer or publishing workflow is required. If distribution becomes necessary, start with [Telex's release checks](https://github.com/lossyrob/telex/blob/23a3acb8a9abbb010f36144b3fa57b26bdc8bfca/.github/workflows/release.yml).

## Open a project on a second device

Configure an authorized connection once per machine. The PostgreSQL profile specifies the endpoint, database, TLS verification and a credential reference. Never put credentials in the project reference. The maintainer initializes the store, creates the project and loads the synthetic example once. The second device needs its own working connection and the project reference, not the seed, checkout or original conversation.

**Assume one trusted identity across sessions.** Record the local user for SQLite or the database principal for PostgreSQL, plus a run label for provenance. Shared credentials mean shared powers, including the ability to read pending notes and publish. Run labels are not isolation or independent corroboration. Ordinary agents submit findings; only the designated maintainer should publish. That is a working agreement, not an enforced role boundary. Keep publication a separate explicit command. No automatic alerts or authority to change product intent.

## What must survive a handoff?

Design discovery and contribution commands when we exercise them on real tasks. The following are outcomes, not a command list or a required record format.

1. **Start without a search term.** A fresh client can find the project's intent, conditions, work and recorded gaps, including disconnected entries. It can follow links both ways to exact evidence, see scope, last review and coverage limits, and repeat the reading at the same pin. The reviewed revision and the cutoff for incoming findings are distinct. New arrivals must not rewrite old readings.
2. **Leave a sentence.** "Two demo jobs wrote to the same output file." The contributor can stop there. No lookup, tagging or evidence package is required. Keep the original wording and return a durable receipt. A peer can find the unlinked lead while the maintainer is offline and add "Both jobs name out.txt; overlap unknown." Keep both reports, even if the same identity submitted them. See the [handoff protocol](agent-protocol.md#leave-a-note) and [sample receipts](../../experiments/alignment/contributions.ndjson).
3. **Check the claim.** The maintainer recovers the configuration, selects the source revision, locator and passage, and checks what they establish. A shared path is supported; a collision is not established. Both receipts can be processed while the new condition, "Each demo reads its own output," remains open. Capture the disposition of each receipt, the judgment on each claim and the change to the plan separately.
4. **Recover both accounts.** A third client can inspect the new passage and review grounds at R1 without the inbox or source machine. It can reproduce R0, where the passage was absent. Record what changed, what still holds, what remains unknown and what would settle it. A read is not an evaluation. A correction alone does not clear a wait or interrupt an operator.

## Storage and failure rules

The [project history proposal](project-history.md) compares Git, relational stores, versioned databases and a hybrid. The working choice below is open for review. Keep two histories in one project: arrivals and reviewed revisions. Start with immutable snapshots of small records and links, sharing retained evidence by digest. The [same handoff cases](project-history.md#what-both-backends-must-demonstrate) apply to both stores. Their SQL, locking and migrations need not be identical. The [file examples](project.md) describe semantics, not a required schema.

| Logical records | Contract |
| --- | --- |
| `project`, `request` | Stable project UUID, store-local unique name, head and last event. Store operation, canonical input digest and committed response by project, actor and request UUID. |
| `receipt`, `event` | Stable receipt, original text, actor, run, client build, timestamp, reported basis revision if known, head at receipt and optional references. Append numbered events in commit order. Reading never consumes a finding. |
| `revision` | Project, revision, parent, reviewer, publication event, candidate digest, exact receipt and evidence versions considered, grounds and explanation. An inbox cutoff is not a list of evaluated findings. |
| `record`, `link` | Project, revision and stable ID; typed versioned body, label, scope, last review and evidence cutoff. Link endpoints exist in the same snapshot. Index both directions and text. Carrying a record forward does not refresh it. |
| `evidence` | Project-scoped SHA-256 and exact bytes. Source records retain locator, revision, selector and availability. Missing or ambiguous is not absent. |

Keep source, observation, evaluation, assessment, intent, condition, work and decision distinct. Link work to owners, prerequisites, waits and proof. Keep mentions separate from dependencies. Bind evaluations to exact inputs and [recheck](probes.md) when those inputs change.

Before fixing the link schema or hierarchy, revisit [when a relationship needs its own history](conditions.md#when-a-relationship-needs-its-own-history). The open question is whether a finding can challenge one guarantee on a dependency without challenging the others, not how many levels every component must have.

**Retry.** Make the request UUID recoverable before sending a contribution or publishing a revision. Check for a committed retry before stale-state checks. Identical input returns the original result. Changed input with the same key fails. Exclude run labels, transport metadata and client build from the input digest. Different keys preserve separate reports even if text matches.

**Hand off.** Save a new discovery explicitly as a pending finding with permitted evidence or an immutable reference, source pin, rationale and open question. Do not require this detail from ordinary contributors or automatically save a maintainer's workspace.

**Reconcile.** A finding or proposal starts pending. A maintainer can leave it awaiting evidence or close it with grounds for no change or incorporation. A correction gets its own receipt and advances the original's review version atomically. Before publication this invalidates a preview using that receipt; after publication it leaves a discoverable challenge to the affected conclusion. Withdrawing a remedy does not withdraw its supporting observation. Unlinked reports remain discoverable without blocking publication.

**Publish.** A preview is read-only. Bind its digest to the project, base revision, selected receipt versions, proposed edits and explicitly supplied passage bytes by hash. Never implicitly read a file or fetch a link. Verify again at publication. In one transaction check the expected head, receipt events, references and hashes; record new evidence, reviewed changes, explanations and dispositions; advance the head and save the retry result. On conflict require fresh review. Never silently rebase.

## First build and handback

1. **Foundations.** Deliver locked native builds, local install, direct upgrade, rollback, CI and embedded guidance. Check a failed switch leaves the installed client usable.
2. **SQLite.** Without a server, create two projects, store and retrieve a record, reopen the database and verify project isolation and stable IDs. Test selection and missing-project errors.
3. **PostgreSQL immediately after.** Repeat the same cases on PostgreSQL before expanding the knowledge model. Verify two differently named profiles reach the same UUID on separate devices. Reject a same-name project with a mismatched pin.
4. **Exploration.** Exercise the first handoff step above on both stores. Tie evidence and links to their revision and keep old reads stable as new work arrives. Use this experience to choose the read interface.
5. **Maintenance.** Complete the handoff, including peer contributions, missing evidence, competing corrections and withdrawals. Exercise concurrent writers, lost acknowledgements, changed bytes after preview and a failed transaction. Require one winning revision, no duplicate retry and no partially visible evidence.

Use synthetic records and compare observable results, not a particular agent's inference. Return the seed, build identities and short client transcripts. The [Kafka history](../iterations/77-instance.md#when-the-record-grew) is a useful counterexample for upstream review, not an acceptance gate. No source-code reasoning, Git integration or research campaign is required.

**Deferred beyond v0.** Membership administration, granular database permissions, provisioning automation and payload redaction. Before retaining real material, decide what may be stored and how to handle removal across notes, evidence and copies. Keep provenance separate from availability so a later reader can tell when replay is limited.
