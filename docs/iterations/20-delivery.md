# One title reached both readers

14 December 2026 · Crank 26 · Second checkpoint of the second approved pair

**The smallest tested edit was a title change on the existing task.** The agent sees it in the pause report. Rob sees it under “Proposed next” without opening the task.

> Add an unverified rollback claim and check for its result before repeating the test

That line gives the first action. I would also update the finish condition so someone checking completion knows to test the interval between a claim and its proof. Preserve the reasoning at the source. No new fields or operating rule are needed for this example.

## What changed for each reader

The [historical comparison](19-changes.md) recovered a specific change. A comment claims the rollback test passed. Before arranging another test, find and check the claimed result. The release question stays open. A passing ticket alone cannot settle it.

I started each variant from the same Crank 20 pause. The incoming feedback and its reviewed version were held fixed. I varied the task title, finish condition, post-pause notice and proposal explanation. I counted an edit as changing one existing field or passage. Intake, generated outputs and source research are separate costs.

I checked the proposed work in the generated pause report and the first visible overview. I also opened the task, its source and the history. The distinction that mattered was whether someone could identify the new first action, whether the finish condition tested it and whether the supporting explanation was recoverable.

| Variant | Pause report | Overview before clicking | What else survived |
|---|---|---|---|
| Intake only | Earlier plan | Earlier question | New evidence in the feedback log |
| Proposal explanation only | Earlier plan | Earlier question | Following the task to its source gives the new action |
| Historical notice only | Earlier plan | Says the remedy changed | The notice describes the distinction but leaves the action implicit |
| Historical finish condition only | Includes the intermediate claim and asks what changes | Earlier question | Opening the task reveals the revised test |
| All three historical edits | Includes the intermediate claim | Earlier question and notice | The proposal explains why to find the result first |
| Title only | Explicit first action | Explicit first action | Earlier finish condition still omits the intermediate claim |
| Title and revised finish | Explicit first action and test | Explicit first action | The task describes what to check. The original proposal still lacks the new rationale |
| Historical edits plus title | Explicit first action and test | Explicit first action and notice | Task and source give the revised test and rationale |

The all-historical variant reproduced the actual pause report at `974c555` byte for byte. Adding a title to that record costs one further field edit. Starting from the earlier pause, a title alone gets the action to both readers, two fields also cover completion, and the full explanation still has its place.

## Repeat delivery and history

Two more variants tested repetition. Assigning the same title twice left one proposal. Appending an identical notice twice showed two notices and still left one proposal. The overview displays each notice line separately. A reader could spend attention twice even though the queue contains one task. This was a deliberate duplicate append, with no claim that the normal discussion check would create one.

All ten variants retained the original proposal in history, including the earlier task wording. No worker ran. A single queued task cannot prove that separate agents would execute it only once. A title can also be too short to carry an important qualification. This finding applies to the tested wording and two reading surfaces.

## Reproduce the comparison

Run `python3 -B experiments/alignment/delivery.py` with local history available. It uses a temporary local clone at `76f321d`, restores the inputs before each case and runs that revision's real checkpoint. It verifies the earlier proposal, the historical reproduction and the number of proposed tasks. I separately read the generated text and checked each variant in Chrome. This measures delivery to the visible surfaces. No independent reader was tested.

## How the second pair went

Rob found the first combined report useful. This pair saved another routine “go” between experiments. The new [study request](../../feedback/discussion-1.md#three-proposed-work-side-studies) took one separate authorization for an external reply at intake. No experimental rework or missed decision arose from continuing to 26. There was no change to the real historical record, the demo, README, scheduler or defaults.

I recommend trying up to three connected investigations once, with a checkpoint after each and the [existing early stops](16-reopen.md#when-to-pause). Rob's one choice is whether to authorize the block including the fresh readers. No standing increase follows.

## Proposed next crank

**27 · Does the README still explain what Simplex is for?** Revisit the [earlier opening recommendation](05-readme-intent.md) against the [shared interface and different factories](../design/overview.md#what-would-travel-between-platforms) and what the personal instance can actually do. Identify any consequential misunderstanding and its sources. Set the reader questions and criteria before drafting. Preserve the original intent and distinguish proposals from working capabilities. Stop if deciding what Simplex should be requires a new direction from Rob.

## Conditional preview

**28 · Can a small edit resolve the ambiguity?** Only if 27 identifies a specific gap, compare the current README and the smallest defensible draft in disposable copies. Read the surrounding text and check claims against the project record. Keep the prior examples and unsettled adoption decisions separate. Stop if the draft needs a new commitment or there is no credible alternative to compare.

## Conditional reader check

**29 · Can fresh readers tell what a team could use today?** Only with explicit approval for two independent local reader sessions and two credible versions from 28. Give one version to each, with the same ordinary sources and neutral questions. Keep the scoring criteria and other reader's answer out of their inputs. Compare what they think exists, which decisions remain with people and whether different factories can participate. Record sources consulted, confusion and cost. Treat one pair as diagnostic. Stop before publishing, changing the real README, adopting a rule or requesting work-side material.
