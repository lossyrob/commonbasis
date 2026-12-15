# What changed while the fleet question stayed open?

Proposal for the [README trial](../intent/first-trial.md). [U11](../intent/conversation.md#u11) and [U12](../intent/conversation.md#u12) support the milestone and purpose. The rules below are trial choices.

## Keep three things distinct

Keep each observation once with its ID, source, scope and assertion. For each question at a revision, record the premises used, the answer they support and what would still suffice to meet the goal. Show the effect of a candidate separately until its standing is resolved.

The [catalog cases](../../experiments/catalog/catalog.json) are independent. Both fleet cases already have delivery evidence for A and B and the approved digest. Compare the [two arrivals](../../experiments/alignment/arrivals.ndjson) against preview build `r7`, workload `bundle`, snapshot `s1`.

| Effect | What to keep or reconsider |
| --- | --- |
| Retained observation | Show `earlier-enrollment` as excluded because it describes `s0`. On its own it leaves the `s1` answers, remaining work and README review unchanged. |
| Changed answer | In `closed`, the inventory says A and B are the only enabled preview servers. Including the unlisted `enrollment-audit` at `s1` would change entailed to conflict. Reconcile both sources. The independent `pair` result still holds. |
| Changed remaining work | In `fleet`, either proving the inventory exhaustive or verifying every other enabled server would suffice. If the audit holds, the first route disappears. The answer stays open. Identify and check the other servers (`rest_ok`). |

## When to act

Re-evaluate when the goal, scope or premises change, or when a new observation in scope connects to the goal through shared propositions, even outside the input list. Follow links through other arrivals too. Compare answers and sufficient alternatives against the last review. Update affected work when either changes. Replaying the same evidence creates no additional work.

Trace which premises each answer uses. In a separate run, a fresh `s1` observation of `not approved` conflicted with `manifest` in `pair` itself. Preserving the pair depends on what the new evidence challenges.

Revisit a [README passage](knowledge-model.md) only when its own claim is at stake. Finding an unlisted challenge bears on what the review can discover. The original checker still uses fixed inputs. A further fleet update alone need not reopen that wording.

Investigate discrepancies first. [Interrupt the operator](agent-protocol.md) once if a consequential choice exceeds delegated authority, such as narrowing the promise to A and B or proceeding with unverified servers. If the promise clearly covers every enabled server, continue checking them.

## Test the missing question

This finding describes the [first replay](https://github.com/lossyrob/simplex/tree/4b92870221b6359ea72b5d289cebf742cc22f39a/experiments/alignment). See the [follow-up](session-trial.md#what-the-next-revision-learned) for the later check.

In memory, clear only `fleet.ask` and replay the audit through [impact.py](../../experiments/alignment/impact.py). I saw the candidate, two open answers and two empty question maps. The report missed the lost alternative. Its comparisons depend on predefined questions and shared vocabulary.

Give a fresh reviewer that variant without naming the affected check. Pass if they recover `rest_ok` as the sole remaining route, flag the separate inventory conflict and preserve the pair. Replay twice and try `s0` alone. Expect a visible exclusion, zero extra README reviews and zero operator interruptions.
