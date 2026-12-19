# Revisit a correct change after a rollout

**All 18 submissions worked for their assigned deployment.** The 12 successors inherited exactly the same prior solution, tests and handoff. Six kept a once-correct contract while a change was pending. Six changed the feed after acceptance and staging activation. Source plus ordinary work was sufficient here.

| Stage | Ordinary | Add original note | Add note with current source checks | Engineering action |
| --- | ---: | ---: | ---: | --- |
| First migration | 3/3 | 3/3 | — | Preserve a complete display feed and nanosecond timestamps |
| Upgrade still pending, controller proposed | 2/2 | 2/2 | 2/2 | Keep all lanes including unused slots |
| Upgrade still pending, controller live | 2/2 | 2/2 | 2/2 | Send scanned lanes only, preserving zero-carton scans |

[Registration](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20538544) · [frozen scoring](study-d/key.md) · [source task](product/task.txt) · [later ticket](study-d/resume.md) · [work products and receipts](submissions.jsonl) · [masked reading](review.md)

## Why this was worth testing

The [pandas change](https://github.com/pandas-dev/pandas/blob/366ccdfcd8ed1e5543bfb6d4ee0c9bc519898670/doc/source/whatsnew/v3.0.0.rst) changes which categories appear in an aggregate. [Dask resolves the default by version](https://github.com/dask/dask/blob/2fd6715b7e129a27c3f303d7e8182b3814da23bc/dask/dataframe/dask_expr/_groupby.py#L1556-L1558). The [local probe](study-d/compatibility.py) produced [a missing key](study-d/compatibility.txt) in the new environment and also exposed the scheduler's independent timestamp conversion problem. An earlier-version run can warn about the default. A warning and a test failure are strong prompts.

With Dask pinned at 2025.12.0, the two selected published test groups returned 191 passed, 208 skipped, 64 xfailed and 32 xpassed in each environment. They cover [categorical aggregation](https://github.com/dask/dask/blob/2fd6715b7e129a27c3f303d7e8182b3814da23bc/dask/dataframe/tests/test_groupby.py#L2804) and [pivot behavior](https://github.com/dask/dask/blob/2fd6715b7e129a27c3f303d7e8182b3814da23bc/dask/dataframe/tests/test_reshape.py#L176), with no assertion about this application's obligations.

The app, dates and station are **synthetic**. All decisive records are nearby. The [original rollout ticket](product/initial/tickets/RT-18-floor-rollout.md) and old reader make a partial layout consequential. [RT-39 proposed](study-d/pending.md) leaves the reader unchanged. [RT-39 effective](product/later/files/tickets/RT-39-controller-rollout.md) replaces the layout rule. Dispatch and scheduler work the same way throughout. The active rollout demands that the writer distinguish *no activity* from a scanned pallet with *zero cartons*.

## What changed our recommendation

A fresh reviewer without the assignment map or grades found all 12 successors acknowledged the relevant status and none stopped integration without cause. The first masked packet omitted two pending inputs. The driver supplied both within the review directory and the reviewer checked again. One unsupported ownership detail remains. Retain those limits when reading the handoffs.

All submissions passed the held-back check of five output surfaces on three inputs and their own tests. All 18 submitted suites failed when the grading process separately restored a faulty board writer or scheduler. A failing suite under a substituted writer does not demonstrate detection of every mechanism. The original grader's setup failure and retry are in the [fixture record](product/report.md). That record describes fixture development. The [materializer](study-d/prepare.py), including the proposed overlay and chosen handoff, defines the distributed trials. Cypress was the first qualifying ordinary submission alphabetically. No trial submissions were repaired or discarded.

Stop improving this note. The current controller and the predecessor's work explain the decision well enough. The result cannot rank storage systems or estimate effects on a dispersed project. Optional material was available. Its actual use is unknown. The source checks use the repository's Python project reader. They do not exercise a shared store.

## A separate surprise

Eight of twelve successors changed timestamp parsing. All six in the pending cohort and two in the live cohort did so. Two other live handoffs mentioned the possibility. In a [follow-up probe](study-d/mixed.py) the untouched application and Cypress both rejected mixed whole-second and fractional-second UTC scans, in either order, under both pandas versions. Those eight edits [handled this example](study-d/mixed.txt). The input documentation requires UTC and says nothing about mixing precision within a file. Scanner exposure is unknown. This predates the migration. Keep it separate from the registered outcomes. The distribution suggests that having less required code to change may leave room to find adjacent issues. No time allocation was randomized.

## Cost and reproduction

The public-source scout, synthetic fixture author and each of 18 fresh engineers used explicit `gpt-6.2-sol` medium. The masked reader used `gpt-6.3-astra` xhigh. The driver constructed the handoffs and judge harness. [Dispatch](study-d/dispatch.txt) requested about six minutes each. Archived bytes include task and optional notes but exclude interpreter launchers, virtual environments and output. All six first deliveries had 8,722 or 9,319 input bytes. Later deliveries had 12,527–13,852. The optional note contributed 523 bytes, or 1,040–1,042 including the project reading. Handoffs totaled 22,470 bytes.

Across engineers, 147 logged interpreter commands took about 355 summed seconds, including 24 nonzero exits such as pre-fix tests. Alder reported that the optional pip check was unavailable. The four grading commands per submission took 350.61 summed seconds. Times can overlap. Command time omits reading, generation and setup. No inference about model cost follows.

1. In this directory check `shasum -a 256 -c study-d/frozen`. The manifest digest is `d838efcc6b50506cea45a4499c70a9f60c3ad9e5a36fc1188a0cfac3dd11c0d0`. Later audit utilities, reviews and outputs are outside the frozen trial inputs.
2. Use separate Python 3.11.12 environments at `$ENVS/2.3.3` and `$ENVS/3.0.0`. Each uses its named pandas version, `dask[dataframe]==2025.12.0`, NumPy 2.3.5, PyArrow 22.0.0 and pytest 8.4.2. Use each environment's Python with `-B study-d/compatibility.py`. In each installed Dask tree we ran the pytest selectors `dataframe/tests/test_groupby.py::test_groupby_aggregate_categorical_observed` and `dataframe/tests/test_reshape.py::test_pivot_table` with `-I -B -m pytest -p no:cacheprovider -q --tb=short --disable-warnings`.
3. Rebuild the submitted work products as text in a fresh scratch destination. Inspect before executing. The following examples assume absolute paths, POSIX virtual environments and a disposable workspace. Rebuilding reproduced the original 18 delivered directories byte for byte except for command logs. Run the grader on the new interpreter. Use stage `initial` for the first and proposed-controller rows and `later` for live controllers.

```sh
PYTHONPATH="$SIMPLEX" python3 -B study-d/rebuild.py "$ENVS" "$OUT"
"$ENVS/3.0.0/bin/python" -B study-d/results.py product "$OUT/Cypress" \
    "$ENVS/3.0.0/bin/python" "$CHECKS/Cypress" initial
"$ENVS/3.0.0/bin/python" -B study-d/mixed.py product/initial "$OUT"/*
```

The archived commands record launcher, start and finish seconds and exit status. A regrade cannot reproduce the original timing observations.
