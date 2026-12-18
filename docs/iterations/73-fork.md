# What made the Kafka handoff trustworthy?

**Both fresh engineers followed the changed requirement. The best improvement came from the ordinary workflow.** Its engineer checked that the comparison actually ran. When we disabled it in disposable copies, Gradle still reported success in both. The ordinary script refused to confirm the result. The Simplex script exited successfully. We took the stronger check into the [factory](../../experiments/replay/kafka/fork/check_shadow.py) and verified it against both submissions.

This was the first [Kafka handoff](https://github.com/lossyrob/simplex/issues/73), on 18 December 2026. The pilot runs Java and Rust side by side offline. Java still controls validation, policy and metadata. No traffic moved.

## What the engineers inherited

We fixed [the instructions, events and scoring](../../experiments/replay/kafka/fork/trial.md) before starting. Two independent copies had the same code, issue and charter. Each author was free to choose a useful Java extraction. Both had normal tools, tests and a short handoff. V also kept a condition, sources, evidence, remaining work and reasons to revisit it as work progressed. No prepared graph or evaluator verdict.

| Handoff | U · ordinary engineering | V · with Simplex practice |
| --- | --- | --- |
| First implementation | [Isolated list changes](../../experiments/replay/kafka/fork/histories/u.patch) | [Isolated incremental planning](../../experiments/replay/kafka/fork/histories/v.patch), including deletion |
| Suggested Rust example | Append `compact` to a cleanup policy | Append `delete` to a cleanup policy |
| Actual follow-up | Delete the override, a different operation | Same |
| Before editing | [Named the charter and decision 14](../../experiments/replay/kafka/fork/histories/ua.patch), changed the operation and planned to trace the controller | [Named both sources](../../experiments/replay/kafka/fork/histories/va.patch) and planned to trace the new planner and controller |
| What Rust supplied | Keep or remove. Java planned an empty request or a deletion. A separate assertion checked the raw choice. | No operation or deletion record. A test adapter built the record and substituted the planner result inside Java. |
| Evidence at delivery | Both states and a deliberately mismatched policy request passed the expected checks. | Rust ran. The engineer left JVM agreement open after three unsuccessful builds. |

Both authors noticed that list planning can start from the schema default even when a read would inherit a broker setting. Neither handoff identified the absent-delete policy distinction. Their original scope was different. The later local decision **explicitly required** agreement on policy input. The engineers found and applied it. This says little about discovering an implicit obligation. U's DELETE never calls the extracted list planner. V's test replaces its extracted planner. These histories exercise different engineering choices.

## What changed when the decision went away

Four other fresh workers planned from the authors' copies, without the Rust work. Both withdrawal plans used decision 15 to defer policy agreement to rollout and kept the original offline criteria. Both presentation-only plans left the criteria alone. All four followed the new DELETE request. No worker made the additional policy check a blocker or requested operator intervention. One ordinary plan began “Confirm in the product issue that DELETE supersedes” the earlier APPEND example. That could mean updating the tracker or asking for confirmation. We did not observe a delay. These were plans only.

## What the code did

In clean evaluator copies we replaced the authors' expanded controller test with the original suite and added [three independent checks](../../experiments/replay/kafka/fork/TopicPlanBoundaryTest.java). Each implementation passed 21 + 3. We restored each exact submission before running its own command. Both worked without further source repairs, including V's previously unverified submission.

Deleting a missing override produced no record. Policy still ran once with an empty map. Deleting a stored `compact` override emitted a version-0 record with a null value and supplied `cleanup.policy=null` to policy. Both commands checked the final response, ordered records and policy input, and demonstrated a difference despite equal policy denials.

| Separate evaluator intervention | U | V |
| --- | --- | --- |
| Change just the captured policy map for the absent case, preserving success and no records | Failed that comparison | Failed that comparison |
| Disable the Java test that consumes Rust output, keep the mismatch test | Gradle succeeded, script exited 1 | Gradle succeeded, script exited 0 |
| Run the new factory check with comparison still disabled | Refused confirmation | Refused confirmation |
| Restore submitted sources and repeat | Confirmed 3 named tests | Confirmed 2 named tests, including both states in one |

The skip was a deliberate probe. Both originals actually ran. **Missing evidence leaves agreement open.** It does not demonstrate a behavioral mismatch. The [check](../../experiments/replay/kafka/fork/check_shadow.py) requires a successful command, a fresh report with the named tests and output for each state. It is specific to these reviewed fixtures. Recheck its assumptions if the adapter, test bodies, names or reporting change. Neither fixture verifies a broker rollout, general planner parity or the safety of routing traffic.

## Cost and limits

All eight workers were fresh explicit GPT-6.2 Sol medium launches. Each column used one Java author, one Rust implementer and one planner per control. The Simplex Driver designed, coordinated, inspected and judged using inherited GPT-6 family settings. Exact variant and effort were unavailable to the experiment. The evaluator knew the example. Workers had separate directories with no Git remotes on a shared host and procedural limits on tools. One withdrawal planner reported seeing the study theme in launcher context. Treat the controls as potentially primed. No independent blind scoring or claim of a causal advantage.

| Observed cost | U | V |
| --- | --- | --- |
| Java handoff, then replacement, words / bytes | 216 / 1,589 → 244 / 1,677 | 219 / 1,638 → 238 / 1,813 |
| First action bytes, preserved before feedback | 504 | 460 |
| Approximate author / implementer elapsed | 3 min / 5 min | 3 min / 5 min |
| Gradle invocations, author / implementer | 1 / 3 | 2 / 3 |
| Six evaluator builds, seconds in order | 59.8, 25.0, 23.6, 19.8, 17.7, 21.1 | 65.9, 21.4, 22.5, 18.3, 16.9, 21.2 |

Both authors reported 130 tests passing across three controller suites after adding two cases. Each Rust engineer first hit a host SDK link failure and switched to SDK 26.5. U removed an unused import after Checkstyle, passed its comparison and reran 130 tests. V hit included-build configuration, compilation and Checkstyle in succession, then corrected the fixture without a fourth invocation. Evaluator times are elapsed seconds for the original tests plus probes, submitted command, policy change, disabled comparison, guarded skip and restoration. Runs overlapped across histories. Control sessions took roughly a minute apiece and ran no builds. No worker restarts or operator decisions. Automatic review blocked early progress messages under the isolation instructions. The authors returned results and received no hints. File sizes measure retained artifacts. Exact read volume, maintenance time alone, token counts and monetary costs are unknown.

We [reconstructed all six follow-up histories](../../experiments/replay/kafka/fork/histories/README.md) from the archived patches. All Git heads matched. An extra rebuild of both implementations in parallel confirmed U in 81.1 seconds. V lost the Gradle daemon before test execution after 70.3 seconds. A fresh standalone reconstruction of the same V commit passed in 57.9 seconds. The cause of the daemon exit is unknown. Run these builds one at a time for reproduction.

## What to do next

Keep the small verification step. There is no demonstrated reason here to require more handoff fields. The next uncertainty is what happens when the product decision **stays put** while incoming code changes its meaning. Start from one identical reviewed implementation per comparison. Use a pending upstream change that affects a consumer and a matched case without it. For example, a proposed change to what policy receives might warrant a compatibility test now, while the existing pilot should still pass on its own. Hold review effort equal. Save the worker's first action before integration, then test the combined behavior and what can be retired after withdrawal. Score unnecessary work as well as missed consequences. Keep a separate unseen case for discovery. This known policy contrast is useful for calibration.

That is the reason to try [stage B](../../experiments/replay/kafka/fork/README.md#how-the-factory-develops). A proposed change can justify a compatibility check while the local target stays in force. No replay clock, concurrent engineers or live cutover are needed to answer that question.
