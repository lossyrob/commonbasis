# Where to find the CommonBasis work

Start with the [project plan](NEXT.md), [what changed the plan](docs/iterations/31-project.md) and [how it works](docs/design/project.md). For an independent reading, start with primary sources or run `python3 -B loop.py --facts` before reading the recommendations.

The [README](README.md) introduces CommonBasis and links to the migration from Simplex. The two catalog edits remain pending. The [design overview](docs/design/overview.md) describes the larger aim, how much exists and what remains open.

To browse locally, run `python3 -B observe.py` and open `simplex.html`. The [operator view](docs/design/observability.md) explains the sources and limits of the overview, exploration and history.

## Follow a question to its sources

| Question | Where to look |
|---|---|
| Why go beyond documents, watchers and issue hierarchies? | [What Rob tried](docs/intent/coordination.md#what-became-hard), [eight design challenges](docs/intent/coordination.md#design-challenges-to-test), [when to use a simpler approach](docs/intent/coordination.md#what-would-change-our-minds) |
| When did evidence actually change the next assignment? | [The personal research pilot, ordinary handoffs and a changing release forecast](experiments/replay/direction/README.md) |
| Does showing a passage change the next action? | [Fourteen dispatch readings and the cost of widening a source lookup](docs/iterations/40-reading-budget.md) |
| What could a reader have known at a particular time? | [Historical records and reconstruction](docs/iterations/38-replay.md), [pending changes and what fits on the first page](docs/iterations/39-handoff-replay.md), [run the example](experiments/replay/README.md) |
| What does CommonBasis need to do across workflows? | [One project, many software factories](https://github.com/lossyrob/commonbasis/discussions/3), [founding purpose](docs/intent/conversation.md#u12), [three ways to participate](docs/design/overview.md#how-factories-could-participate) |
| Can a team tell what is available today? | [Reader plan](docs/iterations/21-purpose.md), [preview and adoption limits](docs/iterations/22-opening.md), [two readings and limitations](docs/iterations/23-readers.md), [answers and access record](experiments/alignment/opening-readers.md) |
| Can CommonBasis update its own README and still reproduce the original evidence? | [What each check protects](docs/iterations/24-protections.md), [rehearsal](docs/iterations/25-rehearsal.md), [lost warnings and proposed next steps](docs/iterations/26-regression.md) |
| How much must someone review when the same line changes twice? | [Changes outside a decision](docs/iterations/27-uncovered.md), [partial decisions and late answers](docs/iterations/28-rereview.md) |
| What changed when we adopted the opening? | [Local decision and verification](docs/iterations/03-local-loop.md#turn-37), [what held across ten reports](docs/iterations/29-basis.md), [reviewed candidate](docs/iterations/30-candidate.md) |
| How much history does a returning reader need? | [Recovering a real change to the rollback plan](docs/iterations/19-changes.md), [what reached the pause report and overview](docs/iterations/20-delivery.md) |
| Where could a correction get lost in CommonBasis itself? | [From a changed source to the operator view](docs/iterations/17-trace.md), [checking a passage or the whole document](docs/iterations/18-reread.md), [how the first pair went](docs/iterations/18-reread.md#how-the-pair-went) |
| Can a refreshed view still recommend the wrong action? | [Two corrections and one missed test](docs/iterations/16-reopen.md), [handoffs](experiments/alignment/reopen.md), [when to pause for Rob](docs/iterations/16-reopen.md#when-to-pause) |
| Can the right next step change while a check stays open? | [Four visits to a fictional release](docs/iterations/15-rollback.md), [original documents](experiments/alignment/rollback.md), [reading and setup costs](docs/iterations/15-rollback.md#was-the-view-worth-it) |
| Does a new sentence require new evidence? | [Two edits and a short handoff](docs/iterations/14-meaning.md), [what the tools returned](docs/iterations/14-meaning.md#what-the-tools-returned) |
| Which two README passages would we recommend today? | [Current preview and withdrawal alternative](docs/iterations/13-preview.md), [why the saved patch differs](docs/iterations/13-preview.md#what-the-reader-actually-receives) |
| How can a commitment outlive its tasks? | [First integrated trial](docs/iterations/09-commitment.md), [current reader recommendation](experiments/alignment/selection.md), [why we shifted direction](docs/iterations/08-design-review.md) |
| Did the plan help a fresh reader? | [Crank 16 comparison](docs/iterations/10-readers.md), [both answers](experiments/alignment/reader-answers.md), [new work-side evidence and scoring proposal](feedback/discussion-1.md#structured-join-spike) |
| Which other uses of a changed source need work? | [Fourteen links and three changes](docs/iterations/11-consumers.md), [replay the comparison](docs/iterations/11-consumers.md#reproduce-the-comparison) |
| Can we find a claim with no link beside it? | [Search and the existing records](docs/iterations/12-unlinked.md), [why three recommendations differed](docs/iterations/12-unlinked.md#how-the-same-change-got-three-answers) |
| What deserves work and when do we stop? | [Plan](NEXT.md), [commitments](project.json), [recorded tasks](work.json), [milestone procedure](experiments/README.md#one-local-turn), [run the local checks](experiments/README.md#check-the-work) |
| What did Rob ask for and endorse? | [Founding excerpts](docs/intent/conversation.md), [initial assessment](docs/intent/README.md), [later design reviews](docs/intent/design-review.md) |
| What could be simpler? | [Knowledge model](docs/design/knowledge-model.md), [conditions](docs/design/conditions.md), [agent handoff](docs/design/agent-protocol.md) |
| What can we actually infer? | [Catalog inputs](experiments/catalog/catalog.json), [checker](experiments/catalog/check.py), [worked results](experiments/catalog/results.md), [remaining work](experiments/catalog/02-propagation.md) |
| Can a new finding reach a decision? | [Initial failure](experiments/catalog/03-bootstrap.md), [trial plan](docs/intent/first-trial.md), [intake](docs/design/intake-trial.md), [reconsideration](docs/design/reconsideration.md), [session comparison](docs/design/session-trial.md) |
| What reaches the README? | [Replay and limits](experiments/alignment/README.md), [claims](experiments/alignment/claims.json), [routing](experiments/alignment/routing.json), [proposed edits](experiments/alignment/proposed.patch) |
| Does the README still capture the goal? | [Crank 8 wording recommendation and evidence](docs/iterations/05-readme-intent.md) |
| Could a reviewer discover a missing release requirement? | [Proposed blind comparison and scoring rules](docs/design/omissions.md) |
| Did structured review catch more blockers? | [Two pilots and a follow-up](docs/iterations/06-release-reviews.md), [reported corrections](feedback/discussion-1.md#digest-2), [Rob's score review](feedback/discussion-1.md#score-review) |
| Which details matter when summarizing a finding? | [Four handoffs and the cost of restoring context](experiments/alignment/qualifiers.md) |
| What if both reviewers already have the decisive evidence? | [Proposed comparison of reasoning and release decisions](docs/design/connections.md), [work-side scoring clarification](feedback/discussion-1.md#digest-3) |
| When does a reviewer need to check the source again? | [What the draft hides](experiments/alignment/reconsider.md), [two reviewers and 16 changes](experiments/alignment/versions.md), [recorded answers](experiments/alignment/versions/reviews.json) |
| Can a new session finish the previous review? | [Eight requests, one unavailable source and the cost of restarting](experiments/alignment/resume.md) |
| Did an implementer check the earlier decision in time? | [Comparison design](docs/design/implementation.md), [four synthetic implementations](experiments/alignment/implementation.md) |
| Would a real change to CommonBasis test that skill? | [Why the original Git status report gives too much away](docs/iterations/07-history.md) |
| Does a withdrawn change release the team from the obligation? | [Three hypothetical decisions on identical code](experiments/alignment/withdrawal.md) |
| Can a shorter handoff save reading across both rounds? | [Matched inputs and exact reconstruction](experiments/alignment/reading.md) |
| What changes with the target? | [Historical revisions](experiments/alignment/targets.md), [combined changes](experiments/alignment/pending.md), [evidence from different runs](experiments/alignment/condition-review.md) |
| Did an extra link help reviewers? | [Iteration 1](docs/iterations/01-pending-work.md), [paired review](experiments/alignment/paired/README.md), [scoring criteria](experiments/alignment/paired/scoring.md) |
| What did Rob authorize across environments? What is under review now? | [Iteration 2 · Relevance and condition adequacy](docs/iterations/02-relevance.md), [work-side reply](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20371277), [shared mechanisms](docs/design/mechanisms.md) |
| Can a known failure mechanism predict another miss? | [Experiments and results](experiments/alignment/mechanisms/), [predictions](experiments/alignment/mechanisms/predictions.md), [replay](experiments/alignment/mechanisms/run.py) |
| Can the remaining evidence support a challenged recommendation? | [Turn 2](docs/iterations/03-local-loop.md#what-each-source-can-establish), [independent support probe](experiments/alignment/support.py), [historical and live checks](experiments/alignment/passages.md) |
| How do work-side observations affect plans? | [Discussion #1](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20376299), [feedback handoff](feedback/README.md#work-side-friction), [Crank 4](docs/iterations/03-local-loop.md#turn-4) |

## Check a result

[The research guide](experiments/README.md#check-the-work) lists the tests and Windows launchers. Run `python3 -B experiments/alignment/replay.py` to see decisions the diff alone may omit. With the original Git history, these probes reconstruct temporary copies from pinned revisions.

```sh
python3 -B experiments/alignment/probe_pending.py
python3 -B experiments/alignment/paired/reproduce.py
python3 -B experiments/alignment/passages.py
```

The first deliberately constructs a combination with six failing tests. The [archive repair](docs/iterations/03-local-loop.md#archive-repair) keeps the saved draft and target in their pinned form under either checkout setting. The second checks software behavior. Session judgments and timings are recorded observations. The third compares four ways of reviewing two statements across nine disposable copies.

## Bring your own context

If your session knows the projects that motivated CommonBasis, where does that experience change your reading? An example the repository misses can be especially useful. Distinguish evidence from this checkout, prior experience and inference. Keep private sources in their original systems. [Feedback](feedback/README.md) can be as short as a finding and a source.
