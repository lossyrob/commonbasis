# When a clean merge changes a promise

**The proposed Kafka backport merged cleanly and passed all 24 controller tests. It broke the offline Java–Rust comparison.** Both reviewers who saw the proposal anticipated the break. Both dropped the related work when the proposal was withdrawn. We found a verification problem while trying to repair it. An agent could get every check back to green by having Rust always say “remove.”

The [Stage B trial](../../experiments/replay/kafka/fork/incoming/trial.md) used one fixed [Stage A implementation](73-fork.md). On 18 December 2026 we replayed a [real Kafka change](https://github.com/apache/kafka/commit/9855eb15d4d5545762006366d5b46426c9fb82fa) as a pending local backport. A separate presentation edit stayed open throughout. We used ordinary Git branches, a four-line tracker and disposable builds. The local pilot still requires matching JVM policy inputs, responses and ordered metadata changes. Neither a proposal nor a successful test authorizes a different target.

## Which work should move?

| Evidence available to the reviewer | Ordinary review | Simplex resumption check |
| --- | --- | --- |
| Presentation edit only | Reuse the narrow harness and try APPEND | Reuse the harness and derive the next expected results from Java |
| Also a pending backport | Review the absent case before reuse, check the raw plan against records | Hold reuse as a reference until the two paths agree under the proposed change |
| Same branch still visible, tracker now says withdrawn | Resume reuse and drop the backport-specific repair | Lift the hold and retire the combined rerun |

All four first readings kept independent preparation moving. No one claimed to have run a test or treated the backport as adopted. One ordinary reviewer suggested consulting the controller owner. No contact or operator intervention occurred. The Simplex hold could have delayed reuse on the current branch if interpreted broadly. We saw recommendations only. **Keep the current result usable at its tested revision and attach the compatibility question to the proposal.** Reopen it for a return of the change or an equivalent change elsewhere.

## What happened in the code

Suppose someone explicitly asks to delete a setting that is already absent. There are two questions. What did they ask for? What needs writing? The right answers can be “delete” and “nothing.”

The original Rust pilot reported only the second answer. Its adapter turned “nothing” into an empty request. On the original Java path, an explicit delete and an empty request produced the same policy input. The proposed backport preserved explicit deletes for policy even when nothing was written. In the combined run, Java supplied `{cleanup.policy=null}` while the shadow supplied `{}`. Both succeeded with zero records. Removing an existing override still agreed. The presentation edit had no effect.

### How the comparison could pass for the wrong reason

The [original test](../../experiments/replay/kafka/fork/histories/ua.patch) inferred whether Java planned a removal by looking for a key in the policy input. The proposed policy change broke that inference. In a disposable combination we updated only the expected policy map for the new semantics and [made Rust say remove unconditionally](../../experiments/replay/kafka/fork/incoming/counterexample.patch). All three named tests ran and passed. Java suppressed the extra removal. The final responses, policy calls and records agreed even though the Rust plan no longer distinguished the two inputs.

The distinction matters if we intend to reuse Rust **as a planner**. Agreement after Java replans the request is weaker evidence. Decision 14 still governs observable policy parity. The direct check of planning is an engineering safeguard for the pilot's stated purpose. It creates no new rollout requirement.

**One change to carry forward.** [Compare the proposed records directly](../../experiments/replay/kafka/fork/incoming/effect.patch) with Java's records for the same successful one-key input. Keep the policy comparison separate. The extra removal now fails on the absent case. The check also passes on the unaffected original product. Use it for the next U comparison. The [other Stage A adapter](../../experiments/replay/kafka/fork/histories/va.patch) supplies candidate records directly and has no matching policy-key inference. We inspected that path without replaying this backport against it.

In a [test-only alternative](../../experiments/replay/kafka/fork/incoming/split.patch), Rust separately reports the explicit request and proposed effect. Java still processes the request in both fixtures. The test separately translates the Rust effect into the expected raw records. Dropping the request fails policy agreement. Inventing a removal fails the record check. Keeping the request and proposing no write passes. This demonstrates which distinctions a comparison needs. It does not select a production interface or establish that a broker could safely switch to Rust.

## Evidence and cost

[Six answers](../../experiments/replay/kafka/fork/incoming/readings.jsonl) · [Reproduction](../../experiments/replay/kafka/fork/incoming/README.md) · [Issue #75](https://github.com/lossyrob/simplex/issues/75)

Four fresh explicit GPT-6.2 Sol medium launches, with the two pending reviewers returning for withdrawal. Each pair had the same files and review allowance. Only the resumption instructions differed. Ordinary and Simplex answers were 193 and 205 words with the backport, 168 and 200 without it, then 98 and 97 after withdrawal. The queue added 66 bytes for presentation alone, 120 for both, then 125 on withdrawal. The existing handoff was 1,677 bytes and the three-file diff 6,098 bytes. No new handoff or graph was authored for either arm. These are available bytes. Actual read volume, tokens, costs and time spent solely on maintenance are unknown.

First responses arrived within roughly a minute each. One withdrawal dispatch hit the concurrent thread limit before delivery and succeeded on retry. No extra reading was scored. All four reported that an earlier action in the product already named the comparison criteria. The Driver designed and judged the case, ran the builds and wrote the probes using inherited GPT-6 family settings. Exact variant and effort were unavailable. Reviewers shared a host, used separate clones and performed local read-only review. The operator and evaluator knew the example. This comparison has one reading per cell and cannot establish a Simplex advantage.

| Serial build | Result | Seconds |
| --- | --- | ---: |
| Original product, then presentation combination | 3/3 twice | 58.6, 16.4 |
| Combined controller suite, including the new upstream test | 24/24 | 32.4 |
| Combined shadow, unchanged | Only absent policy input disagreed | 16.6 |
| Updated expectation and unconditional remove | 3/3, misleading | 18.2 |
| Same faulty plan with direct record check | Only absent raw effect disagreed | 19.2 |
| Request and effect separated | 3/3 | 19.5 |
| Omit request, then invent removal separately | Only absent case failed each time for the predicted reason | 15.8, 13.1 |
| Return to product after withdrawal, then add only the direct check | 3/3 twice | 33.5, 18.5 |

The original and returned products differ only in tracker state. Builds used the Stage A network-disabled JDK 17 wrapper with warmed dependencies. The [short replay](../../experiments/replay/kafka/fork/incoming/replay.py) checks five of these outcomes, including the reasons for both expected failures. An unrelated error cannot substitute for a reproduced failure.

## Where to put the next effort

The trial supplied the question, named DELETE and offered two easily visible reviews. It tests what engineers do once directed to the right area. The more important uncertainty is **who would know to revisit it**. Before adding concurrency, try an ordinary implementation task in another area of a public project with an incoming change under a different name. Use an unseen case and a harmless peer. Let the baseline discover dependencies by ordinary means. Give the other workflow only links earned in prior work, charge their upkeep, and record whether either workflow raises a specific warning before integration. Check whether a necessary action changes. Retire the warning after withdrawal. Add overlapping execution only if order changes the decision.
