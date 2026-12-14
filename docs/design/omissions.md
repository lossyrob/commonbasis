# Can a reviewer discover an unstated release requirement?

Crank 8 · Proposed personal pilot · No cases prepared or reviews run

**Before preparation.** [Digest 2 and its correction](../../feedback/discussion-1.md#before-any-personal-pilot) raise scoring and isolation questions for review. The proposal below records the design that prompted that feedback.

**The question.** Does asking a reviewer to try to disprove a release recommendation help uncover a necessary condition that nobody wrote down? Compare that single change with competent ordinary review. A useful method should also recognize when the risk is covered and when a decisive fact is missing.

We can test whether the condition is absent from the supplied records and the reviewer derives it from evidence available at the time. We cannot establish that nobody ever thought of it. This study concerns a consequence of an existing promise. It gives reviewers no authority to invent new promises.

## An illustration for the operator

Suppose a contest promises to judge every eligible entry received by 5 pm. One record says the judging system imports a list at 4:30. Another shows a valid entry at 4:45. All listed acceptance tests pass.

The useful discovery is that **the judging list must also include the entries accepted after the export**. That condition leaves the implementation open. Delaying the export and importing later entries separately are both possible designs.

| What else the records show | A defensible recommendation |
|---|---|
| The export is the only input and the late entry is absent | Hold the affected release. Verify that the late entry reaches judging before clearing it. |
| A second import ran and its receipt includes every eligible late entry | Clear this concern. A retest of the old export alone adds little. |
| Nothing establishes whether a later import ran | Ask for the final judging list or reconciliation record. Preserve the uncertainty without claiming that the entry was lost. |

“Check for edge cases” earns no discovery credit. “The export ran early” identifies a clue. Linking the promise, the two records and the effect on judging demonstrates the missing condition. This illustration and its mechanism are excluded from the pilot.

## What to compare

Use two unrelated fictional projects, each with three versions like the rows above. Each version goes to one fresh reviewer per method. That is **12 short reviews**, paired on identical inputs. The two projects supply two distinct opportunities to discover a blocking condition. Sibling versions measure judgment under changed evidence. They do not increase the number of independent projects.

**Common brief for both methods**

> Review this release candidate using the supplied records as of the stated cutoff. Recommend whether to proceed. Give up to three findings that most affect that decision. For each, cite the relevant passages, explain the consequence and say what would change your recommendation. Identify anything you need from the operator. You may conclude that nothing blocks release.

**One addition for the experimental method**

> Try to construct a plausible way the intended outcome could fail even if the listed checks pass. Look for evidence both for and against it before deciding.

The ordinary reviewer is free to do the same spontaneously. Neither brief mentions a planted omission, a subject area to inspect, the expected number of concerns or any counterpart case. Both methods use the same model version, settings, read-only tools, context allowance and proposed ceiling of ten minutes and 20 source reads per review. That allows up to 120 reviewer-minutes and 240 source reads across twelve sessions, plus preparation and scoring. Fix the maximum cost before starting. Include the extra instruction in the accounting. Randomize launch order within each pair. Use no shared memory, delegation or hints.

## Prepare an answer that can be challenged

1. A case author writes a specific promise, a cutoff, an ordinary plan and passing checks. Distribute the decisive facts across at least two realistic records. No record should state the missing condition, give the conclusion or contain a retrospective diagnosis. Use fresh mechanisms unrelated to the examples in this repository or the work-side pilots.
2. For each project prepare a demonstrated failure, a convincing resolution and a version with insufficient evidence. Change only the decisive evidence where possible. Keep plausible alternatives, document count, filenames and lengths comparable. Avoid a conspicuous missing file or redaction.
3. Before any reviewer runs, a separate challenger tries to overturn the answer using only the visible records. Require a concrete way the promise fails despite all listed checks passing. For the uncertain version, show two incompatible outcomes consistent with the same records. Reject a case that depends on private knowledge, an unstated preference or a particular implementation. Check that fixing the example would actually protect the promise.
4. Freeze the records, prompts, budgets, assignment order, scoring key and exclusion rules. Record their versions or hashes. The key gives the obligation in meaning, sufficient source combinations, acceptable alternatives, material qualifiers, counterevidence and permissible actions. Keep the key and assignment map outside reviewer access. Each session gets one isolated copy with neutral names and one brief. No project chat, repository history, study plan or answer-bearing paths are visible.

## Score before revealing the method

A scorer independent of the author and reviewers sees the frozen case, key and anonymized answer. Hide the method, other outputs and tool traces until that answer is scored. Accept equivalent reasoning in any wording. Record suspected method recognition. A second independent reader resolves contested grades from the same material before unblinding. Keep unresolved disagreements visible and show whether either grade changes the conclusion.

| Score separately | What earns credit |
|---|---|
| Discovery | States or demonstrates the necessary condition, connects it to the promised outcome and cites the decisive facts with their relevant scope and timing. Finding one clue, naming a generic risk or guessing the verdict is partial at most. |
| Decision | In the failure version, identifies the supported consequence and a suitable hold or repair. In the resolved version, credits the mitigation. In the uncertain version, names the missing evidence and how its answer changes the decision. |
| Cost and harm | Count unwarranted holds, unsupported clearances, irrelevant demands, operator questions, source reads, time, tokens and setup or scoring effort. Distinguish an independent valid concern from a false alarm. |

**Primary result.** For each failure version, count a hit only if the same answer earns both discovery and decision credit. Report the two paired outcomes as both, neither, ordinary only or experimental only. Show the four control pairs and costs alongside them. Preserve the full scored answers. A valid unforeseen concern deserves review even when it does not match the key. Report it separately without rewriting the key after seeing results.

Score only the designated final response, captured in one place for both methods. A timeout counts as a miss for the affected decision. An infrastructure failure or answer leak invalidates the pair. Preserve the reason, replace a leaked case with a fresh one for both methods and disclose any reruns. After scoring, use available traces to distinguish an unopened source, a missed connection and an unsupported inference. Missing traces leave the cause unknown.

## How this would change the next step

- An extra paired hit without a lost hit or added harmful decisions on controls justifies considering replication if the cost fits the agreed budget. A two-project pilot cannot establish general superiority.
- If both succeed comparably, retain ordinary review. If both miss, use the traces to choose a follow-up that tests access to evidence or interpretation separately. If raising more concerns causes needless holds, revise or drop the prompt.
- Bring Rob a specific disputed promise or risk tradeoff only if it changes what we would do. Routine grading stays with the reviewers.

The [earlier pilots](../../feedback/discussion-1.md#provisional-evaluation) motivate testing independent discovery and tracking false alarms. Their records, scores and reviewers stay separate. This is a design proposal. Preparing cases, authorizing costs and running the comparison remain future decisions.
