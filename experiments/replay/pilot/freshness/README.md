# Rebuilding is sufficient for this Kafka demo

Keep the Kafka DELETE demo's original per-run Rust build. It sends the current candidate to the JVM check and avoids the shared executable. In the warm runner measurements, a content mapping saved about 0.20 seconds per invocation before Gradle. That buys little here. If a larger helper makes a cache worthwhile, use a build input key and bind it to the bytes of the executable that will run. A note can direct a reviewer to run the fresh check. The result depends on the reviewer following it.

## What ran

We reconstructed the archived `ua` fork at `c44e27cb43876f9d1cf0a21b35c6e6331a506129` from the local public Apache Kafka base `923f940abc5191117a42706a152da4b1fd95b1a2` and the two existing replay patches. The experiment uses the actual fork's Rust program, Bash runner and Java consumer. The local fork additions and change to build behavior are research fixtures.

The Driver explicitly launched GPT-6.2 Sol at medium reasoning effort to design and run this comparison. There was no new worker trial or blind judging.

The capture experiment ran the runner 68 times. Its substitute Gradle wrapper copied the actual `plans.properties` to the disposable lab and exited 42. All 68 reached the capture hook and matched the expected output. Of those runs, fresh compiled 17 times, reuse 2, source key 5 and source plus binary 6. We compiled one independent mutant for the replacement. The original `run.sh` compiles each time in a run-specific scratch directory. Cached reuse follows the [previous study](../../../../docs/iterations/77-instance.md)'s path and executable-exists condition. The other two variants store the last compiled source digest, then either compare the source alone or compare it and the on-disk executable. A miss rebuilds automatically. All variants used the same compiler and flags.

| Condition | Fresh scratch | Advisory with cached runner | Source key | Source and binary mapping |
| --- | --- | --- | --- | --- |
| Exact `keep` → `remove` absent-case mutation | `remove` | **Stale `keep`** | `remove` | `remove` |
| Restored correct source read, then fixed-path executable replaced by the independently built mutant | `keep`, scratch path | **Wrong `remove`** | **Wrong `remove`** | `keep`, repaired |
| Harmless source change to invalid-arity usage text | Both demo plans unchanged, rebuilt | Both unchanged, old diagnostic retained | Both unchanged, rebuilt, new diagnostic | Both unchanged, rebuilt, new diagnostic |
| Edit to the handoff prose | Both unchanged, rebuilt | Both unchanged, reused | Both unchanged, reused | Both unchanged, reused |
| Executable missing | Both correct, rebuilt | Both correct, rebuilt | Both correct, rebuilt | Both correct, rebuilt |

The present case printed `remove` in every captured run. For the replacement I first restored correct source and checked its contents, then replaced the fixed executable in each reuse variant before invoking its runner. The fresh variant uses its own scratch executable. The source-only key sorted the source-edit case correctly, then missed this distinct replacement. The advisory under comparison is “Run the original runner from the current source in a disposable checkout before using the DELETE result.” The reuse column models continuing with the cached command after inspecting the source. Following a specific advisory to use the original fresh command is the fresh column. This study records both actions and gives no estimate of how often a person follows a note.

The harmless change is real Rust behavior outside the demo's two valid calls. Both cache mappings rebuilt conservatively on it, without treating unchanged demo output as a new problem. Both also avoided the rebuild on prose alone. These observations set a bound on the mechanism's local behavior. They do not estimate how often engineers make these edits.

## Offline JVM confirmation

We ran the actual Gradle check with the cached JDK 17 image and Gradle 9.7.1. The Java assertions distinguished the reused stale executable from fresh and repaired builds. For each failure, the XML contained all three expected cases, no skipped cases and only the expected absent-case assertion failure for the unnecessary removal. Each passing XML had both expected named observations and all three passing cases. The [run times](evidence/jvm.out) and [JUnit results](evidence/results.json) retain each outcome and the exact failure messages. Host logs and stack traces stay local.

- Original source populated the reused executable and passed.
- With the exact mutation, advisory/unfollowed reuse still passed all three checks.
- Fresh scratch compilation surfaced the absent-case failure.
- Source-and-executable mapping repaired the reused artifact and surfaced the same failure.
- Restoring the source through the mapping passed again.

The JVM checks were run serially on the same disposable checkout. The warm Gradle runs cannot isolate the cache's time saving. The replacement and harmless cases were exercised at the plans capture boundary.

## Measured overhead

| Strategy | Median warm runner, seconds | Range, seconds | Warm timed calls |
| --- | ---: | ---: | ---: |
| Fresh scratch | 0.275 | 0.241–0.293 | 9 |
| Advisory with cached runner | 0.031 | 0.031–0.034 | 9 |
| Source key | 0.075 | 0.074–0.079 | 9 |
| Source and binary mapping | 0.074 | 0.073–0.081 | 9 |

Wall time includes the real shell runner, both Rust invocations and the local capture stub. Strategy timings were sequential and grouped, on one host. The source was 1,187 bytes and the observed mapped executable was 490,872 bytes. The mapping used a 129-byte stamp and a Python process. The small apparent timing difference between the two content methods is within the observed ranges. The probe script includes reconstruction, mutations, assertions and timing. Its total size does not represent production implementation cost. Persisting the mapping would add an input inventory, toolchain change handling and rules for replacing or invalidating cached artifacts. Maintaining an advisory would add a human review and follow-through step. Neither integration cost nor reading time was measured.

Host was arm64 macOS 26.7.1, build 25G241, with Python 3.9.6, Git 2.40.1, rustc 1.96.0 `ac68faa20`, Apple clang 21.0.0 and macOS 26.5 SDK. There were four setup attempts that did not complete an experiment. Three encountered the incompatible SDK 27 linker defaults, including the first JVM launch. One reached the Bash capture twice, then stopped on my incorrect location for the handoff document. I corrected the location to `product/handoff.md`. The initial Docker image inspection hit the sandbox socket denial. Approval for the cached offline image and for the offline run resolved it. No image pull or networked Gradle task.

## Boundaries and decision

This is a local serial check. The mapping assumes no further write to the executable between validation and execution. It does not coordinate concurrent builds or bind toolchain changes, dependencies or flags. It would need more than the two digests if those inputs could vary. It says nothing about the JVM's separate shared `plans.properties` or XML files under concurrent use. Fresh scratch builds remove the stable executable as a source of confusion while leaving that separate concurrency question open.

This case supports fixing the runner locally and retiring the specific stale-executable warning once the command is verified. Keep the option to record the underlying commitment if there are independently maintained consumers beyond the runner's control. The result concerns a known invariant at an observable enforcement point. It does not settle whether a record helps workers discover an obligation distributed across different owners or repositories. Reconsider caching if measurements show that compiler cost dominated repeated verification under the real workload.

## Reproduction

From this directory use a disposable copy of the scripts. Set `kafka` to an absolute local checkout at the pinned base and `warmed_gradle_home` to an absolute path with the [prior JVM study](../../kafka/fork/histories/)'s dependencies. For the runner-only experiment, stop after `run.py`. Use SDK 26.5 on the original Mac. Set SDKROOT to a suitable installed SDK on other Macs.

```sh
fork=$(cd ../../kafka/fork && pwd)
lab=$(mktemp -d)
cp run.py jvm.py "$lab/"
cd "$lab"
# On the original Mac, export SDKROOT=/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk
python3 -B run.py "$kafka" "$fork" next-capture
python3 -B jvm.py "$kafka" "$fork" "$warmed_gradle_home" next-jvm
```

The JVM script requires the local wrapper JAR, warmed Gradle dependencies and the cached JDK image. Its wrapper uses `--network=none`, `--pull never` and local disposable mounts. [Capture rows](run-4.csv).
