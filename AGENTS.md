Start with [the current decision](NEXT.md) and the live issue and review. The [project handoff](docs/current-work.md) names the owner and the check that could change. At planning, a material change, review and handoff, [check the work against the promise](docs/maintenance-practice.md#keep-the-handoff-current). Keep the original reason and any correction reachable from the receiving work.

If you’re working on experiments or research, read [experiments/README.md](experiments/README.md).

Before committing to a plan, design, implementation or review that could change a project guarantee, [ask a specialist](docs/asking.md) about the choice while it is still open. A decision alone is enough. On a routine lookup, go straight to the source. When the service is unavailable or you decline, keep working from authorized evidence and flag any consequential uncertainty. If a finding could change someone else's check, offer a sentence and its source or a draft. Use only the granted project channel. A lookup requires no contribution.

For research tooling, `python3 -B loop.py --source PATH --with-observations` is an optional way to check [recorded intent and related questions](docs/design/observability.md#starting-from-a-source) before choosing a design. Verify the sources and look beyond the recorded links.

[Automatic CI](.github/ci.py) checks the project on every change. Native changes run on Linux. Sensitive paths, Windows hints and native changes on main or the merge queue also run on Windows. Add `ci:windows` if the selector might miss a Windows risk.

Hosted Mac checks are opt-in. Prefer a local check for Mac behavior when available. Add `ci:macos` to the PR when you need a hosted Mac, for example to check Keychain, packaging or a Mac-specific build. Use `ci:full` or a manual CI run to request all three platforms. A PR label applies to that PR only.
