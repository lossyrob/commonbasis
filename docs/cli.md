# Share a finding with another agent

The first Rust CLI stores **pending findings**. One client can submit a sentence, another can discover it without a receipt ID, and both can read the original and a challenge. Reading never consumes a note. This build does not evaluate evidence, publish reviewed revisions, send notifications or synchronize stores.

Use synthetic examples or material approved for the selected store. All participants using one login share its access. Run labels distinguish sessions, not independent witnesses. Notes persist; there is no redaction command.

## Try it locally

With rustup and a native linker, build from the repository root. The toolchain and crate versions are pinned. Use `target/release/simplex` on Unix or `.\target\release\simplex.exe` in PowerShell wherever the examples say `simplex`.

```sh
cargo build --release --locked
simplex version
simplex skill
simplex project create playground
simplex --project playground note "The inventory lists A and B."
simplex --project playground view
```

On first use without a profile, `project create` initializes a per-user SQLite database. Use `simplex project show playground` to recover the project UUID. For a throwaway store set `SIMPLEX_HOME` to an absolute, empty directory before starting. The default is `.simplex` under your home directory. Do not place this directory in a repository or sync it between machines.

Commands return JSON (`format: 1`) except for help and the embedded guides. Store errors exit nonzero. `note` prints the project and request UUIDs to stderr before attempting the write. A successful result on stdout includes the receipt UUID, project event number, actor, run label, client build digest, receipt time and original finding. The source and revision are optional locators: the command does not read the named file.

New receipts record `received_at` at insertion in UTC, for example `2026-12-19T20:31:29.648Z`. Earlier development builds used database-specific timestamps. Retrying a submission returns its original timestamp. Use `event`, not wall-clock time, to order findings within a project.

## Two clients, one project

Build on each machine. Use an existing disposable PostgreSQL database with a trusted TLS certificate. Configure each machine locally; the names `lab` and `team` are arbitrary. Supply the password through `SIMPLEX_PG_PASSWORD` or name a different environment variable with `--password-env`. The URL must name a user, host and database, with no password, query or fragment. Use `--ca-cert PATH` for a private certificate authority. Hostname verification is required.

**Maintainer on A:** `migrate` creates the intake tables in the current schema and checks the embedded migration on subsequent runs. It does not provision a server, database or users.

```sh
simplex backend add lab --postgres postgresql://user@db.example.org/simplex
simplex --backend lab migrate
simplex --backend lab project create catalog
simplex --backend lab --project catalog note "The preview inventory lists A and B." --run A
```

**B:** use A's project UUID in place of `PROJECT`. Find the first receipt in the inbox, then use its `receipt` value in place of `FIRST`.

```sh
simplex backend add team --postgres postgresql://user@db.example.org/simplex
simplex --backend team project show PROJECT
simplex --backend team --project PROJECT inbox
simplex --backend team --project PROJECT note "A second enrollment path also lists C." --challenges FIRST --source inventory.txt --revision demo-2 --run B
```

**Back on A:** `simplex --backend lab --project PROJECT` shows the original alongside B's challenge. B's `finding.relation.challenges` points to the first UUID. `--corroborates` and `--corrects` also point to earlier receipts in the same project. None of these links settles the issue.

## Revisit a finding

Start with `simplex view` or omit the command with a project selected. Each thread contains the original and all its linked replies, including replies to replies, through the returned event cutoff. Threads with recent activity come first. `view --limit 1` returns one whole thread, not one receipt. Use `view ID` with any receipt in a thread to see it in context. `unlinked_pending` counts standalone reports across the project at that cutoff; inspect them in the view or inbox. Simplex does not infer relevance from text.

For example, if a third report challenges the first and the second is unrelated, a fresh view shows events 1 and 3 together and leaves 2 separate. A scan started through event 2 still excludes 3. Continue a view with `view --cursor CURSOR`; start a new one to pick up later reports. The original `receipt ID` and a submission retry remain unchanged. Use `inbox` for the chronological record. View and inbox cursors are not interchangeable.

- **Selection:** `--backend` overrides `SIMPLEX_BACKEND`, then the default set by `simplex backend default NAME`. Use `local` for SQLite. `simplex backend list` shows registered names. `--project` overrides `SIMPLEX_PROJECT`; a name is local to a store. Missing projects and unknown profiles fail instead of falling back. `SIMPLEX_RUN` supplies a label unless `--run` is set; otherwise the CLI generates one.
- **Recovery:** after a lost reply use the original project UUID and `receipt --request KEY`. If needed repeat the identical `note` with `--request KEY` under the same actor and project UUID. The original receipt is returned even if the run label changes. Changed content conflicts. A new key is a separate report. `receipt FIRST` looks up a receipt directly.
- **Paging:** `inbox --limit 10` returns a `through` cutoff and a `next_cursor`. Pass the cursor to `inbox --cursor CURSOR` until it is null. To find later submissions, start another scan with `inbox --after THROUGH`. Keep the same project UUID throughout.

## Check the handoff

`cargo test --locked` runs the local command tests. With Python 3 and Docker, `python3 -B tests/postgres.py` (Windows: `python -B tests\postgres.py`) runs the contract against SQLite and a disposable TLS PostgreSQL 16 container. It generates test credentials, publishes only a loopback port, verifies that PostgreSQL received the findings and stops the container. No existing project is needed.

### First result and limits

At `1b07cbd`, separately compiled Windows and Linux clients used different profile names and no shared Simplex files. A submitted the inventory note, B found it and challenged it, then B retried A's original request under the same database principal. Both clients read the same two receipts. The command tests also exercised competing writers, lost replies, cross-project references and a page read across a new arrival.

This used a Windows host and an isolated Linux container on **one physical machine**. It verifies the TCP and TLS handoff, not routing between separate devices, a hosted deployment or use with real project data. A local SQLite file is not a backup or a replica.

The [earlier collaboration proposal](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20520465) was taken up in [Discussion #79](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20522693). This result covers intake only. The [design](design/shared-project.md) keeps review and adoption separate.
