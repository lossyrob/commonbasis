# Why try a shared store when we have Markdown and issues?

**The goal is reliable coordination at a cost the team can sustain.** A new session should be able to recover what we're trying to do, why, where things stand, what others rely on and what needs to change after a decision. A shared graph is one way to try to achieve that. A maintained set of documents that does the job well would be a good outcome.

> I care about solving that and Simplex is the work to solve that.

Rob, project design conversation, December 2026. He endorsed recording these challenges and using them to guide development. His confidence in the need is stronger than his confidence in the solution.

## What became hard

This is Rob's account of roughly a year of work across projects, including recent sessions with capable models. The tools and models changed during that time. These are recurring experiences. They tell us where to look for failures. They give us no comparative failure rate.

| What Rob tried | What became hard as work accumulated |
|---|---|
| Agents updating design documents alongside implementation | Each update could require another review and merge. Many individually useful contributions buried the decision a reader needed. Easier publishing could reduce review cost while leaving the reading problem intact. |
| Dedicated orchestrators maintaining Streamliner work graphs | One orchestrator struggled to keep the whole project in context. Splitting work across machines, sessions and people helped locally. The relationships between workstreams still needed an owner. |
| GitHub issues, projects, milestones and parent issues | Long issue histories obscured important details. Yesterday's useful grouping became outdated. Reorganizing someone else's issues required agreement, and different agents devised plausible, incompatible structures. |

A particularly expensive change can happen **without a single task changing**. A team organized by component needs to reason about rollback across components. Can it assemble that view while preserving the component owners' plans and the history of earlier decisions?

## What to try first

The [store, maintenance engine and participating factories](../design/overview.md#three-responsibilities) have different jobs. Once connected, a working agent should need only the [CLI and its included skill](../cli.md) to read project knowledge, inspect its basis and contribute an observation. Sessions on separate machines should be able to use [the same PostgreSQL project](../cli.md#two-clients-one-project) even after the original investigator leaves. Maintenance should absorb the cost of finding related work, checking implications and keeping answers current. Count that cost even when contributors never see it.

**The most serious failure is confidently steering work in the wrong direction.** If a reviewed summary says a check is outstanding and the owner has already answered in the issue, preserve both versions, check which decision the answer covers and correct the guidance. An inaccessible source leaves the answer uncertain. [Period 4](../../experiments/replay/reconciliation/README.md#what-happened-to-the-decision) exposed a proposed duplicate request. Nobody sent it. Both planning owners reached the same decision in time with maintained ordinary tools available.

## Design challenges to test

| Challenge | What would give us evidence? |
|---|---|
| Distributed understanding | A change in one stream reaches a different owner without one coordinator reading everything. Record who identified the connection. |
| Changing views | Regroup the same work around rollback. Check that both views still lead to the right commitments without rewriting other people's tickets. |
| Progressive resolution | A [short answer](design-review.md#progressive-resolution) preserves the qualification that changes the decision. A reader can follow it to the exact evidence. |
| Accumulating knowledge | After repeated updates, measure what a fresh agent must read to recover the current answer and an earlier rationale. |
| Independent participation | A team using its ordinary tools benefits without adopting a new reporting process. Count extra edits, reviews and interruptions. |
| Consistent interpretation | Independent agents can explain which evidence supports a decision, expose disagreements and identify who can settle them. |
| Timely response | Trace a change through detection, interpretation, delivery and verified action before the deadline. Check unaffected work too. |
| Continuity | Replace the investigator and switch machines. Check what the successor can recover, what they repeat and what they mistakenly trust. |

## What would change our minds?

Try the cheapest credible alternative for the failure at hand. In [one observed handoff](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20557903), a watch on an existing discussion delivered a post. A project agent connected it to the affected plan. Another session [recorded the correction](https://github.com/lossyrob/simplex/commit/6d13f10971cd49b81fc4fbf7f356e9e16799772c). How anyone would have discovered the issue outside that route and whether later engineering work changed remain unknown.

[Compare maintenance and storage separately](../../experiments/README.md#choosing-research). If maintained Markdown and ordinary tools repeatedly support equally sound, timely decisions with less total work, use them. Keep the source links, decision history, unresolved questions and lessons about maintenance. A team can take that route without waiting for a verdict on the graph.
