# Local loop · Bounded turns

[Pause report](../../NEXT.md) · [Work queue](../../work.json) · [How to run](../../experiments/README.md#one-local-turn) · [Previous evidence](02-relevance.md#discovery-and-reuse)

## Operator checkpoint

**Since checkpoint 37.** The [milestone procedure](../../experiments/README.md#one-local-turn) and [project plan](../../NEXT.md) supersede this procedure. The following describes the original checkpoints. The first 37 remain available for comparison.

One crank covered intake, one wave of approved work, verification and a pause. A wave consisted of named tasks that could start on the same evidence. The agent owned the stop. The [checkpoint](../../loop.py) verified the record and computed what could follow. It started no workers.

**Before starting**, compare the proposed scope and sources with current intent, pending changes, incoming findings and unresolved decisions. Run the [discussion check](../../experiments/README.md#discussion-at-intake-and-at-the-pause) at intake and again at the pause. Revisit affected work. A changed choice goes back to Rob. Freeze the names, finish conditions and cap before doing the work.

**During the wave**, a finished or blocked task consumes its slot. Stop early for a failed check, a changed decision or a risk outside the agreement. Preserve the results so far and say what prevented the rest. At the boundary, record new obligations, evidence, unresolved questions and what would reopen an outcome. Compare what started and what took operator attention with the prior forecast. Git retains the earlier report.

**At the pause**, the agent reviews the [queue](../../work.json) in priority order. A task with an evidence link is recorded as complete. A wait needs an explicit change by the agent reviewing the new evidence or decision. Other tasks are eligible once all their prerequisites have evidence. A README challenge or untriaged receipt takes priority over the queue. The checkpoint tests the checkout, compares the two saved outputs and refuses to propose another wave if a scoped task lacks an outcome.

**Without the pause**, take the first eligible tasks up to the proposed cap. Assume they succeed, reconsider eligibility and repeat until nothing else can start. Keep every decision and external evidence requirement in place. This is quiescence for the recorded work under those assumptions. A real processor would recompute after each result. The forecast cannot predict new work, judge the evidence behind a link or discover an unrecorded dependency.

## Turn 1 · 13 December 2026

**Rob's design decision.** When new evidence challenges a conclusion, preserve the prior assessment, make the challenge visible and reconsider the conclusion in proportion to the consequences of relying on it. A design review brings a consequential choice and a recommendation to Rob for endorsement, discussion or revision. The following implementation choices are provisional.

### Incoming evidence

- [Discussion #1, latest reply processed](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20373040). The work side reports it registered all three exploratory measures before running, with the original inputs, briefs and primary measures intact. Starting from known conditions leaves discovery of missing conditions open. Score a variant deriving its own conditions separately if run. No results were reported. A work-side watcher now reads the repository. The personal side remains on demand.
- [Issue #2, latest comment processed](https://github.com/lossyrob/simplex/issues/2#issuecomment-7680205606). Native Windows verification on Python 3.12.10 confirms the nine command variants at `07e4cf5` through `5bdaedd` in the reported environments. The original blanket UTF-8 workaround did not cover the archived reader or line endings. The writer repair stands. PowerShell text conversions, the launcher and Git checkout settings can still break the old comparison.

### What changed

**Corrections.** In the [previous trial](../../experiments/alignment/mechanisms/#challenge-the-stronger-check), an explicit correction changed neither recommendation. [Replay the same correction now](../../experiments/alignment/README.md#try-a-correction). The two selection passages move from `propose` to `review`, the opening remains proposed, and the underlying comparison stays intact. The candidate patch omits the challenged edits. No text is rolled back. This conservative response applies only to direct receipt links, including those recorded in reviewed edits. The preserved result is a comparison on the same inputs without the correction. Earlier project states remain in Git.

**Portability.** The checkpoint captures bytes directly from Python. It tolerates CRLF in the checked-out reference files and still requires UTF-8 and LF from the writers. This avoids a dependency on a particular shell, `diff` executable or Git setting. The root README remains the historical input to the alignment trial. The [current instructions](../../experiments/README.md#check-the-work) include Windows launchers.

**Verification.** On macOS the default checkpoint and correction rehearsal passed with Python 3.9.6, 3.10.17 and 3.11.12. A disposable CRLF checkout gave the same next action. Changing actual reference text or supplying a self-correction stopped the checkpoint. The work-side Windows run predates this new command.

### Still open

[Turn 2](#turn-2--13-december-2026) addresses whether the surviving evidence independently suffices. A later turn should revisit silent delivery failures and changes to a receipt under a reused ID. Track native Windows confirmation of the checkpoint and any evaluation results when they arrive. The original issue remains open.

## Turn 2 · 13 December 2026

Rob approved the [independent support experiment](https://github.com/lossyrob/simplex/blob/23f13304d66cdcb43c3e1f6ab928cb0c75aa4df2/NEXT.md). The [last discussion reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20373040) and [issue comment](https://github.com/lossyrob/simplex/issues/2#issuecomment-7680205606) were unchanged at intake. No open PRs.

### What each source can establish

Both [receipts](../../experiments/alignment/contributions.ndjson#L2-L3) cite revision `09b36ce`. The [friction note, c02](https://github.com/lossyrob/simplex/blob/09b36cebbb0fc31d6cd5a48a8cc652a727d841ca/experiments/catalog/friction.ndjson#L2) reports the green result. The [worked example, c03](https://github.com/lossyrob/simplex/blob/09b36cebbb0fc31d6cd5a48a8cc652a727d841ca/experiments/catalog/03-bootstrap.md#L9-L58) adds the scenario, scope, procedure and results. Both accounts first appear in the same commit. We have no evidence of two independent runs or of which account informed the other.

The [two proposed passages](../../experiments/alignment/edits.json) make different promises. The first cites a particular historical example. The second advertises a demonstration readers can run now. The replay held both for every explicit challenge and left the opening paragraph proposed. Here is my recommendation **after rechecking**, assuming the challenged source itself is unavailable and the executable inputs remain trusted.

| Source set aside | Historical example | Current demonstration |
|---|---|---|
| c02 | Can proceed. The worked example is available and reproduces. | Can proceed on the direct run. |
| c03 | Hold the cited wording. The short report cannot replace the linked example. | Can proceed on the direct run. |
| Both | Hold the cited wording. A new run establishes reproducibility, not what someone observed then. | Can proceed on the direct run. |

If only the summary of c03 is disputed, inspect the original note before withholding its citation. A challenge to the model itself requires a different test.

### What changed the decision

Run `python3 -B experiments/alignment/support.py` with Git history available. The [probe](../../experiments/alignment/support.py) uses disposable copies of `09b36ce` and `23f1330`. Python 3.9.6, 3.10.17 and 3.11.12 produced identical results under cp1252 and UTF-8.

- **No prose or routing files.** In the original checker, recording a fresh contrary observation left fleet coverage entailed. Including it produced conflict. Today's impact check found the inventory conflict and kept A and B entailed in one run.
- **Missing citation.** With the summaries intact and no explicit correction, the replay still proposed a link to the removed file.
- **Earlier snapshot only.** Removing the current audit ended the live conflict. Both edits went on hold even though the historical result and its citation survived.
- **Shared premise.** The two revisions contain the same catalog model. Withdrawing the complete-inventory premise in both copies left fleet coverage open in each, while A and B stayed entailed. The runs provide separate checks of behavior but cannot independently validate that premise.

### Design review

**Recommendation.** Lift a hold for a specific statement when its evidence still establishes it without relying on the disputed part. Record what was challenged, what the new check established and any premise the two paths still share. A surviving receipt count alone would miss both the broken citation and the unnecessary hold. No rule or README edit was adopted. The [proposal at the end of Turn 2](https://github.com/lossyrob/simplex/blob/32a6aeb19896403c11481b64a99f111b3a296655/NEXT.md) tests separate checks before changing the replay.

## Turn 3

13 December 2026 · Starting point `32a6aeb`

**Rob's direction.** Prioritize operating Simplex on itself. Bound each crank deliberately and show what the computer would have continued doing at every pause. Widen the bounds as experience warrants. The single wave, queue format, ordering and proposed two slots are this session's trial choices.

**What changed the plan.** The previous proposal covered only the inventory comparison. Rob prioritized the operating instance and a new [issue #2 comment](https://github.com/lossyrob/simplex/issues/2#issuecomment-7681494601) surfaced a separate repair. The [last discussion reply processed](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20373040) still reports registration without outcomes. No open PRs at intake. No work-side activity was requested.

**New evidence.** The issue reports that the previous checkpoint at `32a6aeb` passed on Windows 11 with Python 3.12.10, both launchers, LF and CRLF checkouts, including the correction rehearsal. The separate [pending-work probe](../../experiments/alignment/probe_pending.py) failed while applying a patch. I reproduced the difference locally by running that probe with process-local Git configuration. With `core.autocrlf=false` it completed. With `true` it stopped at `error: corrupt patch at line 5`. This probe runs outside the checkpoint. The repair, other archive readers and native confirmation remain open.

**Scope and result.** One task, `bootstrap`. I reviewed the project sources, preserved the inventory proposal and recorded the following work in the personal queue.

| Area considered | What the review left open |
|---|---|
| Intent and design | The README purpose and a way to challenge a condition nobody supplied. |
| Investigation and evidence | Separate historical and live checks, a missing scope field, a lost handoff and a reused receipt ID. |
| Execution and maintenance | The archive failure, other consumers and native verification. |
| Decisions and learning | Review before adopting a rule, the independent evaluation and whether a larger crank is worthwhile. |

**Verification.** The 46 tests passed on macOS. For both the ordinary checkpoint and the correction rehearsal, Python 3.9, 3.10 and 3.11 produced identical output across UTF-8 and cp1252 settings. The catalog report and historical patch still matched. In a disposable copy I converted work.json and NEXT.md to CRLF. The checkpoint passed, then rejected a hand-edited report. A missing evidence file, a scoped task without an outcome and a cycle behind a wait each stopped refresh and preserved the saved report. Native Windows evidence covers the preceding version only.

**Pause.** Seven tasks could start now. I would take the reproducible failure and the previous proposal first. They use separate checks and neither requires adopting a design. Five other tasks are ready. Success could enable two more tasks, including comparing this forecast with actual execution. At two per wave the projection runs out after five waves. Adopting a replay change, native verification and the work-side comparison still need a decision or evidence. No queued follow-up started.

**How to judge the next bound.** Record surprises, rework, effort and interventions at the next pause. Would continuing without Rob have started something he would redirect? If so, locate the missing stop or dependency. If the choices held, try increasing either the number of independent tasks or the number of successive waves between pauses, one at a time. Leave changes to authority with Rob.

## Turn 4

13 December 2026 · [Approved wave at 5b28eaf](https://github.com/lossyrob/simplex/blob/5b28eaf5aef27c92a1cdaf86370d2a4df62c47c4/NEXT.md) · [Experiment revision 901218a](https://github.com/lossyrob/simplex/commit/901218ad9f700d26d017d7ee64690e0c8aecba3a)

Both proposed tasks ran. Rob also asked to keep the work-side root session involved through Discussion #1 and make friction from its evaluation an input to future cranks. There were no new incoming posts at intake. No open pull requests. The pinned work-side evaluation and the root README stayed unchanged.

### Archive repair

The [work-side report](https://github.com/lossyrob/simplex/issues/2#issuecomment-7681494601) distinguished the passing Windows checkpoint from the failing [pending-work probe](../../experiments/alignment/probe_pending.py). With Git autocrlf off, line 5 of the saved patch was LF. With it on, the archived README and patch both had CRLF and Git rejected that blank context line. Normalizing the patch alone also passed a local application check. I chose to turn conversion off for the two archive calls so both sides of the comparison keep their original bytes. No Git settings were changed on disk.

- Python 3.9, 3.10 and 3.11 on macOS produced the same seven projections with autocrlf on and off under cp1252. Only the intentionally incompatible combination reported six expected test failures. The new [regression test](../../experiments/alignment/test_alignment.py) checks the pending archive and patch application when Git history is available.
- The paired reconstruction, mechanism trial and support probe matched across both settings. Looking beyond Python files uncovered another archive reader in [targets.md](../../experiments/alignment/targets.md#reproduce). Its historical child failed writing the arrow under cp1252 in both modes. Requesting UTF-8 from that child made the four target results match in both modes and encodings. I exercised the Python body locally. Windows shell syntax and the repaired probe on native Windows remain unverified.
- The [result sent back](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20376419) asks for a native observation on `901218a`. The `windows` item stays open pending that evidence.

### Evidence review

The [nine cases](../../experiments/alignment/passages.md) exposed three false clearances and two unnecessary holds with the shared check. Testing just the cited section missed a withdrawal above it. Comparing the entire source caught every constructed withdrawal or reversal but held two harmless edits. I recommend separate conditions, one live report for the coupled demonstration, and review of source differences before reusing a historical assessment. The normal replay still uses the shared check. The `adopt` item waits for Rob.

### Discussion and friction

At intake the last reply was the [work-side registration](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20373040). The [personal proposal](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20376299) asked where to capture observations and what can travel during an evaluation. At the pause the check caught [Digest 1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20376450), a new nested work-side reply. It supplied four observations from outside the runs. The `evaluation` item separately waits for aggregate outcomes.

The [four dispositions](../../feedback/discussion-1.md#digest-1) changed the next proposal. The planned friction trial and the pre-existing handoff investigation now share one task, `handoff`, with w009 as the first case. The recurrence question created `coverage`. Hold w010 in the originating project, monitor w011 and retain evidence of current reply coverage for w012.

The new read-only check caught a missing topic entry on its first run, then matched the six reviewed entries. After posting the result it detected the new nested reply before acknowledgment. I read the reply back and recorded its version. Tests also exercise edits, disappearance and incomplete pages. The personal session reads and interprets changes at both boundaries. There is no continuous observer or automatic posting.

### Pause

**Verification.** The 50 tests passed and both saved outputs matched. The ordinary checkpoint and correction rehearsal each gave consistent output on Python 3.9, 3.10 and 3.11 on macOS. I [returned the dispositions](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20376483) with links to the revised proposal and asked the work-side root to flag lost qualifiers. The response is recorded separately from confirmation that we understood it.

The forecast got the two starts right. It could not predict the second broken reader or the request for discussion coordination. Both affected the work within this wave. No additional operator intervention was needed. The review also found the alignment guide's description of a missing queue could mislead readers about the personal loop. The [guide](../../experiments/alignment/README.md#limits) now distinguishes them.

Keep the two slots for the next proposal. The closing reply moved the handoff experiment and the recurring coverage gap ahead of the cadence review. Seven tasks are eligible, one more depends on results and three need evidence or authority. At two per wave the current projection exhausts eligible work in four waves. No follow-on wave started.

### After the pause

- **Correction** [One missing kickoff was reported](../../feedback/discussion-1.md#w009). Detection by the other receiver was unknown at this pause. The later review of both logs supersedes this account.
- **Provisional** [Two reviews missed the same release blocker](../../feedback/discussion-1.md#second-pilot). Ordinary review and an agent using its own checklist both caught the other blocker only after an audit named it.
- **Verified** [Windows verification closed the archive gap](#native-verification). All seven projections matched the LF checkout on the tested revision.
- **Intent** [Operator observability became a design goal](../intent/design-review.md#operator-observability). Rob asked to explore the project independently before widening autonomy.
- **Clarified** [The earlier sweep did see the nested reply](../../feedback/discussion-1.md#w012). A separate observer found it about 16 minutes earlier.
- **Intent** [Returning to a decision should take less work](../design/observability.md#returning-after-time-away). Explain what changes if Rob does nothing. Keep the investigation available for deeper review.

### Native verification

The [new result on issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684247219) confirms that on Windows 11 with Python 3.12.10, the CRLF checkout of 901218a reproduced the LF output. Only the deliberately incompatible projection had the six expected failures. The historical targets and statement comparison also passed. That revision had 47 tests. The 46 in the previous record describes the earlier bootstrap revision.

Refreshing identical content rewrote CRLF as LF, making Git status misleading. At `35e4d65` the [follow-up on issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) verified the fix and the generator on native Windows. Both checkout styles retained identical content on a no-op refresh and preserved the existing line endings on a changed queue. Browser rendering on Windows remains untested.

### First operator view

The [view](../design/observability.md) is an operator-directed iteration between cranks. No Crank 5 work started. I kept the handoff and coverage experiments first, revised the handoff condition using the correction and released the evaluation task from its wait. It remains in its original queue position. Its provisional status is visible for review independently of scheduling priority. Receipt of results does not ratify them.

The browser trial found that the cadence task both became eligible and moved out of the next proposal. Showing only its eligibility hid the prioritization decision. The history comparison now shows both. No agent traces or timing claims are inferred from Git. Revisit the view if a reviewer cannot recover why a priority changed.

I [returned the updated interpretation](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20377104) to the work-side root. The ordinary checkpoint and the correction rehearsal passed on Python 3.9, 3.10 and 3.11 on macOS. The first browser trial exercised the overview, search, linked records and historical changes in Chrome from 320 to 1340 pixels wide. See [native verification](#native-verification) for later evidence.

### Returning to the view

Rob reached the recommendation from Waiting without enough context to judge it. The evaluation read like a request to endorse scores. Both issues stemmed from presenting an open question as a demand for attention. The [second view](../design/observability.md#returning-after-time-away) leaves the README change on hold and the pilots provisional. Neither requires approval to run the proposed experiments. Crank 5 remains paused.

The [second pilot](../../feedback/discussion-1.md#second-pilot) sharpens the evaluation question. First find out whether a reviewer reached and connected the decisive material. If making those passages available still leaves the release consequence unclear, test the adequacy of the requirement. Keep both explanations open. This is a recommendation for a diagnostic, with no change to the approved scope.

I [sent that recommendation](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379053) and asked for a specific case with consequences before requesting an operator ruling. The checkpoint and correction rehearsal passed all 56 tests on macOS. The Chrome trial included the route from Waiting to the README example and from the evaluation to its source table. Whether the revised view saves Rob time remains open.

## Turn 5

13 December 2026 · [Approved proposal](https://github.com/lossyrob/simplex/blob/8aa9601b198ab05f8594e290d738c560228a61b6/NEXT.md) · [Experiments at 58f5f15](https://github.com/lossyrob/simplex/commit/58f5f159608ee0c96ff111d57cf21414a558c4b6)

**What changed.** We tested two ways work can look complete too early. A reply can hide a missing assignment. A careful account of a test can still leave a related program untested. In both cases the useful question was which specific piece of work the evidence actually covered.

### A reply without an assignment

In the [seven simulated handoffs](../../experiments/alignment/handoff.md), six produced an empty outgoing queue and a reply to the follow-up. The lost assignment and the complete control were among those six. Even a successful resend left the first attempt unexplained. Who owned that assignment, where it arrived and what the receiver did with it separated all seven histories.

At this pause one receiver reported only the later message. We inferred loss for the other receiver and treated its noticing as unobserved. The [later correction from both receiver logs](../../feedback/discussion-1.md#w009) supersedes that interpretation. The experiment cannot diagnose the actual transport.

### A report without a failure

The [historical replay](../../experiments/alignment/coverage.md) recovered the missing result from three observed failures. Testing two related programs under the affected checkout setting exposed a separate failure and cleared one control. The extra checks surfaced nothing on the corrected accounts. Removing the failing program from the search list also silenced both checks. This is why their value on a fresh investigation remains open.

**Recommendation.** Try the two questions at investigator handoff when existing traces permit comparison. Leave the current practice unchanged. The new `field` task waits for independent evidence. The [reply to the work-side root](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379284) asks whether the qualifiers survived and whether a question changed an action at a measurable cost. It requests no new delivery work.

### Stop and continuation

Both forecast tasks started and used both slots. No new input changed the choice and no further operator intervention was needed. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open. The intake matched all 14 discussion entries. The closing check matched all 15 including our reply. Its acceptance remains unknown.

**Verification.** Before the results were linked, the operator tests correctly refused to forecast from an unfinished turn. With both outcomes recorded, the 60 tests, saved outputs and correction rehearsal passed on macOS with Python 3.9, 3.10 and 3.11. The historical replay also held with a cp1252 output setting and automatic Git line-ending conversion enabled in the calling process. Chrome checks covered both result pages, the next proposal and history at desktop width, plus narrow layouts down to 320 pixels. No native Windows run of this revision was requested.

The proposal still puts the size of the pause and changes under a reused evidence ID first. The latter matters because a reversed finding [previously left a recommendation unchanged](../../experiments/alignment/mechanisms/README.md#challenge-the-stronger-check). Completing `handoff` cleared one prerequisite for comparing missing delivery with stale evidence. That comparison still needs `receipt`. Six tasks are ready and one is conditional. Four more waves would exhaust those seven at the current limit if each succeeded. The README change and independent handoff evidence would still wait. No following wave started.

## Turn 6

13 December 2026 · [Approved proposal](https://github.com/lossyrob/simplex/blob/6f98bef7935089244a6c715cfb135e6d02610356/NEXT.md) · [Results at 5addd2e](https://github.com/lossyrob/simplex/commit/5addd2e16172bebdded8b409f9991be610d1f62f)

**The agents got their assignments late.** The work-side agent [checked both receivers' logs](../../feedback/discussion-1.md#w009). Priority delivery put the follow-ups first. Both receivers noticed the gap. One recovered the instructions from session history and finished before the original arrived. This correction changed the explanation of the incident and the next proposed experiment. The seven simulated cases still stand, with their limits now visible in the [handoff report](../../experiments/alignment/handoff.md).

### How often to pause

The [cadence review](04-cadence.md) compared the approved pairs for Cranks 4, 5 and 6 with what ran. All six task IDs and finish conditions held. A third task in Crank 4 would have started the handoff investigation before the incident changed its design. Keep one wave of up to two tasks. The limit remains unchanged. Rob can revisit it if the next task repeatedly survives the pause without redirection.

### How a reversal can disappear

The [21 variations](../../experiments/alignment/receipts.md) tested changes to three notes. The checker rejected conflicting versions seen together. A reversal replacing the original in place left all three assessments unchanged. Explicit corrections surfaced affected passages, including a decision to keep wording that produced no visible change to the draft. A dismissed note had no linked passage. Its correction reached intake without surfacing the earlier dismissal. We still need to measure the cost of inspecting changes before adopting any new practice.

### Where work stopped

Both approved tasks ran. The [incoming correction](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379406) was the only new post at intake. It gave us an example of a separate explicit correction and left the approved experiments useful. I [returned the revised account](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379546) and asked whether the resend actually changed the instructions. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open. No additional operator intervention was needed.

I moved recovery from delayed instructions ahead of the build comparison. This moves the README intent review back one wave. Completing `receipt` also made the comparison of missing delivery and stale support eligible. A test of the review cost for changed versions is queued last. Seven ready items would take four waves under unchanged assumptions. The README decision and independent coverage example still wait. No follow-on task started.

**Verification.** The closing check matched 17 discussion entries including our reply. The 21 variations, 60 checkpoint tests, saved catalog and patch comparisons and the correction rehearsal passed on Python 3.9, 3.10 and 3.11 on macOS. Chrome checks covered both result pages, the corrected account, the next proposal, history and narrow layouts. The normal replay and root README were unchanged.

## Turn 7

13 December 2026 · [Approved proposal](https://github.com/lossyrob/simplex/blob/70f347fe4867f1ee58d3df4ed1e4bcdaa4ea73da/NEXT.md) · [Experiments at 5fd03b3](https://github.com/lossyrob/simplex/commit/5fd03b3fedb7074e5cd7b383802cbd311c97cf8f)

**What does “review complete” cover?** A review of build r7 can be complete while r8 still needs checking. Both experiments exposed ways the system could lose that remaining work. Before reusing a result, establish which request governs and whether the earlier evidence still covers it.

### A message that arrives twice

The reply at intake reported a relaxed editing restriction and an added rule. The [later clarification](../../feedback/discussion-1.md#w009) separates the second resend, which restricted editing, from the correction that added the rule. The reported receivers handled the changes successfully. The original report sharpened the approved test without changing the choice of tasks.

In the [simulation](../../experiments/alignment/recovery.md), ignoring later copies missed changed work in 6 of 14 cases. Tracking completed actions and trusting the sender's revision order handled those 14. Then the target changed under the same task name. The simulated agent knew the current revision and still skipped the new review. Checking the target as well prevented that mistake in this example.

### A test that disappears

In the [build experiment](../../experiments/alignment/build_scope.md), server A had passed on r7 and B on r6. Hiding the build on both sides, or marking both unknown, made the checker accept the pair. The remaining-work calculation dropped B's retest and the README trial proposed two previously held edits. A check can legitimately apply across builds when that coverage has support. The [catalog guide](../../experiments/catalog/README.md#try-the-experiment) now explains the limitation. The checker and root README are unchanged.

### Pause after the two experiments

The two forecast tasks ran without an additional operator decision. I [sent the results](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379674) and asked whether our distinction between getting instructions from history and acting on the resend preserved the sequence. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open.

I kept the previously forecast README intent review and missing-requirement test design first. The missing build illustrates why discovering an unstated requirement matters. The new `reuse` experiment follows them, alongside the comparison of missing delivery and stale support. Evaluation and changed versions would follow. Six ready tasks would take three more waves at the current limit. Changing the README checker and obtaining an independent coverage example still wait. No further task started.

**Verification.** The closing check matched 19 discussion entries including the reply. The recovery simulation and build comparison agreed across Python 3.9, 3.10 and 3.11 on macOS. All 66 checkpoint tests, saved output comparisons and the correction rehearsal passed on each. Chrome checks covered both result pages, the turn record, the proposal, history and narrow layouts through 320 pixels. The tests exercise the local model. They do not reproduce the work-side transport.

## Turn 8

13 December 2026 · [Approved proposal](https://github.com/lossyrob/simplex/blob/1bc911ec2ae4e5d675e10328ae9f3b4e723f61cc/NEXT.md) · [Recommendations at ec48e46](https://github.com/lossyrob/simplex/commit/ec48e464bd84e784516def4cb5ab7015391c1a6a)

**How would we know a review practice helps?** The two tasks converged on this question. The README draft explains how a team can keep earlier deliveries working. It leaves implicit how the team might improve the reviews themselves. The proposed study gives one way to test a practice before adopting it.

### The opening and the principles

Keep the opening question, mention comparing designs and retain the checks on earlier deliveries and human responsibility. Add [one working principle](05-readme-intent.md#recommended-wording) about which checks exposed gaps, which missed them and what they cost. The replay still relies on the earlier endorsement through `c01`. The later learning principle is outside its six tracked passages. The recommendation remains editorial. The README, saved draft and trial inputs are unchanged.

### Finding an unstated requirement

The [proposed study](../design/omissions.md) asks whether trying to disprove a release recommendation helps a reviewer derive a necessary condition from available records. A reviewer must distinguish a real failure from a risk already covered and a question the evidence cannot settle. The proposed scorer sees the evidence and answer before learning which method produced it.

The pilot would use 12 reviews on two fictional projects. Its purpose is to decide whether replication is worthwhile. No cases were prepared and no sessions ran. The `pilot` task can wait. If selected, first challenge the fairness of a single case before committing to the comparison.

### Intake and next steps

The [new clarification on w029](../../feedback/discussion-1.md#w009) separated the restriction on editing from the classification rule that arrived later. I corrected the [description of the earlier simulation](../../experiments/alignment/recovery.md#what-we-learned-from-the-work-side), retained the results and [returned the interpretation on #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379910). The clarification adds a case for the next reuse test. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open.

Both approved tasks ran in the forecast order without further operator intervention. Keep two slots. The next pair examines reuse and distinguishes missing delivery from evidence that no longer holds. One more wave would assess the earlier evaluation reports and compare ways to review changed findings. That would exhaust the four eligible tasks. Changing the checker, preparing a blind case and obtaining independent coverage evidence would still wait. No following wave started.

**Verification.** The closing check matched all 21 discussion entries. The 66 tests, comparison with both saved outputs and correction rehearsal passed on Python 3.9, 3.10 and 3.11 on macOS. The root README and trial inputs matched the starting revision. Chrome checks covered the two recommendations, the deferred study decision, history and narrow layouts. These checks establish the state of the repository and the view. Whether the proposed prompt improves discovery remains untested.

## Turn 9

14 December 2026 · [Approved proposal](https://github.com/lossyrob/simplex/blob/f809c90307715ec88193bfc69ef7b072ac7858ef/NEXT.md) · [Experiments at 24edd7d](https://github.com/lossyrob/simplex/commit/24edd7d947a98cd954b661aea321c851210265c9)

**What makes an earlier answer safe to use?** A green check can belong to a different build. An unchanged document can conceal a lost finding. In both cases the useful question was what the specific decision relied on the last time someone checked.

### Reusing earlier work

In the [build simulation](../../experiments/alignment/reuse.md), checking the scope of each result took five reruns and three log lookups instead of nine reruns. It skipped no required check in the three cases. Reusing by task name would have cleared seven failing combinations out of ten possible outcomes. The investigator supplied the rule for when an earlier approval still applies. Revisit the result if another dependency matters or checking scope costs more than repeating the work.

A restriction arrived after one server test. A corrected log could prove the other server had passed without allowing anyone to rerun it. Keep evidence for a conclusion separate from permission for a new action.

### A decision that looks unchanged

The [README comparison](../../experiments/alignment/reconsider.md) produced the same draft with a missing connection, a reversed note, both faults and neither. To tell which repair to make we needed the expected finding, the decision record and the version reviewed. Where a record is absent the diagnosis remains uncertain. Even if everything matches, a reviewer could still overlook a contradiction.

### Intake and pause

[Digest 2 and its correction](../../feedback/discussion-1.md#digest-2) arrived before the wave. One reviewer retrieved all 13 decisive passages and earned no full hit. Counting side files removed the apparent gain on one blocker for the other reviewer. I [returned the results and asked about the interpretation](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20380553). The scores remain provisional. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open.

Both forecast tasks ran with no further operator intervention. Keep two slots for assessing the review results and comparing ways to catch meaningful changes to evidence. A later wave could test whether summaries preserve the qualifications that changed a decision, prompted by the repeated corrections on #1. That would exhaust the three ready tasks. Changing the checker, preparing a blind pilot and obtaining an independent case still wait. No follow-on work started.

**Verification.** The closing check matched all 24 discussion entries, including the reply. All 73 tests passed on Python 3.9, 3.10 and 3.11 on macOS. Both saved outputs matched and the correction rehearsal reopened both affected passages on each version. The root README, catalog, replay and trial inputs are unchanged. Chrome checks covered both results, both proposed tasks, history and layouts down to 320 pixels.

## Turn 10

14 December 2026 · [Approved proposal](https://github.com/lossyrob/simplex/blob/0151dd32463dece0c17d1ea7c7fc762b534119b1/NEXT.md) · [Results at e1fb63b](https://github.com/lossyrob/simplex/commit/e1fb63b49b8aeb14b961d4011b01470bbf755b2f)

**When is asking for evidence the right move?** In the local trial, two identical notes warranted opposite decisions because one source had been corrected. Asking for the source protected both decisions. In the work-side follow-up, a reviewer already had both sides of a contradiction. Getting those passages again would leave the harder question of what they meant for release.

### Where the release reviews fell short

The [two provisional pilots](06-release-reviews.md) showed no increase in blockers caught by listing requirements first. Counting side files changed partial credit but left full hits tied. Narrowing what counts as a hold changed one reported count. The follow-up identified a specific failure to connect available evidence. It cannot establish that every passage must be read, or that a more structured review would fix the problem.

Keep ordinary review as the baseline. No sign-off requested. Bring Rob a specific disputed example in its original environment if knowing what was available or warranted at the time would change the recommendation.

### Which source checks mattered

In the [local comparison](../../experiments/alignment/versions.md), one reviewer settled ten decisions and requested eight source comparisons for the other twelve. The reviewer given all sixteen pairs of passages settled all 22 decisions against the key. Neither made a wrong call. Assuming every open decision could stand would have missed six required reviews. Reopening them all would have added six unnecessary ones.

The two reviewers worked independently on constructed arrivals. We have no observation yet of a reviewer following through on those requests or of the time that would take. No new rule was installed.

### Intake and pause

Both tasks ran as proposed without further operator intervention. Discussion #1 had no changes at intake. I [returned the findings](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20380706) and asked how a specific request for missing evidence would be scored. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) remained unchanged and no PR was open.

The prior forecast left one ready task after this wave. Keep that comparison of shortened handoffs first. The findings add two possibilities. With two slots, next also design a test of connecting facts to release decisions. A later wave could follow the eight requests through to a fresh review. That would exhaust three eligible tasks. Changing the README checker, preparing the blind pilot and obtaining an independent example still wait. No following task started.

**Verification.** The closing discussion check matched all 25 entries including the reply. On Python 3.9, 3.10 and 3.11 on macOS, all 76 tests passed, both review inputs matched their recorded hashes, both saved outputs matched and the correction rehearsal flagged both affected passages. The README, catalog, replay and original fixtures are unchanged. Chrome checks covered the two results, all three queued tasks, history and layouts down to 320 pixels.

## Turn 11

14 December 2026 · [Approved proposal](https://github.com/lossyrob/simplex/blob/07069b6664a6ab7044eaf3627504fa970919cf2c/NEXT.md) · [Results at 6c944dc](https://github.com/lossyrob/simplex/commit/6c944dc095fab25ef3bc1f9d6798b59ca26783e2)

**What would we do differently if a missing detail came back?** Saying a review caught a blocker 19 days early sounds promising. Knowing that an audit had already named it changes the next test. To learn whether a reviewer can discover the problem independently, use the evidence from before the audit.

### Shortening a handoff

In the [four-account comparison](../../experiments/alignment/qualifiers.md), the short extracts took 36 words. Restoring the distinctions relevant to the selected decisions took another 72. The underlying paragraphs totaled 434. Removing the four words about how quickly both receivers noticed a missing assignment made no difference to whether they noticed. It would matter if we were checking response time.

These were manual cuts after reading the corrections. They show which questions the wording leaves open. We have no measurement of how often a fresh reader would make an error. A faithful summary can also preserve a mistaken source. In the delivery incident, checking receiver logs changed the diagnosis. Contributing sessions have no new reporting requirement.

### A release decision with the evidence in view

[Digest 3](../../feedback/discussion-1.md#digest-3) confirmed the account of the second blocker. Neither earlier scoring key judged a request by whether the reviewer already had the decisive evidence. The [proposed comparison](../design/connections.md) gives both methods the same explicit requirement and passages. It asks whether a reviewer connects them to the correct action, including clearing a resolved concern and asking a useful question when a fact really is missing. No cases were prepared and no sessions ran.

### Intake and pause

Both approved tasks ran in forecast order. No operator intervention was needed. The [reply on Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20381293) asks whether the design preserves the distinction between a missing record and a record that never reached the reviewer. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open.

As forecast, the only ready task left is following the eight requests for evidence from [Crank 10](../../experiments/alignment/versions.md). Propose one slot for that task. Without the pause it would run next, then nothing else could start on the current record. Changing the README checker and preparing the earlier discovery study can wait. The coverage question still needs an independent example. No later work started.

**Verification.** All 27 Discussion #1 entries matched at the closing check. The 76 tests, both saved output comparisons and correction rehearsal passed on Python 3.9, 3.10 and 3.11 on macOS. All three reproduced the same word counts. Removing each of the twelve source extracts in memory triggered a failed match. This checks the text and counts only. Chrome checks covered both results, the single proposal, history and layouts down to 320 pixels.

## Turn 12

14 December 2026 · [Approved proposal](https://github.com/lossyrob/simplex/blob/0f0f49c4249500d9c1c3cbe4b5c8cddee00b1e1c/NEXT.md) · [Review at e6aa521](https://github.com/lossyrob/simplex/commit/e6aa52161576ed98e45264c3ba8a83b0cf879a8e)

**Resume an interrupted review when its earlier judgments still apply.** The fresh reviewer finished seven of eight requests without redoing settled work. The first request covered two judgments about a fleet check. A revision notice said the source had changed. With the new passage withheld, the reviewer asked for that passage and left both judgments open. No action is needed from Rob on this synthetic case.

### What it cost to continue

The [comparison](../../experiments/alignment/resume.md) preserved the ten earlier decisions and resolved ten more in agreement with the full review. The second reviewer received the requested passages directly. Finding them in a real project remains untested.

Starting at the interruption, the follow-up required 7,141 bytes against 11,682 for a restart with the same missing passage. Counting the initial review as well, both rounds took 12,316 bytes against 11,774 for the original complete review. The repeated context outweighed the shorter source excerpts. These are input sizes only.

### What the pause cost

The one forecast task ran. No approved work was discarded, repeated or redirected. The missing passage was an intentional control. An earlier operator checkpoint would not have changed the comparison. There were zero mid-wave questions for Rob and no new risk decisions, with one result and one continuation choice at the pause. Actual reading time is unknown.

Discussion #1 matched at intake. I [returned the result](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20381921) and asked about the difference between missing evidence and difficulty finding its version. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open.

### The working agent question

The [project goal](../design/overview.md#direction) reaches further than recovering evidence during review. Could an agent notice an earlier commitment while a workaround is still cheap to change? The next proposal includes investigating how to test this fairly. An implementer should have an ordinary task and access to the history as it existed then. Highlighting the decisive document would remove the very search we want to observe.

The comparison should distinguish what was explicitly accepted from what the agent assumed, whether implementation evidence challenged the plan or the goal, and whether a question actually required human judgment. Include a harmless alternative. Keep the evidence for timing and rationale, the cost of setup and maintenance, and any needless interruptions visible. This is a question for design review. No study was designed or started this turn.

### Proposed cadence trial

The previous ready queue is exhausted. Rob asked for a trial of [variable wave size](04-cadence.md#what-would-change-the-recommendation) where the work permits it. Propose **three independent investigations** for one wave. The first can use the existing project goals to assess the working-agent comparison. The second can use the earlier [withdrawal example](../../experiments/alignment/pending.md#observations) to ask which commitments survive. The third can measure the source of repeated reading in the frozen [two-round review](../../experiments/alignment/resume.md#did-the-handoff-save-reading). Each can finish in a separate note without consuming another result.

At the next pause, record any work repeated or discarded, when a decision could have prevented it, and operator questions, decisions and reading burden. Distinguish measured effort from estimates. Keep consequential choices and operating changes for smaller, separately authorized waves. No permanent cap change follows from this proposal.

If continued, those three tasks would run together and exhaust the currently eligible queue. The README checker change and the earlier blind study can wait. The coverage comparison still awaits an independent case. No next-wave work started.

**Verification.** The closing discussion check matched all 28 entries including the reply. On Python 3.9, 3.10 and 3.11 on macOS, all 79 tests passed, both saved outputs matched and the correction rehearsal reopened both affected passages. All three review input hashes matched and the reconstructed follow-up was byte-identical to the reviewer's file. Chrome checks covered the result, the three proposals, history and layouts down to 320 pixels. The README, checker and original trial fixtures are unchanged.

## Turn 13

14 December 2026 · [Starting proposal at 38826ce](https://github.com/lossyrob/simplex/blob/38826ce72a8e1cfdae467fba93cc18684e19463b/NEXT.md) · Personal checkout only

**Ordinary search matched the extra topic links in both implementation comparisons.** Each agent found the decision before editing. More importantly, when the owner later reversed which card could safely be shortened, both new agents changed their fixes. I would keep ordinary search as the baseline and first check whether a harder comparison is feasible in the project's own history.

### What ran and why

Rob authorized one block of up to seven iterations. The three forecast investigations started independently. For this block only, the implementation design could lead to small synthetic checks. Each fresh implementation consumed a separate iteration. The generated pause counts three task slots. Its “No follow-on work started” refers to the next wave. Four follow-up runs took place within the implementation slot, bringing the block to seven iterations.

| Iteration | Question | Result and consequence |
|---|---|---|
| 1 | [How can we observe a working agent?](../design/implementation.md) | Measure decision lookup before the first code save, behavior, explanation and avoidable escalation. A final correct answer alone cannot show timely discovery |
| 2 | [What survives withdrawal?](../../experiments/alignment/withdrawal.md) | One reconstruction, 13 passing tests. Identical code left work due now, deferred without a date, or already supported under a changed target. The owner decision matters |
| 3 | [Can less text help?](../../experiments/alignment/reading.md) | Four exact reconstructions. Resuming saved 742 bytes over restarting. From the beginning two indexed rounds took 7,485 bytes versus 4,823 once. Prefer one review when starting fresh under these conditions |
| 4 | [Ordinary implementation](../../experiments/alignment/implementation.md) | Agent found the decision and kept the exact heading on Cove. Eight checks passed |
| 5 | Same ticket with automatic topic links | Same correct behavior, eight checks passed. The tie left open whether the agents would adapt if the controlling decision changed |
| 6 | Topic links after an owner reversal under another topic | Agent switched the protected layout to Rowan. Eight checks passed |
| 7 | Ordinary search on the same revised history | Agent also switched. Eight checks passed. The change tested actual adaptation but showed no added benefit from links |

Both agents in each pair could open all 13 records within budget. This is a weak test of search difficulty. All four reported an expected failure on the original bug. No final implementation failed, no review file failed to reconstruct, and no session was retried. The [implementation record](../../experiments/alignment/implementation.md#costs-and-failures) accounts for 72 reported commands, 39 record opens and 753 bytes of added pointers. Setup, maintenance time and actual human reading time are unknown.

### What changed at intake

[Digest 4 and w031](../../feedback/discussion-1.md#digest-4) corrected two cases where the decisive record existed outside a selected snapshot. I corrected the earlier description and marked the distinction in the [proposed scoring design](../design/connections.md#how-to-grade-a-request). The three starting questions still held. [Issue 2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged at intake and no PR was open. Only the personal repository was checked. No outbound message or publication.

### Was an earlier checkpoint needed?

No initial result required another to be redone. The reversal test deliberately changed one record after the first tie. A pause there could have redirected two implementation runs toward measuring reading cost instead. I chose the reversal because it could distinguish respecting an updated commitment from a lucky fixed choice. No consequential scope or risk choice arose. Zero mid-block requests to Rob, three findings and one proposed next decision at this pause. The extra work saved an approval round for the follow-ups. One block cannot establish a good permanent limit.

### What remains

The bounded block is over. Propose one feasibility review of personal history before investing in further trials. Without the pause that review alone would be eligible. The earlier README decision and blind comparison remain deferred. The independent coverage example still waits. No next turn, protocol change or release decision is authorized.

**Verification.** All 29 personal discussion entries matched at the pause. On Python 3.9, 3.10 and 3.11 on macOS, 81 checkpoint tests passed, both saved outputs matched, the correction rehearsal reopened both affected passages, and the handoff sizes and all 32 behavior checks reproduced. Chrome checks covered the three results, history, proposed task and widths down to 320 pixels. The root README, original fixtures, checker, scheduler and view generator are unchanged. Results remain local.

## Turn 14

14 December 2026 · Approved proposal in local revision `c4b63f4` · Personal checkout only

**Drop the Git status case.** We wanted to know whether an implementer would discover an earlier commitment before choosing a fix. The [historical assessment](07-history.md) found that normal intake led straight to a report explaining why Git showed a change after refreshing an unchanged file. No separate decision in the records examined was needed to reach that diagnosis. Removing the clue would distort the original work.

**Scope and cost.** One feasibility check ran as forecast. One case examined, zero trial materials, comparisons, retries or mid-turn requests to Rob. No implementation or policy changed. Wait for an ordinary task where the choice of fix depends on an earlier decision outside the request.

**Intake and pause.** At both boundaries, all 29 entries on Discussion #1 matched, [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and there were no open pull requests. Those current checks were separate from the historical evidence. Nothing was posted or published.

**If the pause lifted.** No recorded task could start. The README check and the separate blind release study can wait for Rob. The two review questions still need an independent example from ordinary work. No decision is due now.

**Verification.** On Python 3.9, 3.10 and 3.11 all 81 tests passed, both saved outputs matched and the correction rehearsal reopened both affected passages. The private view showed one result, zero ready tasks, zero conditional tasks and three waits. Chrome checks covered the assessment, turn record, pause report, history, local task links and layouts down to 320 pixels.

### After the pause

- **Clarified** [What should Simplex do after fourteen cranks?](08-design-review.md). The review proposes following one commitment through a change of plan. No new work has been authorized.
- **Verified** [Rob reviewed all three sets of scores](../../feedback/discussion-1.md#score-review). The figures and the disputed run stand. What the results mean for the design remains open.

## Turn 15

14 December 2026 · Local revision `7abd1cd` · One commitment, one wave

**What changed.** The previous forecast had no eligible work. Rob [chose the integrated direction](../intent/design-review.md#after-fourteen-cranks) and approved the [bounded trial](08-design-review.md#proposed-next-step). The operating queue now points to [a separate, executable plan](09-commitment.md) for the two README selection claims. Its hypothetical tasks stay outside the queue. The [current recommendation](../../experiments/alignment/selection.md) is draft advice only.

**What we learned.** The same file came back twice. After a simple loss, the historical citation could be used again. After a withdrawal, restoring the old text left the withdrawal unexplained. My first implementation cleared both. The corrected expectation failed at notice 9, then passed after the handoff preserved unreviewed versions. A harmless heading change still costs a review.

**Attention and pause.** Ten fresh Python processes recovered the intended plans. No independent reader has tried either handoff. One request for permission to use two fresh subagents is pending. That comparison is the one proposed continuation when authorized. Even without the pause, no recorded task can start under current authority. The earlier README and blind study choices can wait. The field example remains unavailable.

**Coordination.** All 30 entries on Discussion #1 matched at intake and at the pause. [Issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no pull request was open. Rob asked us to consider the purpose of the other instance. The [proposal](09-commitment.md#what-to-propose-to-the-work-side) would keep the evaluations and add one ordinary obligation alongside them. No work-side request, publication or change of mandate.

**Verification.** All 87 tests passed on Python 3.9, 3.10 and 3.11. Both saved outputs matched. The correction rehearsal reopened the two expected passages. A dashboard check exposed a reference to the root README outside the private view. I verified the text against the published revision, pinned that reference and rechecked the handoff after adjusting the note. Chrome verified the recommendation, question, history, local links and layouts down to 320 pixels. The root README, normal replay, checker, scheduler and dashboard code are unchanged.

## Turn 16

14 December 2026 · Starting pause `0544abf` · One task, two independent readers

**[Both readers handled all ten notices](10-readers.md).** Each preserved the assumption about B and distinguished a recovered file from an unexplained reversion. Both cleared a harmless edit, including the reader whose plan recommended inspection. Neither requested a decision from Rob. Keep the short note as the default for this case. The reader with the plan requested 41,315 bytes across 12 calls. Ordinary search returned 85,959 bytes across 31 calls. One pair leaves the cause of the difference open.

**Intake and reply.** At intake the [new work-side result](../../feedback/discussion-1.md#structured-join-spike) motivated scoring justified changes in action separately from warnings. Rob explicitly requested the [reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20392116) before starting the comparison. I posted and verified it in the existing thread. It proposes following one shared limit through ordinary work alongside the controlled comparisons. The work-side purpose remains theirs to decide. No additional post or work-side access. The two versions added at intake brought the reviewed count to 32. All matched after intake and again at the pause. [Issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open.

**Scope and pause.** The preceding forecast had no automatic starts. Rob's go-ahead for the recommended two-reader comparison cleared that wait. I used one slot with the prior finish conditions. The post was separate from the reader task. The readers had no communication or publication authority. All calls succeeded, no session needed a retry and no mid-wave decision was required.

**If the pause lifted.** One proposed investigation would follow the changed source to other consumers. Both readers found an additional link in the README. The next test would distinguish an actual repair from a reference that needs no work. The README adoption and blind study decisions can still wait. The independent field example has not arrived. No next wave started.

**Verification.** All 87 tests passed under Python 3.9, 3.10 and 3.11. Both saved outputs matched and the correction rehearsal reopened both affected passages. The [comparison](10-readers.md#reading-and-setup) reproduced all 43 lookup sizes under each interpreter. Both disposable trees matched the common source digest before cleanup. Chrome verified result links, both answers, the proposal, history and widths down to 320 pixels. No new default, README edit or checker change.

## Turn 17

14 December 2026 · Starting pause `fce9214` · One task, three disposable copies

**[One repair fixed 13 links](11-consumers.md).** In the separate withdrawal case, all links worked. I would reassess four passages. Reading only links to the withdrawn section missed two, including a handoff that says the run confirmed a report. An unused heading changed without consequence. Filename search found all 14 links, matching the scanner. Keep search for this case and check why a passage relies on the source before deciding what to hold.

**Scope and cost.** One wave used the one forecast slot. This was my reading of a known case. The scanner left all 5,577 bytes of matching lines to read on withdrawal. Repeating each notice added no new repair or review locations. No operator intervention was needed. The real source, README, checker and work-side process are unchanged.

**Coordination.** All 32 entries on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20392116) matched at intake and at the pause. [Issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open. No new post.

**If the pause lifted.** [One task](11-consumers.md#proposed-next-crank) would check whether existing claim records help reach README assertions that lack a link on the same line. The earlier adoption and blind study decisions can wait. The independent field example remains outstanding. No follow-on work began.

**Verification.** All 90 tests passed under Python 3.9, 3.10 and 3.11. The comparison reproduced all three cases on each version. Both saved outputs matched and the correction rehearsal reopened the two expected passages. Chrome verified the private result, the handoff example, the proposal, history, local task links and layouts down to 320 pixels.

## Turn 18

14 December 2026 · Starting pause `44b874a` · One task, one simulated withdrawal

**[One withdrawal produced three recommendations](12-unlinked.md).** The normal replay still proposed both edits after the file changed. With an explicit correction it withheld both. The separate check of the short recommendation questioned only the historical account. That matches my assessment. Both reproductions support describing the checker's behavior. Neither settles the withdrawal. Keep one request for both historical citations. The live result still depends on B passing on this build.

**What the records bought.** A filename search with context reached six of eight uses including both citations. Searching for `catalog` too reached all eight. The existing records found all eight but omitted the hypothetical setup unless I included context. Then they returned 3,450 bytes against 4,145 for broader search, plus 6,287 bytes of structured input for software to process. Keep the records for repeated checks. For this one-off review I would read the three short documents. One investigator scored a familiar case.

**Scope and coordination.** The one approved task used the forecast slot. No mid-wave decision or change to the real README, checker, saved examples or work-side process. All 32 entries on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20392116) matched at intake and at the pause. [Issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged. No PR was open and no message was sent.

**If the pause lifted.** [One preview](12-unlinked.md#proposed-next-crank) would put the best-supported wording next to the actual patch and show what would change on withdrawal. It leaves adoption and publication to Rob. The earlier checker and blind study choices can wait. The independent field example remains outstanding. No follow-on work started.

**Verification.** All 93 tests passed under Python 3.9, 3.10 and 3.11. Each version reproduced the six reading comparisons, two catalog runs, live result and three responses to withdrawal. Both saved outputs matched. The separate correction rehearsal reopened both expected passages. Chrome verified the result, short recommendation, turn record, proposal, history, task links and widths down to 320 pixels.

### After the pause

- **Clarified** [Did the obligation reach the place where someone acts?](../../feedback/discussion-1.md#discovery-and-maintenance). The work-side field report sharpened the proposed README preview. Check what a reader actually receives. Whether maintenance prevents a wrong action remains open.
- **Intent** [Maintaining an evolving understanding](../intent/design-review.md#maintaining-an-evolving-understanding). Rob endorsed this capability and wants the interface to work across agent platforms. What a new question should cause Simplex to revisit remains open.

## Turn 19

14 December 2026 · Starting pause `e8d9b9a` · One preview in the one forecast slot

**[Read the proposed wording](13-preview.md).** The saved patch's summary left out the assumption that B passes on this build. The new summary carries it on its own. In the simulated withdrawal, only the historical sentence changed. The neighboring explanation now describes how the checker works. I inspected the resulting text in both temporary copies. Nothing was published or changed in the actual README, saved patch or checker.

**What remains open.** The replay could no longer locate three passages in the new draft. The separate plan lost track of the two it follows in both the saved patch and the preview. Reconcile wording before requesting fresh evidence. For now, use the preview beside the existing note for review. The [discussion about the two definitions](../intent/design-review.md#how-the-two-definitions-fit) is separate from the authorized preview. No change of purpose or default was adopted.

**Coordination.** The [work-side answer](../../feedback/discussion-1.md#what-the-traces-establish) corrected an inference about a checklist step. It was unchecked when edited. Execution is unknown. The clarification supports inspecting what reached the draft. I recorded the new entry at intake. All 35 entries matched at the pause. [Issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open. No reply was needed.

**If the pause lifted.** [One handoff](13-preview.md#proposed-next-crank) would test whether the next participant can distinguish an editorial change from a new claim requiring evidence. No follow-on work started. The earlier checker and blind study decisions can wait. The field comparison still lacks an independent case.

**Verification.** All 93 tests passed under Python 3.9, 3.10 and 3.11. Each reproduced the saved patch, intact preview and withdrawal read-back with the same location warnings. Both saved outputs matched and the correction rehearsal reopened the expected passages. Chrome verified the private preview, design discussion, proposal, history, source links and layouts down to 320 pixels.

### After the pause

- **Intent** [One project and many software factories](../intent/design-review.md#one-project-and-many-software-factories). Rob wants to run the full Simplex loop while other factories can read or help maintain the same project knowledge. Which operations they need to share remains open.

## Turn 20

14 December 2026 · Starting pause `dec4576` · One handoff in the one forecast slot

**[Two sentences needed different decisions](14-meaning.md).** Rephrasing the assumption about B preserved the meaning. Claiming B passed would require a matching result. I recommend keeping the conditional sentence for this synthetic example. The tools produced identical reports, suggested diffs and plans. The existing warnings about where to find the passages continued. A reader looking only for new work could miss the stronger claim. The [handoff](14-meaning.md#the-handoff) points to both the current and conditional answers.

**Coordination.** Before the wave, Rob requested a dedicated thread on cooperation across software factories. I opened [Discussion #3](https://github.com/lossyrob/simplex/discussions/3) in Ideas and verified the text and both pinned sources. Its opening post carries the design context because GitHub's trial branch was eleven commits behind this checkout. No branch was pushed. The thread is separate from [Discussion #1](https://github.com/lossyrob/simplex/discussions/1), where all 35 entries matched at intake and the pause. [Issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) was unchanged and no PR was open.

**If the pause lifted.** The [first reply on #3](14-meaning.md#what-the-first-factory-reply-changes) arrived during verification and supplied an invented handoff between factories. I would use [one local rollback demonstration](14-meaning.md#proposed-next-crank) ahead of a late review of the README. No new work started. The checker and blind study decisions can wait. The field comparison still needs an independent case.

**Verification.** All 93 tests passed on Python 3.9, 3.10 and 3.11. The same replay output and plan comparison held on all three. Both saved outputs matched and the separate correction rehearsal reopened both expected passages.

### After the pause

- **Clarified** [Same status, different remedy](../../feedback/discussion-1.md#same-status-different-remedy). A work-side replay missed a change that made the earlier fix inadequate. The proposed rollback demo now asks whether the next action changes while the answer stays open. The forward comparison is pending.

## Turn 21

14 December 2026 · Starting pause `974c555` · One demonstration in the one forecast slot

**[The test might already have run](15-rollback.md).** A release planner wanted to know if build 7 could read files saved by build 8. A closed ticket covered only build 8 reading its own file. A comment gave the planner a reason to look for the result before scheduling another run. Only the test report answered the question. The unrelated menu edit left all three answers intact.

**What changed for the design.** Updating only when a check changed status left one stale instruction. A careful reader following the edits could reach the same four answers with less reading than the view required after setup. No test run was shown to have been saved. Keep the evidence and next action together in this example. No new reporting duty or decision for Rob.

**Coordination.** The [forward result on #1](../../feedback/discussion-1.md#a-quiet-stream-can-hide-stale-work) prompted checking the full list of outstanding work and a change in paragraph placement. All 37 entries matched at the pause. The [factory example on #3](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) and [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) were unchanged. No open PR or new request. The demo stays local.

**If the pause lifted.** I would [check a later correction](15-rollback.md#proposed-next-crank) against a short linked note before adding machinery. That is the only ready task. It has not started. The README and study decisions can wait. The field comparison still needs an independent case.

**Verification.** All 99 tests passed on Python 3.9, 3.10 and 3.11. Both saved outputs matched. The separate correction rehearsal reopened both expected README passages. Chrome verified the demo at five widths from 320 to 1280 pixels, including backward navigation and keyboard selection. The operator view linked to the evidence, source excerpts and proposal.

## Turn 22

14 December 2026 · Starting pause `704136d` · One comparison in the one forecast slot

**[A refreshed view gave the wrong advice](16-reopen.md).** The fictional rollback run used Bay.note. Arrange the missing Harbor.note check. Both same-build passes stand. The control changed the report time and required no work. In both copies the rebuilt view showed zero open checks. The short note alone made the same mistake. Following its link exposed the correction. The original example stays unchanged.

**What to bring to Rob.** Rob asked for a way to reduce routine approvals while preserving judgment. I recommend [one trial of two named cranks](16-reopen.md#when-to-pause), retaining a verified checkpoint after each. No standing change to the loop. No design decision is needed to complete this comparison.

**If the pause lifted.** [Crank 23](16-reopen.md#proposed-next-crank) would trace a further correction through our own handoff. [Crank 24](16-reopen.md#conditional-second-crank) would compare two ways to catch a miss only if the first result warrants it and Rob authorizes the pair. The queue forecasts both waves assuming success. No follow-on started. The two earlier decisions can wait and the field comparison still needs an independent case.

**Coordination.** All 37 entries in [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20399273) matched at intake and at the pause. The [example on #3](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) and [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) were unchanged. No open PR or outbound post.

**Verification.** Python 3.9, 3.10 and 3.11 reproduced both outcomes. The six existing demo tests passed in both rebuilt copies despite the wrong action in one. Chrome verified the visible advice and the correction behind it. All 99 project checks passed on each version, the saved outputs matched and the separate correction rehearsal reopened both expected README passages. The operator view showed one ready task, one conditional task and three waits.

## Turn 23

14 December 2026 · Starting pause `7ea68b9` · First checkpoint of the approved pair

**[The evidence was four clicks away](17-trace.md).** In a disposable copy a witness described another rollback run on Harbor.note. Find its report before arranging another. The timestamp control still called for a test. Both refreshed overviews gave the earlier instruction. The first missed update was in the short handoff next to its source.

**Boundary decision.** One task used the forecast slot. The new lead changes the action without proving a pass. The control and the link trace explain the miss. Under Rob's approval for this pair, the only eligible follow-up is the [comparison of two reading strategies](16-reopen.md#conditional-second-crank). Keep all three earlier waits. No new authorization or change of direction is needed.

**Coordination.** All 37 entries on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20399273) matched at both boundaries. The [factory reply](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) and [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) were unchanged at intake. No open PR or new outreach.

**Verification.** Both full-history traces and all 99 project checks passed on Python 3.9, 3.10 and 3.11. Both saved outputs matched. The separate correction rehearsal reopened the two expected passages. Chrome verified the four-click path in each copy and the intermediate checkpoint's evidence and single proposed follow-up.

## Turn 24

14 December 2026 · Starting checkpoint `f8e8e31` · Second checkpoint of the approved pair

**[Read beyond the link](18-reread.md).** A new lead on a rollback test could save a duplicate run. Checking the linked section missed it when the same update appeared elsewhere. Reading the whole file gave the right action in all four variants. It took two more reviews including one harmless change. Of 9,300 bytes presented, 8,648 were repeated.

**How the pair went.** The [first investigation](17-trace.md) identified the stale instruction. Its planned follow-up used the single forecast slot. One approval interruption saved. No consequential choice, missed intervention or material rework from continuing. The archive rehearsal needed repeating with local history. [Review burden](18-reread.md#how-the-pair-went) still needs Rob's judgment. No operating change adopted.

**If the pause lifted.** I would compare a real [change with its surrounding context](18-reread.md#proposed-next-crank) against reading the full documents. [Delivery to both readers](18-reread.md#conditional-second-crank) follows only if there is a specific change worth tracing. This is a proposal for a second pair. Neither task has started. Keep the earlier README and study decisions deferred and the field comparison waiting for independent evidence.

**Coordination.** All 37 entries on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20399273) matched at intake and the pause. The [example on #3](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) and [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) were unchanged. No open PR or outbound post.

**Verification.** The four variants reproduced the same reading counts on Python 3.9, 3.10 and 3.11. All 99 checks passed on each. The saved outputs matched and the separate README rehearsal reopened the expected passages. Chrome verified both checkpoints, result links and the conditional proposal on desktop and down to 320 pixels.

## Turn 25

14 December 2026 · Starting pause `94ce716` · First checkpoint of the second approved pair

**[The historical change was recoverable](19-changes.md).** Add a comment claiming rollback passed before the matching result. Look for that result before repeating a test. The nearby lines and one linked section recovered the earlier checks in 10,147 bytes versus 143,670 across all five changed files. The later record confirmed all four actions. The source already contained a human-readable interpretation of the change.

**Boundary decision.** Rob confirmed the prior combined report worked. The one forecast task established a specific change to the plan with a source. The [delivery comparison](18-reread.md#conditional-second-crank) can proceed under the same approval. No change to the three waits or operating rules.

**Coordination.** [Three planned studies](../../feedback/discussion-1.md#three-proposed-work-side-studies) arrived at intake with no results. Rob separately authorized the [methods reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20401598). I verified its text and parent. No case material passed between environments. All 39 entries matched after posting and at the checkpoint. [Discussion #3](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) and [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) were unchanged at intake. No open PR.

**Verification.** Python 3.9, 3.10 and 3.11 reproduced the text sizes and passed all 99 checks. The saved outputs matched and the separate correction rehearsal reopened both expected passages. Chrome verified the evidence, linked comparison and conditional second task.

## Turn 26

14 December 2026 · Starting checkpoint `dcb31d1` · Second checkpoint of the second approved pair

**[One title reached both readers](20-delivery.md).** The historical proposal asked whether a new claim changed the work. In a disposable copy I put the concrete action in the existing title. The agent's pause report and Rob's overview both showed it. Updating the finish condition too made the added test explicit. A repeated notice appeared twice, with one queued task.

**Cadence.** One comparison took the single forecast slot. [Recovering the historical action](19-changes.md) and checking its delivery saved one approval interruption. The [separate methods reply](../../feedback/discussion-1.md#three-proposed-work-side-studies) needed one decision at intake. No material rework or missed intervention arose from continuing. Rob confirmed the earlier combined report worked.

**If the pause lifted.** I recommend [a trial of up to three cranks](20-delivery.md#how-the-second-pair-went). Check the README opening against the evolving purpose. If there is a material gap, prepare a disposable preview. A comparison by two fresh readers waits for Rob's explicit approval and a defensible draft. The other three waits remain separate. No follow-on started.

**Coordination.** All 39 entries on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20401598) matched at intake and the pause. [Discussion #3](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) and [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) were unchanged. No open PR or additional reply.

**Verification.** Ten delivery variants reproduced on Python 3.9, 3.10 and 3.11. All 99 project tests passed on each, both saved outputs matched and the README rehearsal reopened the expected passages. Chrome verified the notices, proposals, task details, sources and history in the copies. The current dashboard showed both checkpoints, one ready task, one conditional task and four waits down to 320 pixels.

## Turn 27

14 December 2026 · Starting pause `507d4ad` · First checkpoint of the approved three-crank trial

**[Would a team need to switch tools?](21-purpose.md)** The README explains the problem and human responsibility. The earlier draft adds planning and maintenance. Both leave a reader to find the collaboration goal and the limits of the working local example elsewhere. This is a specific gap worth testing. We have no evidence yet that a reader would misinterpret it.

**Boundary decision.** One task filled one slot. The [reader questions and criteria](21-purpose.md#reader-questions) are recorded before drafting. Rob approved the three-crank trial including two independent read-only agents if there are two credible versions. That clears the authorization wait. The [disposable preview](20-delivery.md#conditional-preview) can proceed. Keep the other three waits. No decision about direction or the real README was taken.

**Coordination.** All 39 entries on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20401598) matched at intake and the checkpoint. [Discussion #3](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) and [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) were unchanged. No open PR or outreach.

**Verification.** All 99 checks passed on Python 3.9, 3.10 and 3.11. Both saved outputs matched. The separate rehearsal reopened the two expected passages. Chrome verified the plan, source and forecast at desktop and phone widths.

## Turn 28

14 December 2026 · Starting checkpoint `95fe6ce` · Second checkpoint of the approved three-crank trial

**[A two-paragraph preview](22-opening.md)** lets a team distinguish intended collaboration from an available local checkpoint. The question, catalog example and principles stay the same. The opening and two links add 214 bytes.

**Boundary decision.** One task used the forecast slot. The [disposable adoption check](22-opening.md#what-would-break-on-adoption) exposed two dependencies on the earlier text. That matters before adoption. Both texts can still be compared as readings of the project. No unexplained failure, live edit or change of direction. The only next task is the [authorized independent comparison](20-delivery.md#conditional-reader-check). Three earlier waits remain.

**Coordination.** All 39 entries on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20401598) matched at intake and the checkpoint. [Issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) and the [factory discussion](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) were unchanged. No open PR or new post.

**Verification.** Python 3.9, 3.10 and 3.11 reproduced both text hashes and the changed opening assessment. All 99 live checks passed, both historical outputs matched and the separate correction rehearsal reopened the two expected passages. Chrome verified the dashboard, links and proposal.

## Turn 29

14 December 2026 · Starting checkpoint `d74fadc` · Third checkpoint of the approved trial

**[What the readers understood](23-readers.md).** On the first pass only the draft reader recognized that teams could keep different workflows. Both got there after reading more. Both kept risk acceptance with people. The [draft](22-opening.md#proposed-opening) is worth further review. The live README is unchanged.

**Important limit.** Both sessions reported earlier project context despite starting without a conversation fork. Neither reported the other version or this study's scoring criteria. Keep the [answers](../../experiments/alignment/opening-readers.md) as editorial observations. Exclude them from claims about completely fresh readers.

**Cadence.** One reader comparison filled the final forecast slot. Three checkpoints on one approval saved two routine interruptions. No mid-block decision or rework caused by continuing. There is no standing increase in the cap.

**If the pause lifted.** I would [trace the two replay dependencies](23-readers.md#proposed-next-crank), then conditionally [rehearse the opening change](23-readers.md#conditional-rehearsal) and [challenge the result](23-readers.md#conditional-challenge) in disposable copies. No follow-on started. The two earlier decisions can wait. The field comparison still needs independent evidence.

**Coordination.** All 39 entries on [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20401598) matched at intake and at the pause. The [factory discussion](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) and [issue #2](https://github.com/lossyrob/simplex/issues/2#issuecomment-7684857713) were unchanged. No open PR or external post.

**Verification.** Both README hashes and the other 148 files in each temporary copy matched before and after reading. I removed the copies. All 99 live checks passed on Python 3.9, 3.10 and 3.11. Both saved outputs matched and the correction rehearsal reopened the expected passages. Chrome verified the three checkpoints, answers, source links and forecast down to 320 pixels.

## Turn 30

14 December 2026 · Starting checkpoint `56e53ac` · First of three conditionally approved checkpoints

**[What has to survive an edit](24-protections.md).** The saved patch can change for an innocent reason and stay identical under a consequential change. The four-history test and a separate build experiment rely on the original input. The current review needs today's README.

**Forecast.** One trace filled the one slot. No evidence needs to be discarded. Continue to the [disposable rehearsal](23-readers.md#conditional-rehearsal) under the same approval, then challenge it only if both answers survive. The two deferred decisions and the independent field case still wait.

**Coordination.** Recorded [two new study updates](../../feedback/discussion-1.md#reconstruction-and-blind-judgments) at intake. Preserve the distinction between a verdict and the action it supports. All 41 entries on Discussion #1 matched at the pause. Issue #2 and Discussion #3 were unchanged. No open PR or outreach.

**Verification.** All 99 tests passed on Python 3.9, 3.10 and 3.11. Both saved outputs matched. The correction reopened the same two catalog passages. The four input comparisons used the working replay without editing its files.

## Turn 31

14 December 2026 · Starting checkpoint `aa06d18` · Second of three conditionally approved checkpoints

**[Rehearsal in a disposable copy](25-rehearsal.md).** The original three suggestions still replayed. After a simulated choice, the opening was present and both catalog suggestions stayed pending. Corrections to different evidence reopened different work. The older build experiment gave identical output.

**Forecast.** One rehearsal filled the one slot. Both inputs worked without a new policy. Continue to the [authorized challenge](23-readers.md#conditional-challenge). The earlier decisions and field evidence still wait. No real opening, checker, example or default changed.

**Coordination.** Discussion #1 matched all 41 entries at both boundaries. Issue #2 and Discussion #3 were unchanged at intake. No open PR or external post.

**Verification.** On Python 3.9, 3.10 and 3.11 the clone passed all 99 tests on the ordinary input and on each of two separate challenges. The live checkpoint also passed all 99, matched both saved outputs and reopened both expected passages on correction. Temporary copies removed.

## Turn 32

14 December 2026 · Starting checkpoint `74dc741` · Third and last checkpoint in the approved block

**[Which warnings would disappear?](26-regression.md)** The rehearsal flagged all five unreviewed changes to the new opening. It missed the loss of “synthetic” from the description of the evidence and a new promise of automatic sharing across tools. Both changes used to trip the historical comparison. Both versions missed the reversal of who accepts risk. Keep the live checks in place.

**Forecast and attention.** The third task filled the third planned slot. One approval covered three checkpoints, avoiding two routine interruptions. The first challenge run exposed a mistaken failure count in my test harness. Correcting it required no design choice or rework from deferring a pause. The result changes the recommendation about adoption. No real wording, checker, earlier evidence or authority changed.

**If the pause lifted.** I would [show what an approved change left uncovered](26-regression.md#proposed-next-crank), then conditionally [test a late review against a newer edit](26-regression.md#conditional-follow-up). Both are proposals. The older decisions on the catalog checks and discovery study can wait. The field comparison still needs independent evidence.

**Coordination.** Discussion #1 matched all 41 entries at both boundaries. Issue #2 and Discussion #3 were unchanged. No open PR. The [methods question](../../feedback/discussion-1.md#reconstruction-and-blind-judgments) remains local under the block's outreach limit.

**Verification.** On each of Python 3.9, 3.10 and 3.11 the 18 changed inputs gave the same pattern of stops and misses. All 99 live checks passed, both saved outputs matched and the correction reopened the expected two passages. Chrome verified the three checkpoints, evidence and next proposal down to 320 pixels.

## Turn 33

14 December 2026 · Starting checkpoint `be2ce14` · First of two conditionally approved checkpoints

**[One changed line, two decisions](27-uncovered.md).** All five kinds of change outside the opening were visible. A reviewer could keep “compact” and still need to restore “synthetic.” The six differences with context took 4,473 bytes compared with 18,542 for the whole documents. Neither measure establishes what someone would understand.

**Forecast.** The one planned comparison filled the slot. No new authority was needed. All consequential changes surfaced, so continue with the [approved test of a partial and late review](26-regression.md#conditional-follow-up). Two operator decisions and the independent field case still wait.

**Coordination.** Discussion #1 matched all 41 entries at intake and at the pause. Issue #2 and Discussion #3 were unchanged at intake. No open PR or outreach.

**Verification.** The seven inputs gave identical outcomes and text counts on Python 3.9, 3.10 and 3.11. The changes reconstructed each document. All 99 live tests passed on each version. Both saved outputs matched and the correction reached the two expected passages. Chrome opened the evidence and next condition down to 320 pixels.

## Turn 34

14 December 2026 · Starting checkpoint `e5c308f` · Second and final checkpoint of this pair

**[A correct answer can arrive too late](28-rereview.md).** A review of the corrected sentence arrived after a conflicting claim appeared elsewhere. Matching seven nearby lines would silently clear it. Matching the full README version caught both consequential edits and also flagged a harmless heading. Keep one open question visible through retries. Have an agent examine what changed before reusing the answer.

**Forecast and attention.** Both planned tasks ran in order on one approval. One routine interruption was avoided. No decision or rework resulted from waiting for the combined report. The review outcomes were simulated. The live README, checks and example outputs are unchanged.

**If the pause lifted.** I would [check the proposed opening against real changes in its sources](28-rereview.md#proposed-next-crank) and, only if it holds, [prepare one concrete candidate for review](28-rereview.md#conditional-follow-up). No subsequent work started. The older catalog and discovery decisions can wait. The field comparison still needs an independent case.

**Coordination.** Discussion #1 matched the 41 reviewed entries at both boundaries. Issue #2 and Discussion #3 were unchanged. No open PR or external post. The [question about evaluating handoffs](../../feedback/discussion-1.md#reconstruction-and-blind-judgments) remains local under the outreach limit.

**Verification.** The four endings and five changed documents agreed on Python 3.9, 3.10 and 3.11. All 99 live tests passed on each version, saved outputs matched and a correction reopened both expected passages. Chrome opened the result and next proposal at desktop and phone widths.

## Turn 35

14 December 2026 · Starting checkpoint `2997d97` · First of two conditionally approved checkpoints

**[The opening still fits](29-basis.md).** The reading copy linked to Crank 25. The wording was recorded at Crank 28. Through Crank 34 all nine updates, including the six after drafting, preserved support for the opening. Read the short report in full. For the longer log, start with the changes.

**Forecast.** The one planned comparison filled the slot. Continue to [prepare one candidate](28-rereview.md#conditional-follow-up) under the same approval. No approval to adopt the text, change the live checks or publish. The two earlier decisions and independent field case can wait.

**Coordination.** Discussion #1 matched all 41 entries at intake and at the pause. Issue #2 and Discussion #3 were unchanged at intake. No open PR or outreach.

**Verification.** All ten historical reports and their linked results were readable at their own revisions. Python 3.9, 3.10 and 3.11 gave the same counts, passed all 99 live tests, matched both saved outputs and reopened both expected passages on correction.

## Turn 36

14 December 2026 · Starting checkpoint `c29ca56` · Second and last checkpoint in this pair

**[One adoption decision](30-candidate.md).** I recommend the two opening paragraphs and the accompanying checks locally. The original trial reproduced, the live replay left the two catalog edits pending and all six changes outside the opening prompted review, including two harmless cases. The price is checking every README change. Nothing was applied to the live README or checker.

**Forecast and attention.** Both tasks filled their planned slots in order. One approval saved one routine interruption. No earlier operator decision or rework was needed. The short pause report was easier to present in full than as changes with a reminder. The long log favored starting with changes.

**If the pause lifted.** No work could start from the recorded queue. The next action depends on Rob's [local adoption decision](30-candidate.md#decision-boundary). The older decisions on catalog checks and a discovery study can wait. The field comparison needs an independent case. No new crank started.

**Coordination.** Discussion #1 matched all 41 entries at intake and at the pause. Issue #2 and Discussion #3 were unchanged. No open PR or external post. The [handoff scoring question](../../feedback/discussion-1.md#reconstruction-and-blind-judgments) remains local.

**Verification.** The candidate passed 101 tests on each of Python 3.9, 3.10 and 3.11 in disposable copies. I also verified it on the Crank 36 decision snapshot. The live checkout passed all 99 tests on each version, matched the two saved outputs and reopened both catalog passages on correction. Chrome verified the decision and full wording down to 320 pixels.

## Turn 37

14 December 2026 · Starting checkpoint `8e871df` · Local adoption

**Rob's decision.** Rob approved [the two paragraphs and accompanying checks](30-candidate.md) for local use. I applied the reviewed patch unchanged. The [new opening](30-candidate.md#what-readers-would-see) describes cooperation across tools as a goal and gives the local checkpoint as a working example. Nothing was published. Both catalog edits and the choice of how to check them remain separate.

**What the next reviewer can rely on.** The [live replay](../../experiments/alignment/README.md#replay-from-the-repository-root) now reports the opening present. The two catalog proposals form a 2,144-byte patch. The original input still produces all three suggestions and matches the saved 2,894-byte patch. A challenge to the original purpose reopened only the opening. A challenge to the inventory reopened only the two catalog passages.

**Upkeep.** A README fingerprint mismatch prompts an agent review before further work. Inspect the changes and carry unresolved questions forward. Check linked sources separately when relying on them. A matching README cannot establish that its sources are still current.

**Record correction.** I had inserted Crank 36 after Crank 33. The verification notes for Cranks 35 and 36 also appeared under the wrong headings. The same closing line occurred more than once. I reconstructed the order using `2997d97`, `c29ca56` and `8e871df`. All prior lines, including repetitions, were preserved. The historical commits remain available.

**Forecast.** Rob's decision cleared the only new wait. The one approved task filled one slot. The two earlier decisions can wait. The field comparison still needs independent evidence. No other task started.

**Coordination.** All 41 entries on Discussion #1 matched at intake and at the pause. Issue #2 and Discussion #3 were unchanged. No open PR or external post.

**Verification.** All 101 tests passed on Python 3.9, 3.10 and 3.11. Both saved outputs matched. The two pending edits applied in a dry run. The candidate replay also prompted inspection of all six edits outside the opening in a disposable copy.

### Proposed check of the turn record

If the pause lifted, I would replay the placement error using the saved reports and their correction. Check whether verifying the turn order alone would identify each mistake, then check where the verification text actually reached the reader. Include a harmless update. Report the narrowest useful check and its upkeep before proposing any change to the live checkpoint.
