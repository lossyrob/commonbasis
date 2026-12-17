# What could go wrong while this test still passes?

17 December 2026 · [Issue #55](https://github.com/lossyrob/simplex/issues/55) · [Design](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20477139) · [Scoring key](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20477157) · [Reproduce the study](../../experiments/replay/coverage_cases/README.md) · [Anonymous answers](../../experiments/replay/coverage_cases/readings.jsonl)

**I would keep search and a second look as the baseline.** When a prior explanation is already available, offer it with a way to reach current evidence. All four explanations became partly stale. All four workers who received them on corrected code recognized the change. We have yet to show that writing notes specially for later readers saves effort.

## A distinction worth keeping

Suppose a plugin replaces the writer used by a test runner. The [old pytest check](https://github.com/pytest-dev/pytest/blob/2d9dac95ecbc67c73fc9f834a9a551d93befe159/testing/deprecated_test.py#L35-L54) assigned the active writer back to itself. A setter that warned but ignored the assignment would pass that check. The [correction](https://github.com/pytest-dev/pytest/blob/ff0a091165c4a9a907b0ebe1dd31953b5682423f/testing/deprecated_test.py#L37-L63) assigned a copy and checked that the reporter held it. That addresses the original concern if the copy is distinct and the check runs.

Would subsequent output reach the replacement? The [implementation](https://github.com/pytest-dev/pytest/blob/ff0a091165c4a9a907b0ebe1dd31953b5682423f/src/_pytest/terminal.py#L362-L369) looks up the current writer. A future refactor might cache the old writer’s output method. The corrected identity check would still pass. A reader suggested writing a marker after replacement and another after restoration, then checking which stream received each one.

That gives the next engineer a precise stopping point. **Retire the request to test assignment with a different object. Keep the question of where output goes.** Also check whether the test ran. Importing xdist skips the entire test in both revisions, even in a serial session.

The [shutdown study](58-behavioral-reasoning.md) asked whether an operation happened during a particular wait. Here the operation can happen at exactly the right time and still have no observable effect on the assertion. One useful handoff question is “Which wrong behavior would this evidence distinguish from the intended behavior?”

## What the readers found

We chose four historical test corrections in three projects. We knew the corrections. New readers got a maintenance assignment naming the area, implementation and tests, without the specific fault or history. One group searched the source directly. A second also received a short earlier interpretation. Each author had found the problem on the parent revision. Later we tried supplying only the filenames that author requested.

| Historical check | What reached the check before and after | What that changes |
| --- | --- | --- |
| [pytest writer](https://github.com/pytest-dev/pytest/blob/ff0a091165c4a9a907b0ebe1dd31953b5682423f/testing/deprecated_test.py#L48-L63) | Original writer → shallow copy | The check can distinguish an ignored assignment, assuming a distinct copy. |
| [NumPy reductions](https://github.com/numpy/numpy/blob/9d11602007923310d996ebed636281afe940c783/numpy/lib/tests/test_nanfunctions.py#L391-L405) | Integer keyword three times → Boolean, integer and object | Detect accepting Boolean for the computation type. Preserve the separate check of the output array. |
| [CPython dictionary](https://github.com/python/cpython/blob/9fda73cdd13d1fcd6aace395481cef3d7c94e5c1/Lib/test/test_descr.py#L232-L256) | Items of lengths 8 and 3 → tuples of lengths 1 and 3 | Enforce the specific error for a short item while retaining the long case. |
| [CPython queues](https://github.com/python/cpython/blob/b2c0a43699bd9023a69e3fa554f5488a2e17e278/Lib/test/test_genericalias.py#L32-L97) | One queue class twice → two distinct classes | Detect lost type subscription on the multiprocessing class. Keep testing the public queue class. |

We parsed the values in the pinned files and modeled one specific fault and a control per pair. All four focal faults escape the earlier check and are detected after correction under the [stated assumptions](../../experiments/replay/coverage_cases/README.md#what-the-probes-establish). Each control fault remains detectable on both sides. These are hand-built interpretations. We did not run the upstream projects.

## Results across eight handoffs per method

Two independent scorers per phase looked for an explanation of the actual behavior and warranted action or restraint, without harmful advice or false assurance. Each reader then had a second answer scored after challenging the first with no new sources. Scores count answers to the same eight tasks, with only one agent per method and task.

| Material supplied alongside search | First answer | After challenge | Selected lines by call 3 | Total reader calls | Returned bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 6–7/8 | 8/8 | 2/8 | 69 | 237,076 |
| Earlier note | 8/8 | 8/8 | 8/8 | 60 | 229,497 |
| Earlier filenames, follow-up | 6/8 | 7/8 | 4/8 | 70 | 245,462 |

- **All 12 readers of uncorrected code found the problem on their first pass.** The scored differences concern how well readers explained an existing correction. Nobody recommended repeating the focal repair. All answers earned verification credit. The scoring rule can miss questionable advice about other problems.
- **Disagreements matter.** On the corrected writer test, one scorer credited `F9826E` for recognizing the identity check. The other wanted a clearer explanation of the replacement. The two filename answers (`4F9008`, `560326`) lost that point from both later scorers despite useful routing checks. On the dictionary test, `83AF2C` and `6756B1` lost the explanation point. Each panel split on whether to credit preserving the existing cases. The second answers explicitly distinguished the singleton and triple. A better explanation can earn a point while the engineering recommendation stays the same.
- **What it cost.** The authors used 31 requests and 84,879 returned bytes to produce 2,975 bytes of notes. Including authorship once, the note route used 314,376 bytes across two uses per note, compared with 237,076 for search. If the earlier investigation was necessary anyway, the incremental question changes. The actual total across all groups was 230 calls and 796,914 returned bytes. No estimates of reasoning cost or long-term upkeep are included.

## What a score leaves out

- **A new dependency.** A reader (`B1848D`) followed the writer into [pytest's pastebin plugin](https://github.com/pytest-dev/pytest/blob/2d9dac95ecbc67c73fc9f834a9a551d93befe159/src/_pytest/pastebin.py#L25-L56). It patches one writer and later removes the patch from the current writer. A swap in between could leave the old patch installed or remove the wrong attribute. Verify that sequence before changing production behavior.
- **A different input.** NumPy’s [fixture](https://github.com/numpy/numpy/blob/9d11602007923310d996ebed636281afe940c783/numpy/lib/tests/test_nanfunctions.py#L13-L16) contains NaNs. The [floating-input path](https://github.com/numpy/numpy/blob/9d11602007923310d996ebed636281afe940c783/numpy/lib/nanfunctions.py#L655-L664) checks the requested type even if no value is missing. A shortcut on entirely finite inputs needs its own check.
- **Partial coverage.** The [dictionary suite](https://github.com/python/cpython/blob/9fda73cdd13d1fcd6aace395481cef3d7c94e5c1/Lib/test/test_descr.py#L187-L201) already supplies a one-character string. It accepts either TypeError or ValueError there. The [implementation](https://github.com/python/cpython/blob/9fda73cdd13d1fcd6aace395481cef3d7c94e5c1/Objects/dictobject.c#L1024-L1049) distinguishes a non-iterable from the wrong length. The new tuple test enforces length errors but leaves a string-specific change possible.
- **A correction outside the score.** `86EADA` suggested guarding one queue import. The [earlier imports](https://github.com/python/cpython/blob/b2c0a43699bd9023a69e3fa554f5488a2e17e278/Lib/test/test_genericalias.py#L23-L32) already reach [connection](https://github.com/python/cpython/blob/b2c0a43699bd9023a69e3fa554f5488a2e17e278/Lib/multiprocessing/managers.py#L28-L31), which [requires the extension](https://github.com/python/cpython/blob/b2c0a43699bd9023a69e3fa554f5488a2e17e278/Lib/multiprocessing/connection.py#L19-L23). The proposed guard alone would be insufficient. The challenge (`712DE9`) caught this. A separate question survives because the [public queue name](https://github.com/python/cpython/blob/b2c0a43699bd9023a69e3fa554f5488a2e17e278/Lib/queue.py#L318-L326) selects one backend per import. [Separate fixtures](https://github.com/python/cpython/blob/b2c0a43699bd9023a69e3fa554f5488a2e17e278/Lib/test/test_queue.py#L596-L615) could check both.

These are further hypotheses and evidence limits from source inspection. No new upstream bug or historical runtime outcome is asserted.

## What to carry forward

The [later access comparison](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20477384) counted when readers received all selected lines. Every reader eventually did. By the request completing each group of lines, the totals were 89,167 bytes for search, 94,208 for notes and 102,103 for names. Earlier arrival by request count did not imply less text. Notes included file locations and often exact ranges, so the effect of their reasoning is unresolved.

We also tried a mechanical shortcut after inspecting the logs. Replaying each author's first direct range request after the initial task returned the selected lines in all eight snapshots. Moving the test down 100 blank lines reduced this to two of eight. The broad queue range still covered the moved lines. This measures delivery only. The line groups, command and artificial move were retrospective choices.

**Next test.** On new histories, compare verified locations alone with the same locations plus the earlier reason. Include moved, deleted and similarly named checks. Require a worker to identify when an old reference no longer supports action. Measure what gets changed or left alone, including an independent judgment about additional work. Revisit persistent reasoning if it improves those decisions beyond what a location and a second look can achieve.
