# A successful rollback that left the project unreadable

[Research period 5](../../factory/periods/05.md) · [Installation](https://github.com/lossyrob/simplex/pull/101) · [Named Windows connections](https://github.com/lossyrob/simplex/pull/105)

**After changing clients, read the intended project by UUID in the home that will actually be used.** We could switch back to the old binary, check its identity, open its guide and still fail to read an unrelated local project. Choosing SQLite explicitly made no difference.

The [older build](https://github.com/lossyrob/simplex/blob/c98da52e50570c6cde7a553cb32849d478b489ef/src/main.rs#L218-L254) loads the whole configuration before choosing the backend. Its [parser](https://github.com/lossyrob/simplex/blob/c98da52e50570c6cde7a553cb32849d478b489ef/src/config.rs#L35-L41) cannot read the [new profile variant](https://github.com/lossyrob/simplex/blob/2d94c1935fb6f2ed5f121d1ba4e4f8505f99feef/src/config.rs#L54-L66). The proposal warned about sharing a home. This test checks how far that warning reaches.

## What each operator could rely on

We installed `c98da52` on Apple Silicon, wrote a local note, upgraded to `2d94c19`, checked the same view, rolled back and selected the new build again. Both builds used schema 4. Both homes had the same kind of environment-backed PostgreSQL profile. In one we added a valid, unselected Windows reference by hand. Neither home needed a password.

| Observation | Original profile format | Plus the Windows reference |
| --- | --- | --- |
| New build reads original view | Yes | Yes |
| Rollback, selected digest, version and embedded guide | Pass | Pass |
| Old build reads the project with `--backend local` | Same view | Invalid config.toml |
| New build selected again | Same view | Same view |

The failure was reversible. The data remained readable under the compatible client. We did not provision a credential, connect to a server or test a real user's home. Neither the [Windows test report](https://github.com/lossyrob/simplex/pull/105#issuecomment-7881554744) nor this fixture establishes access from two physical machines.

The engineer deciding whether to use the newer build locally still needed a different check. In dedicated homes **without profiles**, the old client wrote a reviewed claim, a later challenge and retained evidence. The engineer restored an SQLite backup in an empty home. The new client read the same UUID, earlier view, current challenge, history and 24 evidence bytes after the source was removed. It added one note. After rollback the old client read that exact receipt and the pinned history. The new client could read the note again after reselection.

The first comparison incorrectly required the event count to stay fixed after the write. It stopped after 32 CLI calls. The corrected comparison required one additional event and kept the earlier reading fixed. It passed in 40 calls. These two attempts used the same [fixture pattern](https://github.com/lossyrob/simplex/blob/c98da52e50570c6cde7a553cb32849d478b489ef/tests/operations.py#L169-L201). The two operators could continue with the original installation and start separate profile-free projects with the new build.

## Reproduce the profile comparison

Use **standalone** trusted release executables built with `cargo build --release --locked` in separate clean Git worktrees at [c98da52](https://github.com/lossyrob/simplex/commit/c98da52e50570c6cde7a553cb32849d478b489ef) and [2d94c19](https://github.com/lossyrob/simplex/commit/2d94c1935fb6f2ed5f121d1ba4e4f8505f99feef). Use different target directories. Never supply an installed launcher or a selected copy from its versions directory. These revisions embed the checkout identity at build time.

```sh
python3 -B experiments/replay/maintenance/switched.py \
  /path/to/old/target/release/simplex \
  /path/to/new/target/release/simplex
```

The [replay](switched.py) isolates each case in a temporary home and prints one JSON result per case. A mismatch stops the run. It covers the table above. The engineer's separate restore and new-write check and the agents' decisions are recorded observations.

Our first offline build lacked a locked dependency. After fetching it the default SDK produced a linker error. Both clean release builds used Rust 1.95.0 and the installed macOS 26.5 SDK for those commands only.

## The installation behind a replay

In review, supplying a launcher from a disposable installation let the first case switch that **other** installation. An installed CLI [finds the installation by executable location](https://github.com/lossyrob/simplex/blob/c98da52e50570c6cde7a553cb32849d478b489ef/src/install.rs#L106-L137). Changing `SIMPLEX_HOME` only isolated the data. We had used standalone binaries in the original comparison.

The replay now rejects installation paths, copies both inputs under neutral names into the private trial home before running either, requires clean standalone identities and checks the returned launcher directory. This issue was in the experimental caller. No change to how the CLI locates its installation is proposed.

An independent macOS check rejected seven unsuitable input pairs, including symlinks to installed paths and reversed builds. The external disposable installations had identical file lists and digests afterward. The two standalone cases reproduced the original output exactly. We did not run this isolation check on Windows.
