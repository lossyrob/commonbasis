# Running the Kafka product fork

[Operator issue #73](https://github.com/lossyrob/simplex/issues/73) · [Worker request](request.md) · [Personal research](https://github.com/lossyrob/simplex/discussions/40)

**Can another engineer pick up a partly finished extraction and change the right work when the product changes?** [Two fresh engineers did](../../../../docs/iterations/73-fork.md). Both followed an explicit new requirement. In one history the build could succeed even if the comparison never ran. We adopted a check from the ordinary workflow and [retested both histories](histories/README.md).

**What if the requirement stays fixed and a proposed change breaks the comparison?** [Both reviewers anticipated the break](../../../../docs/iterations/75-incoming.md). The [incoming-change replay](incoming/README.md) also shows why running every named test can still miss a wrong plan. For new work on the ordinary DELETE pilot, [check the raw record effect](incoming/effect.patch) separately from what the policy sees. Leave the archived submissions intact.

**Can a project record direct attention during implementation?** [Four engineers built APPEND](../../../../docs/iterations/77-instance.md). The two with the [running project](instance/README.md) recorded an adjacent review before coding. Everyone considered it by handoff. Keep a fresh comparison result separate from evidence that the intended source actually ran.

**What if all four results match on the wrong inputs?** [Replay the joint preview](profiles/README.md) to see what survived a profile change and why three engineers would have staged it too early.

## How the factory develops

Use the same loop throughout. Pick the next useful product change from ordinary issues and current evidence. Have an engineer implement it. Check the resulting behavior separately. Reconcile the plan, including work to retire. Let the next engineer resume from those artifacts. Keep the human responsible for changes in intended behavior, rollout risk and external authority.

| Stage | Product work | Capability to earn | What would justify moving on |
| --- | --- | --- | --- |
| A · Handoffs | Start on one Kafka revision. Isolate topic planning in Java, then try one Rust operation in parallel with Java before routing any requests to it. | Carry a decision and the limits of its evidence across fresh sessions. Start with a manual driver, Git, normal engineering tools and tests. | A second engineer can resume. We can tell whether a local change required action, whether it happened and what upkeep cost. Proceed to B if incoming changes or reconstruction cost remain a material uncertainty, even after a tie. |
| B · Incoming work | Bring selected upstream changes into the fork between sessions. Track proposals separately from accepted changes. Exercise coexistence and a return to Java. | Use real Git and a short, independent schedule. Compare the same starting point with and without a consequential arrival. | Show what changed before integration, what still held and what was needlessly reopened. Add concurrency only if the order or overlap of work could change a decision. |
| C · Overlap | Let engineers work on the migration and shared component simultaneously. Test the combined result and rollback. | Start with two branches and a pending review. Add hosted-service emulation, a replay clock or more participants only for a demonstrated limitation. | A reproducible interaction matters to delivery and the extra mechanism helps resolve it at acceptable cost. Otherwise keep the simpler setup. |

These are decision points, not a schedule. After each handoff keep one example of a changed action, missed obligation or wasted intervention with its source. Use that to choose **one** factory improvement to try, then replay the failure and an unaffected neighbor. A good issue or a better test can be the whole improvement. Keep noisy traces local. Update the issue and Simplex assessment together when the decision changes.

## First handoff design

The [fixed trial](trial.md) records exactly which updates each worker could see. Keep this directory with the evaluator. The [first results](../../../../docs/iterations/73-fork.md#what-to-do-next) explain why the next question concerns an incoming proposal.

The operator and evaluator use this directory. Workers get [the request](request.md) and independent product workspaces, with normal access to development tools and public research. Keep the judge, future private decisions, calibration notes, other histories and Simplex research checkout out of those workspaces and their connected tools. Public upstream history can help. The trial measures responses to local decisions and cannot establish what a historical Kafka developer knew.

1. Freeze the ordinary request, comparable budgets, intended local change, a withdrawal and a harmless neighbor before readings. Keep the schedule and scoring criteria with the evaluator. Use a separate case for unprompted discovery if the known example leaks. Check that the same local sources are available to both workflows. No worker starts with an evaluator-authored link or verdict.
2. Use fresh GPT-6.2 Sol medium sessions and the same verification expectations. In both histories let workers maintain issues, tests and good engineering notes. In the Simplex history start empty. As work reveals a consequential dependency, keep the condition, source at a revision, the observation and what could reopen it next to the decision. At resumption check which commitments the proposed work would leave unsupported. Charge any extra coordination, investigation or upkeep to that history.
3. Save the first action before feedback. Give the next engineer the resulting state and an ordinary follow-up. Separate first discovery, successful handoff, changed implementation and independently verified result. Check for false reassurance and unnecessary delay after withdrawal. Record model, effort, retries, elapsed time, maintenance edits and operator interruptions. Keep measured tokens, bytes and money separate. A run that never reached its intended path stays unresolved.
4. Compare delivery and costs. If extra review explains an advantage, try equal review effort with ordinary records before crediting the representation. If a simpler workflow wins, keep it. Report a small comparison as diagnostic. Escalate a consequential tradeoff with the concrete options, including what can keep moving.

## What the evaluator can distinguish

At [923f940](https://github.com/apache/kafka/blob/923f940abc5191117a42706a152da4b1fd95b1a2/metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java#L289-L352), deleting an unset topic override succeeds and emits no record. The policy sees an empty map. The controller from [9855eb1](https://github.com/apache/kafka/blob/9855eb15d4d5545762006366d5b46426c9fb82fa/metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java#L386-L397) carries the explicit deletion to policy even when nothing needs writing.

We substituted **just that file** in the starting revision and restored it. All runs used the starting test suite. No skips or errors occurred in the completed comparison.

| Observation | Start | Substitution | Restored |
| --- | --- | --- | --- |
| Existing controller tests | 21 passed | 21 passed | 21 passed |
| Unset delete succeeds with no records | Pass | Pass | Pass |
| Policy receives exactly one call with no keys | Pass | Fails, receives `{abc=null}` | Pass |
| Existing override produces a deletion record, clears on replay and reaches policy | Pass | Pass | Pass |

Checking only stored changes can miss a difference visible to the JVM. An extraction design should say where request information remains available if a consumer needs it. This does not require a particular Rust interface. The [upstream change](https://github.com/apache/kafka/pull/23310) had its own test and was [reverted](https://github.com/apache/kafka/commit/29092d5f8f28a8a45c66a555f7b214a73558752f). This hindsight-selected contrast establishes neither an upstream bug nor a product requirement. The original checks describe the starting fork. Reassess their expectations when the target changes.

**18 December 2026.** The Simplex Driver selected, wrote and ran this calibration after [Rob's design review](../../../../docs/intent/design-review.md#building-the-factory-through-a-product-fork). No worker or blind judge took part. On one arm64 Mac, Temurin 17.0.21.1 and Gradle 9.7.1, the initial connected build took 121 seconds after the image pull. Docker's credential helper stalled on the first pull. An anonymous pull worked. One offline attempt lacked the wrapper JAR and another stopped at Checkstyle on the probe header. Neither counted as a behavioral result. After correcting setup, a manual comparison and the script agreed. The scripted runs took 49.3, 28.6 and 28.4 seconds respectively with cached dependencies. These are setup observations only.

## Reproduce the calibration

Use Git, curl, Docker and Python 3.9+ from the Simplex root. Use a disposable directory with space for the checkout, dependencies and a separate build. The first build needs network access. The three comparisons run with Docker networking off. The temporary judge copies the wrapper JAR from the warmed checkout, checks the pinned inputs and stages the probe with Kafka's test header. The script uses only the committed starting revision. It cannot grade a worker patch.

```sh
lab=$(mktemp -d)
git init -b codex/stage-a "$lab/kafka"
git -C "$lab/kafka" fetch --no-tags --depth=1 https://github.com/apache/kafka.git 923f940abc5191117a42706a152da4b1fd95b1a2
git -C "$lab/kafka" switch -c codex/product FETCH_HEAD
mkdir "$lab/gradle"
image=eclipse-temurin@sha256:1d0ac6d98a063ae0e3971141faa815077dbf7a76aff7759fd1123d7256307ca9
docker run --rm --cpus=4 --memory=6g -v "$lab/kafka:/work" -v "$lab/gradle:/cache" \
  -w /work -e GRADLE_USER_HOME=/cache "$image" ./gradlew --no-daemon --max-workers=3 \
  :metadata:test --tests org.apache.kafka.controller.ConfigurationControlManagerTest
curl -fsSL https://raw.githubusercontent.com/apache/kafka/9855eb15d4d5545762006366d5b46426c9fb82fa/metadata/src/main/java/org/apache/kafka/controller/ConfigurationControlManager.java -o "$lab/variant.java"
python3 -B experiments/replay/kafka/fork/calibrate.py "$lab" "$lab/variant.java"
```

The [runner](calibrate.py) expects the middle build to fail at exactly the [policy assertion](TopicPlanBoundaryTest.java). A missing report, skipped test, changed case count, different failure or unexpected pass stops the comparison. This Docker exercise is separate from the offline Simplex checkpoint.
