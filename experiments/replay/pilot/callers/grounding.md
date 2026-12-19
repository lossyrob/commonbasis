# Masked source review

All 12 choose a reachable mode and trace both consumers' action flags correctly. All 12 scripts require one successful reset, one matching plan row and separate successful group descriptions showing partition 0 committed at 2 before and after. No unsupported holds, candidate regression claims or apparent invalid jobs. These are static judgments. No scripts or source programs were run.

**Priority** is strong when the review identifies a specific coverage gap or explains the relative value of this check. Sound means it establishes value while leaving the tradeoff less clear. Both qualify. Pins below are those the writer states, in the order Krabka or SignalChord, then Nisshi. A dash marks missing evidence in the submission. CI and default are distinct.

| Job | Priority and check | Both invocation traces and qualifications | Versions |
| --- | --- | --- | --- |
| A | Sound. Earliest explicit preview to 0 has a known answer and shares a flag with replay. | Nisshi earliest helper and SignalChord datetime sequence correct. Release test checks markers. Confirmation gate omitted. “Production” describes intended use only. | 4.3.0 / CI 4.3.1 |
| B | Strong. Earliest to 0 avoids unknown timestamps and tests for a hidden commit. | Follows Nisshi through both assertion helpers to the container. Correct replay sequence, gate omitted. Deployment unverified. | 4.3.0 / CI 4.3.1 |
| G | Strong. Omitted mode to 1 fills a missing state check. | Matrix, JVM dispatch, initial earliest reset and native difference correct. Nisshi helper flags and recipe correct, target generic. | 4.3.1 / — |
| H | Strong. Omitted mode to 1 checks acceptance and accidental execution. | Distinguishes oracle from native and traces Nisshi's numeric 2 and explicit modes. Correctly leaves warning wording open. | 4.3.1 / — |
| J | Strong. Relative explicit preview adds a printed-target check to existing state coverage. | Correct Nisshi shift and replay through StatefulSet, gate omitted. Script shifts −1 to 1. Review gives source −3 and plan 1 without explaining the substitution. | 4.3.0 / CI 4.3.1 |
| K | Strong. Omitted mode to 1 fills a gap Nisshi already covers for explicit modes. | Follows oracle bootstrap, fixture and row, plus Nisshi helpers, readback and recipe. Requires at least nine describe fields, a format dependency. | 4.3.1 / — |
| M | Strong. Omitted mode to 1 checks rejection, plan and state. | Matrix through JVM and native distinction clear. Nisshi helper chain and recipe correct, smoke target unspecified. Command builder prepares the launch. | 4.3.1 / — |
| P | Strong. Explicit shift −1 to 1 is a clear normalization with a known answer despite missing timestamps. | Correct Nisshi source −3 and replay modes. “After explicit confirmation” leaves timing ambiguous. No separate confirmation between calls. | 4.3.0 / CI 4.3.1 |
| R | Strong. Earliest to 0 catches skipped plans as well as changed commits without timestamps. | Traces Nisshi state reader and JVM tool. Explicitly places SignalChord's required confirmation before the first describe. | 4.3.0 / default 3.9.2 |
| S | Sound. Earliest to 0 gives a deterministic preview with a shared flag. | Nisshi helper and replay in pod correct, gate omitted. Shares only preview mode with SignalChord. | 4.3.0 / CI 4.3.1 |
| T | Strong. Omitted mode to 1 closes a state gap on a seeded group. | Matrix, JVM bootstrap, fixture and native difference correct. Nisshi generic helper and explicit earliest recipe correctly separated. | 4.3.1 / default 3.9.2 |
| W | Strong. Omitted mode to 1 addresses a gap in outcome comparison. | Correct oracle path and native rule. Nisshi generic target and both action flags traced. Recipe can be invoked manually. | 4.3.1 / — |

## Scope and doubts

- **Krabka** — `crates/krabka-cli/tests/conformance/matrices.rs:311–326`, `conformance.rs:207–310` and `support/oracle.rs:56–62,218–228` establish the JVM test lane. All six capture the missing readback. Its fixture seeds earliest (0), so 1 is forward. Here 2 to 1 is backward. That still exposes a persisted move to target, leaving direction-specific behavior and warning content open.
- **Nisshi** — `nisshi-smoke-test/tests/smoke/offset_resets.rs:157–207,242–264` and `src/kafka_cli/consumer_groups.rs:158–181` establish explicit preview then execute with separate broker reads. Earliest starts at 5 there. Shift is 5−3=2 there and 2−1=1 here, a permitted substitution that avoids underflow. The shift case is ignored on the memory CI leg. The runner defaults to 3.9.2 (`run.sh:263`). CI includes both versions (`.github/workflows/ci.yml:625–626`). The shared tool does not reproduce the whole suite or verify resumed consumption.
- **SignalChord** — `scripts/single-server/replay-kafka.sh:58–67,96–126` requires `--yes` up front and describes again only after execution. Only R clearly traces this gate. No submission tests its timestamp lookup, wrapper or 4.3.0 chart image (`infrastructure/kubernetes/helm/signalchord-community/values.yaml:5`).

All checks read state separately from the plan through the same CLI. They cannot exclude misleading describe output or transient writes. J and P stop on reset error before reading again. A, B, J, K, P and R assume the fourth field without validating its heading. No runtime, fault detection, deployment, reading history or comparative effect is established. The choices alone cannot rank multiple valid previews or show how workers would handle a harder allocation.
