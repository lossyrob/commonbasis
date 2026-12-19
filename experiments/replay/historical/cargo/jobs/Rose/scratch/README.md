Run from the checkout root with the supplied wrappers. Some commands are expected to fail as described in [review.md](../review.md). All dependencies are local paths.

```sh
export __CARGO_TEST_CHANNEL_OVERRIDE_DO_NOT_USE_THIS=nightly
for implementation in base proposal
do
  "./$implementation" run -Z bindeps --manifest-path scratch/targeted/Cargo.toml
  "./$implementation" run -Z bindeps --manifest-path scratch/targeted/Cargo.toml -F tool
  "./$implementation" tree -Z bindeps --manifest-path scratch/targeted/Cargo.toml -F tool
  "./$implementation" build --manifest-path scratch/optional-macro/Cargo.toml
  "./$implementation" build --manifest-path scratch/optional-macro/Cargo.toml -F macro-impl
  "./$implementation" build -Z unstable-options --unit-graph \
    --manifest-path scratch/host-edge/Cargo.toml | python3 -c '
import json, sys
units = json.load(sys.stdin)["units"]
for unit in units:
    if unit["target"]["name"] == "bridge":
        print(unit["features"], [units[dep["index"]]["target"]["name"]
                                 for dep in unit["dependencies"]])
'
done
```

The last command prints feature names and dependency target names for each `bridge` unit. Expect `[] []` for the host unit with base and `[] ['leaf']` with proposal. Both report `['default', 'leaf'] ['leaf']` for the normal unit.
