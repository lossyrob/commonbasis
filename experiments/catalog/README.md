# What would change the decision?

Working note 01 · A language experiment for project knowledge

Continue with [what travels up the graph](02-propagation.md) and [the first operator handoff](03-bootstrap.md).

**Start with one consequential question.** Give an agent the freedom to propose a model and a small checker the responsibility of showing what follows. Give the operator a way to challenge the question, the evidence, the model or the objective. All four can be wrong independently.

The example borrows the shape of the catalog problem from [work-notes discussion 12](https://github.com/lossyrob/work-notes/discussions/12). It uses invented evidence and alternative hypotheses. It makes no determination about the production system or the proposals in that discussion.

## One statement, three different jobs

“Every enabled server serves the approved catalog at activation.”

1. **Intent.** The operator can make this a condition of the preview. It defines the question.
2. **Design.** An engineer proposes guarantees that should suffice. We can provisionally grant every guarantee and look for a counterexample.
3. **Delivery.** An observer gathers evidence about a particular population, build and instant. The proposed guarantees have no evidential weight here.

Imagine checking that the catalog loads on A and B. Grant both checks. A world where both servers load yesterday's catalog survives. The counterexample points to a missing comparison between the served digest and the approved digest. We might amend the design, discover a guarantee we missed, or learn that the meaning of “approved” needs an operator decision.

Now suppose the observed digest matches and both servers pass. Have we covered everyone? Only if we can account for the population. In the [worked results](results.md) we represent possibly unlisted servers explicitly. Without that possibility in the vocabulary, a proof over A and B would never tell us to check the inventory.

**A boundary is itself a claim.** An operator who says “some previews enroll servers through a second path” can change what the team needs to check without refuting a single observation. Preserve that lead, its origin and the decisions it could affect. Investigate it before treating it as an established fact.

## What a small language needs to mean

The graph keeps source history and relationships. The formal input is a selected, versioned portion of it. For each question preserve the selection rule, exclusions, open challenges, assumptions, target and source references so another person can reconstruct the result.

| Construct | Semantics | Who can change the answer? |
|---|---|---|
| Goal | A proposition to test for a decision | An authorized change in intent |
| Definition | A convention about the modeled world | A reviewer of the formalization |
| Assumption | A contestable premise used under a named hypothesis | Research or a competing model |
| Promise | A guarantee granted while evaluating a candidate design | A design change |
| Observation | A claim attributed to a source under specified conditions | New evidence or a successful challenge |
| Question | A proposed distinction between still possible cases | An investigation or decision |

The small executable subset in [catalog.json](catalog.json) declares Boolean propositions and formulas over them using `and`, `or` and `not`. A check names its goal, mode and input record IDs. The executable takes those selections and the meaning of every atom on trust. In a real review they are among the most important things to challenge.

## The check

Let P be the applicable premises and G the goal. Search independently for a world satisfying P and G, and for a world satisfying P and the negation of G.

| Passing world | Failing world | Conclusion within the model |
|---|---|---|
| Yes | Yes | Open. Inspect the difference. A proposed design permits failure, or the evidence leaves the outcome unresolved. |
| Yes | No | Entailed. Label it with the mode, scope and premises. |
| No | Yes | Ruled out. Check the constraints or change the proposed design. |
| No | No | Conflict. Reconcile the premises before drawing a conclusion. |

For a design, even one failing world defeats a guarantee. For observations, that same logical possibility warrants investigation. It does not establish a real failure. A future solver that times out needs a separate “analysis incomplete” result.

## From diagnostics to work

One proposed unit of work is a question together with the decision it affects, an owner, admissible evidence, and the next action under each plausible answer. Dependencies between those actions make the plan conditional. Keep the obligations that survive a change in plans.

In the example a second run on A adds no distinction given a trusted observation on A. A run on B on the correct build settles the pair either way. A fleet inventory can settle a different question or expand the population to investigate. If the original source on A is challenged, the value of repeating that check changes.

### A performance spike worth running

Suppose both routes meet the functional goal. The team prefers the bundle for simplicity if it meets an activation latency budget. Before gathering measurements, establish who sets that budget and whether updates can wait for the next image release. If independent updates are mandatory, a faster bundle cannot rescue this particular design.

If the bundle is still viable, compare candidate builds on the same representative server classes and load, separating cold and warm starts. Pin image and catalog versions. Decide in advance which percentile, acceptable uncertainty and stopping rule matter. A clear pass keeps the simpler route. A clear miss sends us to the alternative or a redesign. A result spanning the threshold warrants more samples only if they could change the decision in time. Record the raw observations as well as the interpretation. This experiment is a proposed next use of the language, outside the Boolean demo.

## Try the experiment

From this directory with Python 3.9 or later, run the following commands. No packages or network access are needed.

```sh
python3 -B check.py
python3 -B -m unittest -v
```

On Windows, use `python` or `py -3` in place of `python3`. To compare the saved output without a shell pipeline, run the [local checkpoint](../../AGENTS.md#check-the-work) from the repository root.

The [checker](check.py) enumerates truth assignments to at most 14 relevant propositions per check. Evidence must match the entire declared scope. Every check stands alone, including the hypothetical additions. The [tests](test_check.py) include rejected crossovers between design and evidence, conflicting premises, scope changes and useful versus redundant questions.

This is a finite, hand-authored model of one instant. It cannot discover new concepts, verify sources, establish causality, model rollout order, or infer a statistical conclusion. It compares possible answers to supplied questions. It does not generate or optimize a work plan. Real observations may be noisy or dependent.

Exact scope matching only compares the fields supplied. In the [missing build trial](../alignment/build_scope.md), dropping the same required field on both sides let a result from an older build settle the question. Two matching unknown labels had the same effect. Check that the declared fields capture what matters before relying on the answer.

## Ideas to borrow

- [KAOS goal refinement, slides 49–50](https://www.objectiver.com/fileadmin/download/documents/presentations/KaosCEE-AvL.pdf#page=25) asks whether subgoals and domain properties imply the parent goal. [Obstacle analysis](https://www.cs.ucf.edu/~turgut/heng_than.pdf) searches for ways it can fail.
- [Clarissa and Assurance 2.0](https://www.csl.sri.com/users/rushby/assurance2.0) connect claims, challenges and logical assessment. The [semantic analysis paper](https://arxiv.org/html/2408.11699v1) makes the declared universe important for completeness checks.
- [RADAR](https://ucl-badass.github.io/radar/) explores which uncertainties could change a design choice. [Jama Connect](https://help.jamasoftware.com/ah/en/manage-content/coverage-and-traceability/relationships/relationship-status-indicator.html) and [Trace.Space](https://www.trace.space/product/space-agent) offer commercial points of comparison for change impact and coverage.
- [Alloy](https://alloytools.org/spec.html) can search bounded relational structures for examples and counterexamples. [Z3](https://theory.stanford.edu/~nikolaj/programmingz3.html) can return models or sets of mutually incompatible premises. [Lean](https://lean-lang.org/doc/reference/latest/Elaboration-and-Compilation/) can check reusable proofs of implications under explicit hypotheses.

## Next experiment

Give two people the same pre-decision source material. Have one construct the model and another challenge its boundary without seeing the first person's conclusion. Preserve both versions. Can someone point to an omitted population, environmental dependency or interpretation that changes the proposed next action? Measure the time to that discovery and compare it with an ordinary design review. The known catalog cases are regression tests. A fresh decision is the better test of discovery.
