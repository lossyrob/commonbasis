If you’re working on experiments or research, read [experiments/README.md](experiments/README.md).

Before choosing a change to a file, try `python3 -B loop.py --source PATH --with-observations` for [recorded intent and related checks](docs/design/observability.md#starting-from-a-source). Verify the sources and look beyond the recorded links.

If [automatic CI](.github/ci.py) might miss OS-specific behavior (paths, permissions, locking, processes),
label the PR `ci:windows` or `ci:macos`. Use `ci:full` if unsure.
