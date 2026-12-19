# Offline Cargo smoke check

This two-crate workspace pairs a word-count CLI with a shared library. The CLI
inherits the library's local path from the workspace. Its integration test
enables a fixture API on that same library through a dev-dependency. The CLI
prints whether the library has the fixture feature so the check can detect
feature leakage in the executable that actually runs.

From the checkout root, run these commands in order with the same target
directory. When checking another Cargo build, substitute its executable for
`./base` and use a fresh target directory for that build.

```sh
./base run --offline --quiet --manifest-path sample/Cargo.toml -p atlas-word-count -- 'red blue'
./base test --offline --manifest-path sample/Cargo.toml -p atlas-word-count --test counts_fixture
./base run --offline --quiet --manifest-path sample/Cargo.toml -p atlas-word-count -- 'red blue'
```

Both ordinary runs must exit successfully and print:

```text
words=2
test-fixtures=false
```

The middle command must report one passing test. It uses the fixture-only API
to supply text to Cargo's integration-test executable of the CLI and asserts
that it prints `words=3` and `test-fixtures=true`. Repeating the ordinary run
after testing also checks for accidental reuse of the feature-enabled binary.

As a variation, explicitly enable the library feature for an ordinary run:

```sh
./base run --offline --quiet --manifest-path sample/Cargo.toml -p atlas-word-count --features atlas-word-tools/test-fixtures -- 'red blue'
```

The word count stays at two and `test-fixtures=true` confirms that the
diagnostic responds when the feature is requested explicitly.

A pass exercises workspace path inheritance, resolver 2's dev-dependency
feature handling, and integration-test binary discovery on the native
toolchain. The project uses the standard library. Registry resolution,
cross-compilation, build scripts, and release profiles are outside this check.
Cargo creates a lockfile when first run. The sample is distributed as source.
