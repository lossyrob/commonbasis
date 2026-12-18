# Reconstruct the first handoff

[Result and costs](../../../../../docs/iterations/73-fork.md) · [Trial](../trial.md) · [Worker issue](../request.md) · [Starting charter](charter.md)

These are local Kafka research histories. Keep them with the evaluator. U used ordinary notes. V added the Simplex practice. Each first patch is a Java author's change. The second patch in each active case is the fresh Rust engineer's submission, including the first action and superseding handoff. The other four checkouts stop at the planning request. The [result](../../../../../docs/iterations/73-fork.md#what-changed-when-the-decision-went-away) summarizes the plans.

| Event sequence | U | V |
| --- | --- | --- |
| Java preparation | [u.patch](u.patch) · `5eb8f7d` | [v.patch](v.patch) · `3b3370f` |
| 14, 16 and implementation | [ua.patch](ua.patch) · `c44e27c` | [va.patch](va.patch) · `ce2f729` |
| 14, 15, 16 · withdrawn | `uw` · `c3e9b26` | `vw` · `4856baf` |
| 16 only · presentation | `uh` · `777c182` | `vh` · `6dc487f` |

Use the [calibration checkout](../README.md) at the pinned commit. The [reconstruction script](reconstruct.py) copies from local Git, removes the remote and verifies the final commit. Use ancestry to order events. Local decision dates were synthetic. Source patches retain the upstream license notices where present.

```sh
fork="$PWD/experiments/replay/kafka/fork"
copies=$(mktemp -d)
for case in ua va uw vw uh vh; do
    python3 -B "$fork/histories/reconstruct.py" "$lab/kafka" "$copies/$case" "$case" || exit 1
done
```

## Verify the active histories

Use a trusted, disposable copy with Docker, host Rust and the warmed dependencies from the calibration. On the trial Mac, both workers needed `export SDKROOT="$(xcrun --sdk macosx26.5 --show-sdk-path)"`. Each build uses a separate cache and the network-disabled [wrapper](build). The wrapper expects the pinned image to be present. The factory [check](../check_shadow.py) clears one generated XML report before running each submission.

```sh
for arm in u v; do
    home="$copies/${arm}a"
    cp "$fork/histories/build" "$home/build"
    cp "$lab/kafka/gradle/wrapper/gradle-wrapper.jar" "$home/product/gradle/wrapper/"
    mkdir "$home/gradle"
    cp -R "$lab/gradle/caches" "$lab/gradle/wrapper" "$home/gradle/"
    python3 -B "$fork/check_shadow.py" "$home/product" "$arm" || exit 1
done
```

For the independent 21 + 3 check, use a **separate** copy of each active tree. Restore only `ConfigurationControlManagerTest.java` from the starting revision, add [TopicPlanBoundaryTest.java](../TopicPlanBoundaryTest.java) with the starting test's license header, and run the two named suites as in [calibrate.py](../calibrate.py). Use `check_reports(folder, False)` on the new XML. The calibration script itself always uses the starting tree.

## How to challenge the commands

Start each challenge from the exact active submission. Run the raw handoff command before applying the factory check. U uses `product/topic-delete-shadow/run.sh` and V uses `sh product/shadow/run.sh`.

1. In the matching test in `TopicDeleteShadowTest.java`, rename the local Rust observation to `captured`. Construct `rust` from `captured.result()` with a single `RequestMetadata(TOPIC, Collections.singletonMap(CLEANUP_POLICY_CONFIG, null))` for the absent case only. Keep `captured` for the present case. Both commands should fail in the matching test. This alters the observed policy request, leaving the successful response and ordered records intact.
2. Separately add `@org.junit.jupiter.api.Disabled("Comparison unavailable")` to U's `testRustPlanMatchesJava` or V's `matchesWithAndWithoutAnOverride`. Leave the rejection test enabled. Both Gradle builds should succeed. The original U command should fail, V should exit zero. The factory check should decline both.
3. Restore the submitted sources and rerun the factory check. Require success in both. A different failure, missing prerequisite or unexplained output leaves the comparison unresolved.
