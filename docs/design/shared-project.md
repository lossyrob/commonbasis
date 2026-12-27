# What can the next agent learn without the original investigator?

Simplex v0 engineering design for [Discussion #79](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20522693) and [issue #80](https://github.com/lossyrob/simplex/issues/80). The [current CLI](../cli.md) handles projects, findings, portable evidence, publication of individual claims or [reviewed sets](../cli.md#publish-a-reviewed-set), navigation of recorded links and local build switching. See [installation and recovery](../cli.md#install-and-switch-local-builds) for the tested procedure and limits.

**A project is the unit of shared understanding.** It connects what people intend, what the evidence supports and what work remains. A project can span repositories, and the same repository can matter to several projects. Neither a checkout nor an agent session owns the project.

The [maintenance handoff](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20556984) distinguishes the store from the work of keeping it current. A restored store can faithfully reproduce a question that someone already answered in an issue. Checking for that answer belongs to maintenance. Installing the CLI does not start a watcher or assign anyone that responsibility.

Start locally with SQLite. For agents on different devices, configure PostgreSQL and give them the same project reference. With the investigator offline, each should be able to find the same reviewed account, inspect the evidence and leave a finding. After review, a third agent should be able to explain both readings without a transcript.

## What identifies a project?

| Concept | Example | Meaning |
| --- | --- | --- |
| Backend kind | SQLite or PostgreSQL | How Simplex stores and retrieves records. |
| Backend | One SQLite file or one PostgreSQL store | Holds any number of separate projects. |
| Profile | `lab` | A machine-local name and connection settings for a backend. Two machines can use different names for the same store. |
| Project | `catalog` | A name unique within the store and a durable UUID assigned at creation. Each project has its own reviewed head, evidence and contribution history. |
| Revision | R7 | An immutable reviewed account. A revision pin identifies the project UUID and revision. |
| View | R7 through event 42 | The reviewed account plus incoming material as of a particular cutoff. A view pin adds that cutoff to the revision pin. |

`shared` has no special meaning. In `simplex backend add lab ...`, `add` registers a profile named `lab` on this machine. It does not create a project, transfer data or grant access. Two agents share a project when their connections reach the same store and project, not when they pick the same profile name.

### Select the backend, then the project

These examples illustrate setup, not a commitment to the spelling of every command.

```sh
simplex project create playground
simplex backend add lab --postgres postgresql://user@db.example.org/simplex
simplex --backend lab project create catalog
simplex backend default lab
simplex project show catalog
```

On a fresh machine the first command initializes the per-user SQLite store and creates a project without a server. The next two register a connection and create a separate project in an already initialized PostgreSQL store. Registering a profile does not change the default. Choosing `lab` as the default lets the last command omit `--backend lab`. Another device can point its own default at that store and open `catalog` without creating it again.

- **Backend:** explicit selection, then `SIMPLEX_BACKEND`, then the configured default. Use implicit local SQLite only when none is selected. An unknown profile, unreachable database or missing project is an error, never a reason to fall back or create a project.
- **Project:** use a name or UUID in the selected backend. An explicit project overrides `SIMPLEX_PROJECT` for that invocation only. Otherwise ask for a project rather than guessing from the current directory. Agent instructions can supply the reference. No required prefix, repository TOML or machine-wide current project.
- **Handoff:** return the resolved name and UUID. Prefer the UUID for durable handoffs between configured machines. A UUID identifies a logical project, not a server or a particular restore. The optional [destination check](../cli.md#verify-a-project-destination) also checks the route before a project write. Reject a pin, cursor or retry bound to a different project. Never scan other profiles for a match.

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
2. **Upgrade.** Run `simplex upgrade --from <trusted-executable>`. Stage into a new directory, check the digest, target, `version` and `skill`, then atomically switch the launcher's current pointer. Serialize switches. Never replace a running executable. Reinstalling identical bytes is a no-op. On failure keep the previous selection.
3. **Rollback.** `simplex rollback` selects the previous verified build for new invocations. `simplex version` distinguishes the running build from the selected one. A binary switch does **not** roll back data. An incompatible client must refuse project operations and explain which versions are needed; offline diagnostics and rollback still work.

Separate database changes from binary installation. `simplex migrate` explicitly applies embedded migrations under a database lock, verifying checksums and recording the schema revision transactionally. Never migrate on read. Prefer additive changes that keep the previous client usable. Before an incompatible change, document backup, migration order, minimum client and recovery; do not promise binary rollback across that boundary. Test interrupted and repeated upgrades and replay a prior pin after migration.

Build locally on each machine from the agreed commit, or [verify a signed Mac build](../macos-signing.md) from a manually approved run on main. The installer's digest identifies the final executable bytes. Keychain authorization across builds is a separate check on the selected executable.

## Open a project on a second device

Configure an authorized connection once per machine. The PostgreSQL profile specifies the endpoint, database, TLS verification and a credential reference. Never put credentials in the project reference. The maintainer initializes the store, creates the project and loads the synthetic example once. The second device needs its own working connection and the project reference, not the seed, checkout or original conversation.

**Assume one trusted identity across sessions.** Record the local user for SQLite or the database principal for PostgreSQL, plus a run label for provenance. Shared credentials mean shared powers. Run labels are not isolation or independent corroboration. Many agents can investigate and prepare changes concurrently. The designated maintainer, a person or delegated agent, publishes one reviewed change at a time. This is a working agreement, not an enforced role boundary. No automatic alerts or authority to change product intent.

## What a returning agent sees

A [rebuilt summary once said no test was needed](../iterations/16-reopen.md) even though its source panel contained a correction. A new agent should not have to suspect a problem and search the inbox to learn that someone challenged the conclusion it is about to use.

| Reading | What to return |
| --- | --- |
| Current with outstanding challenges (default) | Show the latest reviewed account with linked pending challenges beside the affected claims, even in a short result. Show the count of unlinked pending reports and a way to inspect them separately. |
| Current reviewed only | Return the latest accepted account and its revision pin. Label the omission of incoming findings. |
| Historical | Replay the reviewed revision alone for a revision pin. For a view pin also reconstruct receipt states and links through that cutoff, without later corrections or dispositions. |

Capture the reviewed head and last committed event together in one consistent read. Keep the pin fixed across pages and evidence reads. An agent can compare two views of a record even if only the inbox changed. The cutoff says what was available, not what someone read or evaluated.

### Where a contribution might matter

A finding can arrive under a review URL. A maintainer later realizes it matters to a file, a release scenario and a test. [Suggest each connection](../cli.md#find-contributions-while-you-work) with a reason. Someone else may know the test takes a different path. They can challenge just that suggestion.

Keeping the dispute separate after publication depends on [which claim selects the suggestion](../cli.md#review-a-suggested-connection). Leave it pending or review it on a distinct claim about applicability. Every selecting claim continues to track objections to its inputs, including earlier unresolved replies and later withdrawals. Selecting a suggestion on the underlying proof with `no_change` makes that proof carry objections about relevance too.

The submitting client writes an ordinary schema 4 note. Its text is the reason. Its source is `commonbasis:relevance:v1:UUID:source:LOCATOR` or `commonbasis:relevance:v1:UUID:topic:LABEL`. The suffix is literal, including any colons. Reserve these locators on standalone notes without a source revision. A suggestion has its own account, run label, optional basis, request key, replies and review history. It adds one item to the pending queue. A corroboration or correction of the original would convey a different judgment and could affect review of its evidence.

This representation preserves the fields older clients use to retry or compute a review digest. They can read the locator as text. Any client can construct one, so it confers no trust. The writer checks the earlier receipt in the same project under the write lock. The reader resolves only an earlier local receipt. A dangling locator from an older client remains ordinary text. Suggestions never fetch their targets.

The query scans receipt rows in batches at one full view pin and retains thread membership through that event. A late reply can qualify the first hit. It loads complete threads for selected matches and returns the reviewed IDs for the same selector separately. This costs a scan per page, memory for membership and the selected threads, and the usual cost of reconstructing the reviewed account. The scan needs no index or model call. The CLI can record the selector and returned identities in [shared activity](../activity.md) in this store, separate from the project events. If repeated use makes scans or long threads costly, measure that separately from the effort of evaluating suggestions.

### An illustrative interaction

The spelling can change. A first client reads a project at R7 through event 40. It submits a sentence without finding a target. Another client finds it in the inbox and supplies a more precise challenge. Neither action changes R7.

```sh
simplex --project catalog note "One run used an older executable."
```

```json
{"project":"J1","receipt":"F1","event":41,"state":"pending","target":null}
```

```sh
simplex --project catalog inbox
simplex --project catalog note "The warm run reused the binary." --challenges execution --scope "warm run" --source run.log
simplex --project catalog browse
```

The last command illustrates a fresh client's ordinary starting point, without an ID or search term. Here is one result, with shortened identifiers:

```json
{
  "view":{"project":"J1","revision":"R7","through":42},
  "claim":{"id":"execution","reviewed":"The checks exercised this source.",
           "scope":"warm and cold runs","last_reviewed":"R6","carried_forward":true,
           "evidence":["E7"]},
  "challenges":[{"receipt":"F2","event":42,"state":"pending","scope":"warm run",
                 "report":"The warm run reused the binary.","source":"run.log"}],
  "work":["demo"],"open_check":"Identify the binary used by the warm run.",
  "unlinked_pending":{"count":1,"inspect":"inbox"}
}
```

The check was already open at R7. F2 challenges one part of the assessment; it neither disproves the claim nor verifies the cold run. F1 remains unlinked until someone makes the connection. Following `execution` in either direction should recover its sources and dependent work. An unchanged claim carried from R6 is not a fresh review at R7.

## What must survive a handoff?

Keep the following outcomes independent of command names and storage layout.

1. **Start without a search term.** A fresh client can find the project's intent, conditions, work and recorded gaps, including disconnected entries. It can follow links both ways to exact evidence, see scope, last review and coverage limits, and repeat the reading at the same pin. The reviewed revision and the cutoff for incoming findings are distinct. New arrivals must not rewrite old readings.
2. **Leave a sentence.** "Two demo jobs wrote to the same output file." The contributor can stop there. No lookup, tagging or evidence package is required. Keep the original wording and return a durable receipt. A peer can find the unlinked lead while the maintainer is offline and add "Both jobs name out.txt; overlap unknown." Keep both reports, even if the same identity submitted them. See the [handoff protocol](agent-protocol.md#leave-a-note) and [sample receipts](../../experiments/alignment/contributions.ndjson).
3. **Check the claim.** The maintainer recovers the configuration, selects the source revision, locator and passage, and checks what they establish. A shared path is supported; a collision is not established. Both receipts can be processed while the new condition, "Each demo reads its own output," remains open. Capture the disposition of each receipt, the judgment on each claim and the change to the plan separately.
4. **Recover both accounts.** A third client can inspect the new passage and review grounds at R1 without the inbox or source machine. It can reproduce R0, where the passage was absent. Record what changed, what still holds, what remains unknown and what would settle it. A read is not an evaluation. A correction alone does not clear a wait or interrupt an operator.

## Storage and failure rules

The [project history proposal](project-history.md) compares Git, relational stores, versioned databases and a hybrid. The working choice below is open for review. Keep two histories in one project: arrivals and reviewed revisions. Start with immutable snapshots of small records and links, sharing retained evidence by digest. The [same handoff cases](project-history.md#what-both-backends-must-demonstrate) apply to both stores. Their SQL, locking and migrations need not be identical. The [file examples](project.md) describe semantics, not a required schema.

| Logical records | Contract |
| --- | --- |
| `project`, `request` | Stable project UUID, store-local unique name, head and last event. Store operation, canonical input digest and committed response by project, actor and request UUID. |
| `receipt`, `event` | Stable receipt, original text, actor, run, client build, observed time if known, arrival time, reported basis pin if known, head at receipt and optional references. Append numbered events in commit order. Reading never consumes a finding. |
| `revision` | Project, revision, parent, reviewer, publication event, candidate digest, exact receipt and evidence versions considered, grounds and explanation. An inbox cutoff is not a list of evaluated findings. |
| `record`, `link` | Project, revision and stable ID; typed versioned body, label, scope, last review and evidence cutoff. Link endpoints exist in the same snapshot. Index both directions and text. Carrying a record forward does not refresh it. |
| `evidence` | Project-scoped SHA-256 and exact bytes. Source records retain locator, revision, selector and availability. Missing or ambiguous is not absent. |

Keep source, observation, evaluation, assessment, intent, condition, work and decision distinct. A single revision can retain competing interpretations, their evidence and an open question. Record the scope a condition requires separately from the scope actually tested. Link work to owners, prerequisites, waits and proof. Keep mentions separate from dependencies. Bind evaluations to exact inputs and [recheck](probes.md) when those inputs change.

Before fixing the link schema or hierarchy, revisit [when a relationship needs its own history](conditions.md#when-a-relationship-needs-its-own-history). The open question is whether a finding can challenge one guarantee on a dependency without challenging the others, not how many levels every component must have.

**Retry.** Make the request UUID recoverable before sending a contribution or publishing a revision. Check for a committed retry before stale-state checks. Identical input returns the original result. Changed input with the same key fails. Exclude run labels, transport metadata and client build from the input digest. Different keys preserve separate reports even if text matches.

**Hand off.** Save a new discovery explicitly as a pending finding with permitted evidence or an immutable reference, source pin, rationale and open question. Do not require this detail from ordinary contributors or automatically save a maintainer's workspace.

**Reconcile.** A finding or proposal starts pending. A maintainer can leave it awaiting evidence or close it with grounds for no change or incorporation. If one note says "the binary was stale; disable caching", the maintainer can identify the observation and proposed remedy separately under the original receipt. A preview names the parts it relies on. A withdrawal of just the remedy invalidates only previews using it. If the parts have not been distinguished, recheck the whole receipt rather than guess.

**Correct.** A correction gets its own receipt and advances the affected input's review version atomically. Before publication it invalidates a preview using that input; after publication it appears alongside the affected conclusion. Unlinked reports remain discoverable without blocking publication.

**Preview.** Keep the preview read-only with respect to project events. The CLI can save activity about the attempt, including proposed identifiers and a digest. Bind the preview digest to the project, base revision, selected input versions, proposed edits and explicitly supplied passage bytes by hash. Never implicitly read a file or fetch a link.

**Publish.** Serialize all project writes before checking current state: acquire the project row lock in PostgreSQL or start an immediate write transaction in SQLite. Allocate event numbers under that same lock. Check the retry key first, then verify the expected head, input versions, references and hashes. In that transaction record new evidence, reviewed changes, explanations and dispositions, advance the head and save the retry result. Enforce one successor per parent. On conflict require fresh review. Never silently rebase.

## First build and handback

1. **First shared handoff.** Start with a locked Rust build, basic CI, embedded guidance and schema versioning. On SQLite, create a project, leave a sentence and recover it after reopening. Immediately repeat against PostgreSQL: A submits an unlinked finding, B discovers it independently and adds contrary evidence, A recovers both. Use two devices with different profile names and verify the same project UUID. Do not wait for installer or graph work.
2. **Reviewed history.** On both stores, reject mismatched projects, stale publications and changed evidence after preview. Verify recovery after lost replies, interrupted transactions and migration retries.
3. **Use the knowledge.** Keep R7 fixed. Add a linked challenge and an unrelated note. A fresh client sees the challenge beside the claim and the unlinked count. The original view stays reproducible. After review, trace the narrower claim to affected work without changing an independent conclusion. Complete the [history cases](project-history.md#what-both-backends-must-demonstrate) on both stores, including the [Kafka distinction](../iterations/77-instance.md#when-the-record-grew) between missing history and deletion, using supplied observations rather than a Git integration.
4. **Harden local use.** Complete installation, direct upgrades and rollback. Test a failed switch and an old pin after migration. A local database is not a replica; before relying on it for unique evidence, demonstrate backup and restore. Portable export can follow.

Return the synthetic seed, build identities and short client transcripts. Note repeated investigation, evidence that could not be recovered, unresolved backlog and the effort of reconciliation. Use these observations to decide what deserves more structure. Discovering unrecorded dependencies and measuring better agent judgment remain research questions.

**Deferred beyond v0.** Membership administration, granular database permissions, provisioning automation and payload redaction. Before retaining real material, decide what may be stored and how to handle removal across notes, evidence and copies. Keep provenance separate from availability so a later reader can tell when replay is limited.
