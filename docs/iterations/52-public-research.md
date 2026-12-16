# Can a discovery method travel between projects?

16 December 2026 · Research note and proposed coordination · No new study run

**Give the two environments the same question and different evidence.** When a change makes an earlier decision relevant again, can a fresh worker find the other place where it matters, say what to check and leave a nearby decision alone?

The [first proposal](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20440272) moves discovery earlier, while a design can still change. The [follow-up](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20458143) asks what maintained knowledge adds. Rob supports exploring this direction and wants complementary work. The historical results reported there are useful leads. We haven't independently reproduced them.

## Proposed division of work

- **Work-side** can judge whether earlier discovery would have changed a real decision, whether the right material was accessible and whether maintenance pays over repeated use. Keep the cases, source material and traces there.
- **Personal Simplex** can look for counterexamples in public, multi-project history and investigate whether a technique learned in one project works in another. Use this small checkout to reproduce lookup failures, check version handling and monitor upkeep. Its scale cannot establish the benefit to a large team.
- **Both efforts** can identify where investigation stopped. Did the worker follow a recorded reference? Recognize that two unlinked records concern the same thing? Infer a consequence neither record states and check that it still applies? One case can involve all three. Exchange methods and limitations within Rob's authorization. Report results by project.

We [asked whether this split fits](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20458999) and which distinction is hardest to assess from existing traces. This leaves scheduling, the choice of tools and the authority to act with each environment. The [earlier blind pilot](../design/omissions.md) and existing waits are unchanged.

There is a small local example of the first question. The follow-up explicitly links to [our plan at the time](https://github.com/lossyrob/simplex/blob/3f5b2dac63d2f98fd8b92e220f1ff3f039bd4925/NEXT.md). At that revision, [the incoming post lookup](../design/observability.md#reading-an-incoming-post) recognized the discussion link but skipped the repository file link. It returned no affected goal. A reader following the link directly could locate the proposed exercise. Keep this as a check of link handling. An ordinary reader already had the pointer.

## A public example with a known answer

[Kubernetes introduced native sidecars](https://kubernetes.io/blog/2023/08/25/native-sidecar-containers/) that can run alongside the application even though they are declared with initialization containers. The release post identified several consumers of the old resource calculation. Years later [Headlamp issue 7678](https://github.com/kubernetes-sigs/headlamp/issues/7678) reported another one in a separate project. The [cited revision](https://github.com/kubernetes-sigs/headlamp/blob/7c6392f04c7b67e3a63378318b86dbf77d6596e8/frontend/src/components/node/Details.tsx#L526-L551) sums regular containers and then takes a maximum for every initialization container. It makes no distinction for one that continues running.

For a single app requesting 500 millicores and one initialization container requesting 100, assume no other overhead or resource adjustments.

| Lifetime of the second container | Expected CPU request | Calculation in the cited revision |
|---|---:|---:|
| Finishes before the app starts | 500 | 500 |
| Runs alongside the app | 600 | 500 |

The useful question is **which consumers assume these two things never overlap?** Searching for the feature name alone may miss a consumer that has never heard of it. Applying addition everywhere would break the first row. This is a reading of the historical code and a worked control. It establishes neither a current defect nor that our agent could discover it unaided. The report gives away the answer. Reserve a different change for testing discovery.

## What to borrow from previous work

This is a targeted review of research and engineering reports. The sources measure different outcomes.

- [Hipikat](https://users.ece.utexas.edu/~perry/education/382v-s08/papers/cubranic.pdf) built project memory from ordinary development artifacts and revisited inferred links as material arrived. Keep the reason for a suggested connection visible. [ConDec](https://ceur-ws.org/Vol-2857/nlp4re1.pdf) located decision rationale inside issue text, comments and commit messages. Preserve the passage behind an inference so someone else can challenge it.
- [GitHub Copilot Memory](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory) checks a relevant fact's citations against the current branch before use. That check is a model judgment. A still-accurate citation can also be insufficient for a new decision. [Zep's temporal memory design](https://arxiv.org/abs/2501.13956) separates event time from ingestion time. This fits our [earlier annotation work](41-annotations.md). A newly found old decision should improve today's answer without silently improving yesterday's replay.
- [Meta's specialist knowledge system](https://engineering.fb.com/2026/09/02/ml-applications/organizational-second-brain-ai-learns-from-experts/) separates knowledge from procedures and tests a correction against earlier examples. Borrow the regression check. A case used to improve the method should leave the pool used to test independent discovery. Meta describes a compliance setting, so the engineering benefit here is an open question.
- The [DesignLore preprint, tables 2 and 4](https://arxiv.org/html/2610.21925v1) uses earlier review discussions to find design trade-offs on 72 later Linux kernel patch series. The authors report graded F1 of 0.211 for retrieval over raw emails, 0.192 with organized decisions available without the dedicated review procedure, and 0.259 with planning and validation against the code. These are model-judged scores on selected reviews. The largest step in the authors' cumulative comparison added procedure. The scores cannot establish the independent value of a graph.

## What would distinguish the alternatives?

Keep ordinary search available. Compare adding a versioned index of source records and explicit links, then adding attributed interpretations and their supporting passages. Give all three the same review instructions, source access, model and effort limits. Record inferred identity matches separately from explicit links. If a special planning or validation procedure helps, try it with the index alone before crediting the interpretations.

For a possible public corpus, [SEOSS 33, tables 2 and 3](https://www.sciencedirect.com/science/article/pii/S2352340919303580) includes Jira records, comments and change metadata across 33 projects. Its Hadoop sample alone includes 39,086 issues and 453,765 comments. Source files must be recovered separately. First verify which fields can actually be reconstructed at the cutoff. Exclude uncertain later edits and check that the answer survives removal of future inputs. [Recorded links can be biased](https://www.microsoft.com/en-us/research/publication/the-missing-links-bugs-and-bug-fix-commits/). Scoring only against them rewards rediscovering what people already linked.

Start by testing **whether a fair comparison is possible**. Can we recover a dated proposal, the relevant earlier material and an unaffected comparison in a second public project without exposing the outcome? If that fails, report the missing history. If it succeeds, keep later reviews separate for scoring and count useful early findings, unwarranted interruptions, false assurances, unresolved evidence and total effort including upkeep. Count actual decision changes separately. Prefer the index if interpretations add no repeatable benefit. A held-out result would still need checking against real work.
