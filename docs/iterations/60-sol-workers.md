# Can a smaller working model recognize what still needs doing?

17 December 2026 · [Issue #57](https://github.com/lossyrob/simplex/issues/57) · [Rob's direction](../intent/design-review.md#models-in-maintenance-studies) · [Reader results](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20478927) · [Reproduce](../../experiments/replay/coverage_cases/sol/README.md)

**Keep testing with Sol medium. Give it a way to find the relevant code and a chance to challenge its answer.** When a useful earlier explanation already exists, show the revision it describes. We have little evidence yet for routinely paying an agent to produce one. Readers who received a note with locations and reasoning more often explained what a corrected test proved. In a small coding task where everyone knew where to look, both groups got the implementation right.

## A good decision can leave bad history behind

An earlier engineer could have warned that a CPython test never exercised an item that was too short. On the [earlier revision](https://github.com/python/cpython/blob/cf31d5d5d01dfcddc99bd3888543d4c161914ac3/Lib/test/test_descr.py#L249-L256), the first item was the string `'tooshort'`, eight characters long. On the [correction](https://github.com/python/cpython/blob/9fda73cdd13d1fcd6aace395481cef3d7c94e5c1/Lib/test/test_descr.py#L249-L256), that string was inside a one-element tuple. Now the test really did check a short item.

A Sol reader correctly advised preserving the check. It also said the old note had misread the example. The note was accurate when written. The challenge removed the accusation. Compare [original note 5296BE](../../experiments/replay/coverage_cases/readings.jsonl) with [answer D5051E060C and its revision](../../experiments/replay/coverage_cases/sol/workers.jsonl). The worker saw only the current snapshot and earlier prose. Both scorers gave full credit on both passes.

**Candidate distinction for Simplex.** “The repair is unnecessary now” can be established from current code alone. “The original report was mistaken” needs evidence about the earlier state. A worker should be able to retire the action while leaving that second question open. This is one example outside the scoring key.

## What the readers did

We reused [four historical test corrections](59-what-tests-distinguish.md) and the same eight maintenance questions per method. We requested GPT-6.2 Sol at medium effort for every evaluated reader and implementer. Coordination and independent scoring used GPT-6.3 Astra at xhigh effort. For the earlier readers we infer Astra xhigh from the driver settings and inheritance. The [settings record](../../experiments/replay/coverage_cases/sol/roles.json) distinguishes those attributions. This comparison varies model and effort together across two rounds.

Two independent judges per case scored earlier and new answers together, without method, model or pass labels. Primary credit requires explaining what the test distinguishes and recommending appropriate action or restraint without focal harm or false assurance. Each cell counts up to eight answers. The second pass challenges the first without fetching more evidence.

| Aid alongside source search | Earlier first → second | Sol first → second | All selected lines by call 3, Sol | Sol calls | Sol bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 6–7 → 7–8 | 4–5 → 6–7 | 3 | 72 | 179,449 |
| Earlier working note | 8 → 8 | 8 → 8 | 8 | 51 | 139,239 |
| Earlier filenames | 6–7 → 7–8 | 4–5 → 6–7 | 4 | 66 | 183,228 |

- **Where Sol struggled.** On the uncorrected code, 11/12 first answers and all 12 challenges earned primary credit. The missed explanation concerned the short item above. On corrected code, 5–7/12 rose to 8–10/12. All 24 challenged answers earned action credit. For example, a reader protected rejection of invalid NumPy types without explaining that the existing loop already varied the argument.
- **A second pass has tradeoffs.** Sol gained four primary successes, with no primary losses. Verification credit went from 23 to 22–23 of 24. One judge found the revised queue answer less specific about checking the multiprocessing class. Neither judge pair flagged focal harm or false assurance. The historical attribution above shows why that is a limited claim.
- **Judgment matters.** The [new votes](../../experiments/replay/coverage_cases/sol/scores.jsonl) disagree on at least one bit for 9/96 answers, on primary credit for eight. Ranges combine the first and second grader positions within each pair. Originally both judges gave earlier search 8/8 after challenge. The new pair on the writer case differed about whether an answer sufficiently explained the identity check. Both rounds of votes are preserved.
- **Cost depends on who wrote the note.** All readers eventually received the selected lines. Sol used 189 requests and 501,916 returned bytes across methods versus 199 and 712,035 earlier, a 29.5% reduction. These include the prompt and aids delivered by the reader. The four earlier authors cost 31 requests and 84,879 bytes once. Charging all of that to the Sol note arm would bring it to 224,118 bytes, above unaided search. We have no measured reasoning tokens, wall time comparison or billing.
- **Uncertainty.** One worker per method and snapshot, four selected histories with successful earlier notes. Notes bundled reasons and precise locations. The reused line groups were originally chosen after seeing answers. Ten Sol readings had session exceptions, including a replacement before any request. Among the 14 without exceptions, 9–11 first answers rose to 11–13 after challenge. Interruptions were uneven across methods. No causal model ranking follows.

## Could Sol implement the right change?

[Eight fresh workers](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20478473) added a way to redirect output in a tiny local Python project. Each received the same three relevant locations. Half also received a historical explanation of how recording could break. Two workers tried each combination.

When recording was attached to the **writer**, switching destinations could lose lines and later restore the wrong writer. All four workers moved recording to the report. When recording already followed the **report**, all four left it alone. This was a new, deliberately simple exercise inspired by the writer study. These workers had no access to the earlier answers.

All eight patches passed the original test, their own tests and all four [hidden checks](../../experiments/replay/coverage_cases/sol/held_out.py). A simple setter passed the original test in both versions and failed three hidden checks only in the first. We put each worker's tests on that setter in both versions. **All eight contributed a failing assertion on the broken version that passed on the working one.** One additional test in `i62` also raised an error on the old version when it tried to wrap a read-only method. We counted the separate assertion. [Edits, reasons and execution results](../../experiments/replay/coverage_cases/sol/work.jsonl) include two sessions resumed before editing.

## What would change the recommendation?

Try an unfamiliar implementation task with a dependent component outside the named files. Compare ordinary search, current locations and those same locations plus an earlier reason linked to its revision. Include a case where the previous repair would now be wrong. Score broken behavior caught, unnecessary edits, useful tests, historical misstatements and maintenance cost separately. If the extra context improves actual work, repeat with stronger workers to check for regressions. The current exercise leaves discovery, live upkeep and any general delegation policy open.
