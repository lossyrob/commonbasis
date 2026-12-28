# Rehearse a managed upgrade and rollback

Start with two **already trusted, local standalone executables** and their independently verified full commits and file SHA-256 digests. Use distinct builds for the same native target and schema 4. Both must support the two [managed command names](cli.md#install-and-switch-local-builds). The candidate must support [discovery](discovery.md). Keep the files outside `simplex-install`. The tool rejects the separate [development channel](development.md).

From the repository root, substitute the six values below. On Windows use `python -B` and absolute paths to the two `.exe` files.

```sh
python3 -B tools/rc_rehearsal.py --previous "PREVIOUS_PATH" --previous-commit PREVIOUS_COMMIT --previous-sha256 PREVIOUS_SHA256 --candidate "CANDIDATE_PATH" --candidate-commit CANDIDATE_COMMIT --candidate-sha256 CANDIDATE_SHA256
```

The tool checks both digests before executing either file. It uses a temporary home, a fresh SQLite project and a private environment. It installs the predecessor, retains a report and removes its original attachment file. It upgrades through `commonbasis`, adds a topic suggestion and checks that the route to the report appears only at the later pin. It rolls back through `simplex`. At each stage both names must report the expected build and selection and recover the pinned view and bytes. After rollback the predecessor must also recover the candidate’s suggestion receipt.

Save the single JSON result on success. Its pins and receipt IDs refer to the discarded synthetic project. Any failure exits nonzero. This checks only those bytes on this host. Signing, credential access, shared stores and migrations need separate verification. Run `python3 -B tests/test_rc_rehearsal.py` to check the input and rollback guards without executing a client.
