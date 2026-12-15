# How much work should run before a pause?

**Recommendation for Rob. Keep one wave of up to two tasks for now.** The next pair of tasks has been predictable. The pair after that has been easier to get wrong. The current limit stays in place unless Rob decides to change it.

The clearest example is Crank 4. A third slot would have started the assignment investigation before we heard about the startup gate. That report changed the experiment. Even the revised test missed the real sequence, which came to light [two pauses later](../../feedback/discussion-1.md#w009). Pausing creates a chance to incorporate new evidence. It cannot make that evidence arrive earlier.

## What the pauses bought us

I compared each saved proposal with the next recorded scope and finish conditions. Cranks 1 and 2 had prose plans. The structured queue starts at 3. The records show commitments and outcomes, without independent timing data for agent starts.

| Plan | What ran | What changed |
|---|---|---|
| [After 1](https://github.com/lossyrob/simplex/blob/23f13304d66cdcb43c3e1f6ab928cb0c75aa4df2/NEXT.md) | The proposed test of independent support | The two sentences could need different evidence. We proposed testing them separately |
| [After 2](https://github.com/lossyrob/simplex/blob/32a6aeb19896403c11481b64a99f111b3a296655/NEXT.md) | Bootstrapping the working instance | Rob explicitly prioritized operating Simplex. The statement test moved to 4. A new Windows failure joined it |
| [After 3](https://github.com/lossyrob/simplex/blob/5b28eaf5aef27c92a1cdaf86370d2a4df62c47c4/NEXT.md) | Both the archive repair and statement test | Rob added discussion coordination. A second reader needed attention. Incoming friction changed the following pair |
| [After 4](https://github.com/lossyrob/simplex/blob/d51a16ef41cc363228207edcd79322b1c8de4d2c/NEXT.md) | Both the handoff and coverage experiments | Same task names, revised handoff condition. Rob requested visibility and then better context. Those two iterations happened between waves. [The approved version](https://github.com/lossyrob/simplex/blob/8aa9601b198ab05f8594e290d738c560228a61b6/NEXT.md) captures the revised condition |
| [After 5](https://github.com/lossyrob/simplex/blob/6f98bef7935089244a6c715cfb135e6d02610356/NEXT.md) | This review and the [changed finding trial](../../experiments/alignment/receipts.md) | The work-side correction changed the earlier diagnosis and supplied a real example. Both tasks still made sense. No intervention was required |

All six approved task IDs and finish conditions for Cranks 4 through 6 matched the recorded scopes and outcomes. Checking only IDs against the **first** saved pause would hide the change to the handoff test. Counting only tasks would also hide the work Rob directed between waves.

## What would have run sooner?

The [scheduler](../../loop.py) takes the first eligible tasks from the queue. I replayed the three approved queues with a hypothetical third slot, leaving the dependencies and order intact. I also compared the saved second wave with the subsequent proposal. Neither comparison dispatched work.

| Starting plan | Third slot in that wave | If we had continued to the saved second wave |
|---|---|---|
| After 3 | Handoff, with the earlier destination-only test | Cadence and handoff. Incoming evidence moved coverage ahead of cadence and changed the handoff test |
| After 4 | Cadence | Cadence and changed findings. Both held |
| After 5 | Missing scope fields | Scope and README intent. The new correction makes recovery worth testing first. This is a recommendation for Crank 7, still awaiting authorization |

The third slot after 3 differs from the first task of the second wave because cadence depended on both initial tasks finishing. Adding a slot and adding another wave have different consequences.

## What would change the recommendation?

- **Shrink** if the second task often needs the first result or a choice Rob would have made after seeing it. No such mid-wave stop was recorded in these three pairs.
- **Try three independent tasks in one wave** if the next few pauses show a third eligible task whose scope and priority survive intake, and review of the larger result would still be manageable. Keep the pause and authority boundaries intact.
- **Consider consecutive waves later** if the second plan also survives new evidence. Keep intake between waves and stop when new evidence changes the choice. Skipping a conversation and skipping a check are separate decisions.

The sample is small. Neither operator reading time nor the cost of avoidable work was captured. The next useful observation is whether an extra task would have needed redirection and how much effort the pause saved or cost. The [turn record](03-local-loop.md) preserves the evidence for revisiting this recommendation.
