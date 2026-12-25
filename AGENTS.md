If you’re working on experiments or research, read [experiments/README.md](experiments/README.md).

For research tooling, `python3 -B loop.py --source PATH --with-observations` is an optional way to check [recorded intent and related questions](docs/design/observability.md#starting-from-a-source) before choosing a design. Verify the sources and look beyond the recorded links.

If [automatic CI](.github/ci.py) might miss OS-specific behavior (paths, permissions, locking, processes),
label the PR `ci:windows` or `ci:macos`. Use `ci:full` if unsure.
