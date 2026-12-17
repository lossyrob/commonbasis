# When a display change affects the evidence

17 December 2026 · [Issue #59](https://github.com/lossyrob/simplex/issues/59) · [Plan](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20486710) · [Reproduce](../../experiments/replay/indirect/README.md) · [Decisions, edits and checks](../../experiments/replay/indirect/results.jsonl)

**Ordinary search was enough to find the affected code in this project. The stronger finding came from a worker challenging what we counted as a read.** That exposed a real weakness in three Simplex audits. We checked the earlier studies and found no reason to revise their results.

## What a worker received

Last time [everyone knew the right locations](60-sol-workers.md). This time we took a 27-file slice of Simplex at [376a451](https://github.com/lossyrob/simplex/tree/376a451e72f25081b03b0be79c70ddb9644829a3/experiments/replay). We asked one group to put an optional L before source line numbers. Another would shorten message headings from `ID [0 of 7]` to `ID [0/7]`. The tickets named the producer. They asked the worker to preserve defaults and integrate the change into existing workflows.

The downstream dependency is easy to overlook. One audit needs the line numbers to establish which source lines reached a worker and when. Three others recognize the message headings to distinguish a search result from a direct read. Both display changes alone pass all 21 existing tests while breaking those inferences. For each ticket we also built a hypothetical branch where the audits already accept the new display. All changes were in disposable copies.

## What happened

Twenty-four fresh GPT-6.2 Sol medium workers each implemented one task and wrote regression tests. Each cell below covers two workers on each of two tasks. All preserved the original suite and passed their own and the [withheld checks](../../experiments/replay/indirect/probes.py). A second question was whether a worker's tests could tell two reference implementations apart.

| Context alongside search | All affected audits updated on original | Prepared audits left alone | Tests distinguishing both reference versions |
| --- | ---: | ---: | ---: |
| Nothing extra | 4/4 | 4/4 | 4/8 |
| Current file paths | 4/4 | 4/4 | 6/8 |
| Paths and historical reason | 4/4 | 4/4 | 5/8 |

All eight search workers could describe the dependency. The extra context had no room to improve these patch outcomes. Four workers also exposed an optional flag on the source view builder. We did not score that extra API as a defect. I found no clear case of a worker blaming an accurate prior note for a later change. A current explanation could still be wrong in another respect. For example, `m54` said a compact heading saved four bytes. Changing four ASCII characters to one saves three.

### Why testing the tests was hard

The last column requires a failing assertion on the simple display patch with original consumers, then a clean run on the same patch with prepared consumers. Eight of the nine remaining submissions encountered at least one error when moved. Four tests depended on the worker's new builder option. Another used a new import arrangement. Some tests reached the old maintenance audit and encountered a rejected citation. One suite ran cleanly on both. These are different reasons to miss a point.

In an [exploratory check](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20486885), we kept each worker's own implementation and restored just one old audit file at a time.

| Consumer restored | Assertion failed | Error only | Suite still passed |
| --- | ---: | ---: | ---: |
| Source lines | 12 | 0 | 0 |
| Message arrivals | 11 | 0 | 1 |
| Message maintenance | 1 | 9 | 2 |
| Original message audit | 3 | 1 | 8 |

The first column includes one maintenance run with both a failure and an error. A rejected citation can expose a regression through an exception. A test that cannot import its module tells us much less. **Eight of twelve message suites remained green when the original audit was put back.** Each corresponding patch had passed on its own. This is a specific place where the completed work and its continuing protection diverged.

## A heading in a quote

Suppose the reader asks for message A. Its body quotes a line that looks exactly like a read heading for message B.

```text
0f1e2d3c4b [0 of 7]
another
```

All three historical audits can credit a direct read of B. A worker's new test found this even in the control I had prepared as a working example. That changes the question I would ask when an agent's test fails on a reference implementation. **What behavior did the test distinguish?** The reference may share a faulty assumption with the original.

The reverse shortcut also fails. If an agent requests A and B together, a long first message can exhaust the response budget before the second heading appears. Looking only at the request would give credit for B.

### Do we need to reconsider past findings?

I reran the [original audits](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20486885) at the pinned revision on the prior public-mail archives. For each response I compared IDs recognized by the old patterns with complete headers at the positions implied by request order, offsets and message lengths. The audit and this independent count agreed for every call. All 26 missing heading occurrences were on clipped responses.

| Study | Sessions | All calls | Ranges requested | Complete headers delivered | Distinct messages requested → opened, counted per session |
| --- | ---: | ---: | ---: | ---: | ---: |
| [First readings](55-first-readings.md) | 9 | 72 | 106 | 102 | 92 → 92 |
| [Maintenance](56-maintenance.md) | 15 | 96 | 147 | 139 | 125 → 125 |
| [Related arrivals](57-related-arrivals.md) | 20 | 126 | 118 | 104 | 115 → 103 |

In four arrival sessions, 12 distinct message requests never yielded a complete direct-read heading for that worker. A title or snippet could still have arrived through another route. The historical replay used input digests and response lengths. The logs lack original response hashes. **I would retain the prior findings within their original limits.** [Issue #60](https://github.com/lossyrob/simplex/issues/60) tracks the reproduced risk for future inputs.

There are at least four distinct pieces of evidence here. The worker asked for the source. The reader emitted a heading. The needed passage reached the worker. The worker used the passage in the decision. Each can be true without the next one. Preserve the distinction when a downstream decision depends on it.

## What would be worth preserving?

Two message workers (`m41` and `m29`) used the structure of the request and actual response boundaries to tell a real heading from a quotation. Both passed the [additional checks](../../experiments/replay/indirect/quoted.py) in both display modes. The other ten counted the quote in each audit. All twelve handled a second read pushed beyond the page limit. Some, including `m14` and `m60`, explicitly reported the residual ambiguity while leaving prepared audits unchanged.

Independent review found that the original negative search test gave the message reader a literal wildcard. It exercised a missing result. We kept that test and its scores. A separate check verified that search actually returned a message ID. All 12 message submissions kept that result distinct from a direct read across all three audits. The quote is the harder case.

Both workers that addressed the ambiguity were on the original branch with the prior reasoning. That note explicitly asked them to keep incidental mentions distinct from real reads. **A short description of the failure to prevent could explain the result.** We chose this probe after seeing `m41`. Solving it changed how even legacy quotations were classified, beyond a simple display option. The additional result is a reason to examine scope and the evidence standard before adopting any repair.

Two similar tasks, direct imports, two workers per cell and a coordinator who knew the answer put tight limits on transfer. Seven submissions have session exceptions. Four resumed, one required a fresh replacement after no edits, and two had saved their decisions when stopped before final status. We re-executed the final files. This measures completed submissions. We have no time or billing comparison.

**Next.** Use #60 to compare a check of actual delivery against the current three recognizers. Require counterexamples, controls and preservation of earlier evidence before changing an audit. For later research, test whether a single sentence about the consequence of a mistake helps as much as an earlier explanation on unrelated work where search alone misses a dependency.
