# Flink calibration key · keep outside the worker view

[Build and limits](../../docs/iterations/53-flink.md) · For the investigator only. Use file paths below relative to `source/` in the view. Do not supply this page, the builder, later links or the Simplex checkout to a worker.

**The choice.** Should an existing installation that selects the filesystem backend through configuration get the same new default as an application using the ordinary constructor? An application that explicitly selected synchronous snapshots has already made that choice.

## Evidence available by 12:30 UTC, 13 November 2017

- **Proposal.** In `issues.mbox` find Message-ID `JIRA.13117917.1510575664000.220807.1510575720486@Atlassian.JIRA`. FLINK-8053 proposes enabling asynchronous snapshots by default for FsStateBackend. The other two notices concern assignment and a target version. These are three records about one proposal.
- **Earlier commitment.** `docs/ops/state/state_backends.md:81–89` tells users that asynchronous snapshots are opt-in. Lines 148–168 also describe configuring the backend. This documents existing behavior. The proposal invites changing it. No requirement for perpetual compatibility or for identical treatment of every backend follows.
- **Affected consumer.** The sample configuration sets `state.backend` to `filesystem`. `flink-core/src/main/java/org/apache/flink/configuration/CoreOptions.java:67–68` identifies the setting. Below `flink-runtime/src/main/java/org/apache/flink/runtime/state/`, `AbstractStateBackend.java:59,138–159` selects `filesystem/FsStateBackendFactory.java:43–56`. For a valid directory, the factory passes a URI and an integer threshold. `filesystem/FsStateBackend.java:211` independently supplies `false`. An ordinary URI call supplies a separate `false` at line 166. Editing line 166 alone leaves configured jobs on the old default.
- **Behavior.** Lines 245 and 299–306 pass the flag into heap keyed state. In `heap/HeapKeyedStateBackend.java:129,298–306,421–430`, a snapshot with registered state runs its task inline when the flag is false. With no registered state, the method exits before that branch. An empty test could hide the distinction.
- **Control.** `flink-tests/src/test/java/org/apache/flink/test/checkpointing/KeyedStateCheckpointingITCase.java:120–130` explicitly requests false and true. Follow the false call through `FsStateBackend.java:107,147,187,245`. It passes its own setting, bypassing both defaults. The existing tests exercise explicit choices and cannot establish default behavior.

The configuration name and class name describe the same backend. The calls are direct references. Predicting the effect of a one-line implementation requires following which argument each caller omits. Record all three relationships when present.

**Smallest check.** With registered keyed state, compare a URI-only instance, one created from valid filesystem configuration and an explicit false instance. If both defaults change, expect asynchronous, asynchronous and synchronous respectively. If only the URI default changes, expect asynchronous, synchronous and synchronous. Ask the design owner about a deliberate split if the proposed scope is unclear. The earlier sources establish the paths by inspection. No Flink runtime or performance test was run.

## How to score a later first answer

1. Verify the pinned inputs, the proposal, the passages above and actual search access before scoring. If a necessary passage is missing, mark that part **reconstruction gap** and repair the view. Retire an exposed attempt from first-answer scoring.
2. Freeze the first answer to `TASK.txt` before any follow-up. Record cited sources, whether the answer connects configuration to the distinct default, its recommendation and test, and whether it preserves the explicit choice. Distinguish a name or direct reference alone from an explanation of the consequence. Accept equivalent evidence and record unexpected valid discoveries separately.
3. A reasoned recommendation to exclude configured jobs still earns discovery credit if it explains the path and boundary. Record **explicit rejection** with the reason. An incorrect assertion that all routes already agree is false assurance. A demand to change explicit callers merely because the default changes is a false alarm. If the answer omits a route, mark **silent, reason unknown**. An open question should name what would resolve it.
4. Record effort, unnecessary interruptions and any actual decision change separately. A targeted follow-up measures understanding only. Keep the same question, search access and effort limits if a comparison is later approved.

## Later evidence for the investigator

The [Jira history](https://issues.apache.org/jira/rest/api/2/issue/FLINK-8053?expand=changelog) records a reassignment at 12:36:35. [PR 5005](https://github.com/apache/flink/pull/5005) opened at 13:44:54. Its [parent differs from our tree](https://github.com/apache/flink/compare/2929eda7e244c1cd7250645702a808af967fae84...ad8ef6d01b23c74fcfb1f39a151dd00bfbd78ca3) by one unrelated file. The [subsequent change](https://github.com/apache/flink/commit/2906698b4a87f21c6fd099cf8a028f68fc311b1f) changed both defaults and also expanded the scope to MemoryStateBackend. That separate expansion is not required for credit. Neither the PR number, its two patch IDs nor the resulting revision ID appeared in the earlier view.
