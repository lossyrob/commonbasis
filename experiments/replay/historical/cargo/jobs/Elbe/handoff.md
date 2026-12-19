# Triage Cargo feature selection

Start with the reporter's exact command, working directory, root and member manifests, `Cargo.lock`, `cargo -V`, host and requested target. Record package selection (`-p`, `--workspace`, default members), target selection (`--lib`, `--tests`, etc.) and feature flags. Identify the dependency by name, version and source, and ask which compilation should have had the feature. A package can appear in the lockfile, in a dependency graph and in several compilation units with different features. Cargo resolves the lockfile as if all workspace members' features were enabled, so a locked optional package may be absent from this build. If resolution fails on a missing feature, compare the requested feature with the declarations on versions allowed by the dependency constraint. [Resolver reference](src/doc/src/reference/resolver.md#features) · [Resolution entry point](src/cargo/ops/resolve.rs)

## What changes the result

- Features are additive within a unification group. `--no-default-features` suppresses the automatic request for a selected package's default. `default-features = false` suppresses that request on one dependency edge. Another edge or explicit request can still add it. `--all-features` applies to selected packages. Selected workspace members can unify shared dependency features. Compare separate invocations to isolate them. Check the root's resolver setting. A 2021 root package defaults to resolver 2, and a virtual root defaults to 1 unless it sets `[workspace] resolver = "2"`. Resolver 2 applies feature flags to selected members. Resolver 1 commonly uses the current package, with exceptions for virtual manifests and qualified member features. [Feature flags](src/doc/src/reference/features.md#command-line-feature-options) · [Workspace selection code](src/cargo/core/workspace.rs)
- Resolver 2 separates build-dependency and proc-macro features from normal dependency features, excludes features from inactive platform edges, and includes dev features when the invocation builds dev targets that need them. Resolver 1 merges these feature requests more broadly. A Rust `cfg(feature = "x")` reads the feature of the current crate. A manifest platform table selects by platform. Use an optional dependency to make dependency inclusion depend on a feature. Check `required-features` if a bin, example, test or bench is missing. It gates the target and activates no features. [Resolver 2 rules](src/doc/src/reference/resolver.md#feature-resolver-version-2) · [Platform dependencies](src/doc/src/reference/specifying-dependencies.md#platform-specific-dependencies) · [Target gating](src/doc/src/reference/cargo-targets.md#the-required-features-field)
- Use the dependency key from the manifest, including any rename. `dep:addon` activates an optional dependency and suppresses its implicit same-name feature. Users select the containing feature on the CLI. `addon/mark` requests the child feature and activates an optional edge. `addon?/mark` forwards only when another request activates that edge. Start with `FeatureValue` and `build_feature_map` for parsing, implicit features and validation. Follow `FeatureResolver::activate_dep_feature` and `activate_dependency` for weak forwarding. [Manifest rules](src/doc/src/reference/features.md#optional-dependencies) · [Feature map](src/cargo/core/summary.rs) · [Feature resolver](src/cargo/core/resolver/features.rs)

## Evidence to collect

Use the same manifest, package selection, platform and feature flags for comparisons. Start with `cargo tree -e features -i name@version` to find incoming requests. For a plain build, use `-e features,no-dev` or `-e normal,build -f '{p} [{f}]'`. By default tree includes dev edges. `--target all` broadens the graph and `(*)` marks a subtree already displayed. Tree approximates the build. In this checkout, `cargo metadata --format-version 1` gives declarations in `packages[].features` and a workspace-wide package graph in `resolve.nodes`. Even with `--filter-platform`, node features come from the coarser targeted resolve and can include features absent from actual units. For the affected build, repeat the exact command with `-vv` and a fresh target dir to capture each rustc `--cfg 'feature="…"'` and its `--extern` paths, or inspect `compiler-artifact` records from `--message-format=json` for package, target, filenames, features and `fresh`. Build scripts see `CARGO_FEATURE_*` for their package. [Tree options](src/doc/man/cargo-tree.md) · [Metadata implementation](src/cargo/ops/cargo_output_metadata.rs) · [Compiler flags](src/cargo/core/compiler/mod.rs#L1039) · [Artifact JSON](src/doc/src/reference/external-tools.md#artifact-messages)

## Small reproduction

Use three path packages with empty `src/lib.rs` files. Give the root `selection` version `0.1.0`, edition `2021` and `resolver = "2"` in `[package]`, plus a `build.rs` with `fn main() {}` so it uses its build dependencies. Use this in the root manifest.

```toml
[dependencies]
shared = { path = "shared", default-features = false }
addon = { package = "extra", path = "extra", optional = true }

[build-dependencies]
shared = { path = "shared", features = ["host"] }

[dev-dependencies]
shared = { path = "shared", default-features = false, features = ["dev"] }

[target.'cfg(windows)'.dependencies]
shared = { path = "shared", default-features = false, features = ["win"] }

[features]
forward = ["addon?/mark"]
with-addon = ["dep:addon"]
```

Give each child a `[package]` with its directory name and version `0.1.0`. In `shared`, declare `default`, `host`, `dev`, and `win` as empty features. In `extra`, declare `mark = []`. With the fixture under `scratch/selection`, run from the checkout root.

```sh
p=scratch/selection/Cargo.toml
CARGO_TARGET_DIR="$PWD/scratch/selection/out" ./base check --manifest-path "$p" -vv --features forward
./base tree --manifest-path "$p" -e normal,build -f '{p} [{f}]' --features forward
./base metadata --manifest-path "$p" --format-version 1 --filter-platform aarch64-apple-darwin --features forward
```

On this checkout (`92d8826ed`, Cargo 1.66.0), `check` gave `shared` zero features in the library's copy and `default,host` in the build script's copy. Adding `--tests` added `dev` to the library's copy. A resolver 1 copy instead gave both copies `default,dev,host,win` on the same host. With resolver 2, `forward` alone left `extra` uncompiled even though it appeared in the lockfile and the filtered metadata listed it with `mark`. `with-addon` alone compiled `extra` without `mark`. Both flags compiled it with `mark`.

For adjacent cases, read `decouple_host_deps`, `decouple_dev_deps` and `inactivate_targets` in [features2.rs](tests/testsuite/features2.rs), `deferred` in [weak_dep_features.rs](tests/testsuite/weak_dep_features.rs), and `features_enables_inactive_target` in [tree_graph_features.rs](tests/testsuite/tree_graph_features.rs). For a skipped bin, see `test_skips_compiling_bin_with_missing_required_features` in [required_features.rs](tests/testsuite/required_features.rs). The local run covered native path dependencies. For a registry, proc-macro or cross-target report, keep the verdict provisional until you match the reporter's version, graph and build command.
