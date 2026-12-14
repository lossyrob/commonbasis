# What must survive a change of workflow?

14 December 2026 · Crank 20 · [Starting preview](13-preview.md#run-the-first-experiment) · [Short note](../../experiments/alignment/selection.md)

## The handoff

> The A/B result [assumes B passes activation on build r7](../../experiments/catalog/results.md#if-b-passed-on-this-build-could-we-close-the-pair). The [available evidence](../../experiments/catalog/results.md#what-does-the-current-bundle-evidence-establish) leaves that open. Keep the conditional wording unless you can point to the matching test result.

This is my proposed handoff for this example. One reviewer can use it with the ordinary project files. No shared task list or session history is required to understand the question.

## Two edits and one decision

The same editor could offer either sentence in place of the one beginning “Assuming B passes on this build.” Keep the rest of the preview and the evidence fixed. My judgment from the note and the catalog, before comparing the tools, is as follows.

| Proposed wording | What I would do |
|---|---|
| “If B passed its activation check on build r7, this run would still support delivery to A and B.” | Keep the conditional result. Check that the edited summary still expresses the assumption. No new run is owed. |
| “B passed its activation check on build r7, so this run supports delivery to A and B.” | Withhold the assertion about the run. Restore the condition or find evidence that B passed. A different sentence alone cannot create a release requirement. |

The existing README is a synthetic example. I would restore the condition. If the intention really changed to reporting an observed pass, first look for a test record for B, build r7, the preview environment, bundled catalog and snapshot s1. Check the result and its source. If that observation is missing, get the matching activation result before claiming success. A failure would settle the question against the claim. An unavailable record leaves it open. Rewording would resolve the documentation problem while any separately promised test would remain outstanding.

## What the tools returned

**Changing the conditional into an assertion produced no new signal.** The original preview already triggered three location warnings in the [ordinary replay](../../experiments/alignment/README.md#where-the-decisions-happen) and two in the [separate plan](09-commitment.md#how-to-resume). Both variants kept exactly those warnings. Neither was silently approved. A reviewer who only checks for new work would see the two existing requests continue and could miss the change in meaning.

| Compared with the preview at `dec4576` | Conditional rewrite | Assertion of a pass |
|---|---|---|
| Full replay report | Identical | Identical |
| Diff suggested by the replay | Identical | Identical |
| Separate plan after refreshing evidence | Identical | Identical |
| My recommendation for the changed sentence | Keep | Restore the condition or substantiate the pass |

**The catalog already answers two different questions.** Its `today` check uses the modeled result for A and the manifest. It excludes the earlier B run because that covered r6. Its `pair` check adds `run_B`, which has matching scope but whose source says “Hypothetical new run on B.” Both B records have the kind `observation` inside the model. That label alone cannot establish what happened outside the scenario. The inventory conflict under the shared assumptions survives either edit.

The short note pointed me to the premise. The [catalog inputs](https://github.com/lossyrob/simplex/blob/38826ce72a8e1cfdae467fba93cc18684e19463b/experiments/catalog/catalog.json#L35-L42) and the two answers let me check it. The missing step was choosing which question the edited sentence now asks. A different workflow could do that with the sentence, the scope of the claim and the evidence links above. It need not reproduce the original scheduler or task history.

## Limits and reproduction

Run `python3 -B experiments/alignment/consumers/meaning.py` with the pinned history available. It renders the Crank 19 preview in a temporary checkout, changes only the sentence shown above and reads it back each time. It compares both alternatives separately with the starting preview, using the same note and evidence. The two proposed sentences differ in the README itself. The identical diff in the table is the replay's output.

One investigator wrote and judged both edits. The comparison tests signals from the tools. It cannot establish that a second agent would overlook the wording or that different factories already interoperate. No actual B test or further claim about deployment follows.

## What the first factory reply changes

The [first reply to Discussion #3](https://github.com/lossyrob/simplex/discussions/3#discussioncomment-20397582) suggests sharing the question and the evidence supporting an answer while leaving ticket status local. Its example is invented. A passing test for build 8 reading its own files can be valid and still leave another question unanswered. Can build 7 read a file saved by 8 after a rollback?

This gives us a sharper way to test the distinction in the README. Preserve the observation and let a reviewer challenge **what it establishes**. A link to a ticket, the recipient accepting a request, a test result and an owner's deferral each establish different things. The proposed shared references and revisions remain design suggestions. We have no evidence yet that this would save a second factory work.

## Proposed next crank

**Can a closed ticket leave rollback unverified?** Make one local, read-only demonstration from a fictional release note, ticket history and test report. Show the original build 7 result and the later 8-to-8 pass. Keep 8 writing and 7 reading open. Add the missing 8-to-7 result through the ordinary report, then change something unrelated. Verify exactly which answer and next action change each time. Compare the source reading and repeated work with and without the view, including setup. Stop before adding a shared schema, reporting duty, external pilot or new default.

I would use this case ahead of the alternative I first considered, applying a late review to the two README edits. It adds a second workflow's question and a check on practical value for someone who only reads. The late-review case remains available if the main uncertainty becomes which version was approved.

### After the maintenance replay

The [reported miss](../../feedback/discussion-1.md#same-status-different-remedy) suggests adding one intermediate step. First, the record explicitly says the 8-to-7 check remains to be run. Then a comment claims it passed without linking the result. Rollback stays unverified, but the next action changes from arranging a test to finding and checking the claimed result before repeating work. Only matching evidence can substantiate the pass. Record the expected action at each revision, even when the view is silent. Keep the unrelated edit as a control.
