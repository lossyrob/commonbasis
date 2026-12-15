# Inspecting Simplex

[Endorsed direction](../intent/design-review.md#operator-observability) · [Current proposal](../../NEXT.md) · [Operating record](../iterations/03-local-loop.md)

As the computer takes on more work, the operator needs to see what changed, trace why and challenge the account. An operator should also be free to follow a question that no agent ranked highly. This applies to the project and to the process that changes it.

## Reading the project

Run `python3 -B observe.py` from a checkout of the development branch. Open `simplex.html` in a browser and bookmark it. On Windows use `py -3 -B observe.py`. After a refresh, reload the page. No server, package installation or network access is needed to build or read it. External links open primary sources on GitHub when selected.

- **Overview.** Open a commitment to see what the current assessment rests on, what would reopen it and which work relates to it. Suggested work is advisory. Existing waits keep their own conditions.
- **Explore.** Press / to search. Read a finding, open its connected work, inspect the finish condition and follow prerequisites, consequences or a source in context. Browse the original intent, design proposals, experiment records and criticisms directly.
- **History.** Compare Crank 37 with the current plan. Open the saved report to recover the exact wording. Links inside the view point to current sources.

The operator can bring a source, task ID or a disagreement back to the coordinating conversation. The view has no authority to change a decision, post feedback or start work.

## Returning after time away

The [first operator review](../intent/design-review.md#attention-after-time-away) exposed a cost. Even reaching the right recommendation left the operator reconstructing the project before learning whether a decision was needed.

Start with the problem, a familiar example and the consequence of doing nothing. Only request a judgment if a named action would change depending on the answer. Have the agent first test what it can, give its recommendation and alternative, and explain the value or risk only the operator can weigh. If the evidence sits elsewhere, take the specific disputed case to the operator there. Leave access to deeper sources independent of urgency.

The view distinguishes **Decision needed**, **Can wait** and **For information**. Waiting describes a task. Urgency describes a choice. The README change can wait without blocking other research. Provisional scores describe the state of evidence. Displaying them leaves the validity judgment open. Neither case is permission to act.

Test the next iteration by seeing if a returning reader can explain what could go wrong, what would change with their answer and what they can safely skip, before opening the technical source.

## Derivation and limits

The [generator](../../observe.py) uses the same verified queue, replay intake and scheduler as the [checkpoint](../../loop.py). It checks the saved proposal and rebuilds a private, disposable snapshot. A normal checkpoint stays read-only. An explicit refresh updates both outputs. If generation fails, the previous page can still be on disk. Check its timestamp and source revision. A local edit indicator means the working tree can differ from GitHub.

The [project record](../../project.json) holds selected observations and assessments. An agent chooses the scope, writes the assessments and names possible work. The [projection](project.md) checks affected sources, exposes uncovered commitments and preserves unresolved work. A commitment can be missing entirely. A count of zero cannot establish completeness.

The reader includes Markdown in the project design, intent, iteration and experiment directories and selected feedback files. It supports common headings, tables and links. A document can contain an obsolete assessment. Follow the versioned source before relying on an excerpt. Keep the generated page private. It contains project text and is ignored by Git.

History follows changes to NEXT.md across merges, keeping the earliest saved proposal for each old turn and subsequent milestone reports. The first two turns have prose only. Later queue states use today's interpretation of the recorded fields. A shallow or squashed history limits comparisons. The discussion count describes reviewed versions. Live intake is a separate check. Agent execution traces, total cost, true time to discovery and the population of unknown obligations are not measured.

## What to learn before widening autonomy

Try to recover three things from the view without a session briefing.

1. Which investigation moved back after the first friction digest? Who set that priority?
2. What changed in the kickoff account, what remains unknown and which experiment depends on it?
3. Which parts of the Windows check were verified against which revision? Why can the first-link times in the evaluation fail to rank discovery speed?

Capture where someone had to reconstruct context, a source was missing or a summary hid a qualification. Add structure only when it helps resolve a real difficulty. Revisit the level of autonomy if the operator cannot recover a consequential choice or see where to intervene.
