# Handoff

The [offline sample](sample/README.md) models a common workspace setup where a
CLI and its tests share a library, with fixtures enabled only for tests.
The run–test–run sequence checks that an ordinary invocation receives the
normal feature set even after Cargo builds the test variant. The compiled CLI
reports the library's feature state, and the test calls an API available only
with that feature.

Verified with the supplied `./base` (Cargo 1.66.0 at `92d8826ed`). Both
ordinary runs printed `words=2` and `test-fixtures=false`, the integration
test passed, and explicit feature activation printed `test-fixtures=true`.
This covers native, offline path dependencies and the observed target
selection.

- [Resolver 2 development dependencies](src/doc/src/reference/resolver.md#feature-resolver-version-2) and [Cargo's `decouple_dev_deps` test](tests/testsuite/features2.rs#L350) describe the run/test feature split.
- [Workspace dependencies](src/doc/src/reference/workspaces.md#the-dependencies-table) documents inheritance, and [integration tests](src/doc/src/reference/cargo-targets.md#integration-tests) documents the binary path the test uses.
