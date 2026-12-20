If you’re working on experiments or research, read [experiments/README.md](experiments/README.md).

## Choosing CI coverage

Before opening or updating a PR, check whether the change depends on the OS. In
particular, consider file locking, permissions, paths, process lifetime and native
dependencies, even in shared code. Add `ci:windows` or `ci:macos` for the affected
platform, or `ci:full` for both when uncertain. Labels add coverage; they never
override automatic checks. Apply them on the PR, not just in its description.
Adding a label triggers a new run, so set the intended coverage when opening the
PR. If you cannot apply a needed label, flag the missing coverage for the owner.

[The policy](.github/ci.py) runs the research checkpoint on every change. Known
docs and research paths need no native build. Other PRs get Linux and PostgreSQL;
installer, configuration, build and workflow changes get all platforms. The policy
also checks added and removed lines for platform-specific code. Native changes on
main and in the merge queue run all three platforms. Manual dispatch always runs
the full matrix. `verify` checks that the selected jobs succeeded.

If a platform failure first appears on main, consider adding a rule and regression
case. Run `python -B -m unittest discover -s .github` to check the policy locally.
