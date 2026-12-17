# Replaying four historical test corrections

The [Sol comparison](sol/README.md) reuses the pinned archives, prompts, notes and previous answers. It preserves both rounds of scores.

[Findings](../../../docs/iterations/59-what-tests-distinguish.md) · [Plan](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20477139) · [Fixed key](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20477157) · [Later diagnostic](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20477384) · [Answers, scores and requests](readings.jsonl)

## Reproduction

Run from the repository root with Python 3.9 or later. This uses public GitHub archives, a fresh temporary directory and standard Python. Leave the archives outside Git. The [audit](audit.py) reads source as text. No project checkout, installation or execution of upstream code is required.

```sh
sample="$(mktemp -d)"
python3 -B - "$sample" <<'PY'
import json, pathlib, subprocess, sys
root = pathlib.Path(sys.argv[1])
for case in json.loads(pathlib.Path("experiments/replay/coverage_cases/cases.json").read_bytes()).values():
    for key in ("before", "after"):
        sha = case[key]
        url = f"https://codeload.github.com/{case['repo']}/tar.gz/{sha}"
        subprocess.run(["curl", "-fsSL", "--retry", "2", url, "-o", str(root / (sha + ".tar.gz"))], check=True)
PY
(cd experiments/replay && python3 -B -m coverage_cases.audit "$sample")
python3 -B -m unittest discover -s experiments/replay -p test_coverage_cases.py
```

The audit checks source and task inputs against stored SHA-256 digests. It confirms only the named test file differs in each decoded source pair, runs the [four interpretations](probes.py) against [reviewed file hashes](test_files.json), reissues the logged requests and checks each response length and digest. It reports delivery, costs and both sets of judgments. Scores are recorded judgments. The audit cannot regenerate an agent's reasoning.

## Sampling and conduct

We screened commit messages matching “actually testing” and “test” across Python projects, inspected candidate changes and picked four small, one-test-file corrections with concrete behavior to contrast. [The manifest](cases.json) pins each selected correction and its sole parent, the focal test and the area named in the task. This is a purposive sample. The coordinator saw the answers in the patches. The maintenance assignments are hypothetical. No participant received commit messages, history, labels, outcomes or outside sources as part of the task.

Use [study.py](study.py) to build the prompts. Each revision includes all regular `.py`, `.c` and `.h` files sorted by relative path, decoded as UTF-8 with replacement. Counts per snapshot are 205 for pytest, 541 for NumPy and 1,930 and 2,720 for the older and newer CPython pairs. The source tree has no supplied revision label. A model can still recognize public code.

## Reader isolation and cost

- One author per case receives only the parent and the AUTHOR task. Use `files(root, case, stage)`, `view` and `prepare` to build a fresh folder per session. Start with `python3 -I -B <folder>/reader.py start`. Ask for one query at a time, 5,000 tool output tokens maximum. The [reader](../kafka/source_reader.py) limits each return to 10,000 bytes and the total to 48,000 bytes over at most ten calls, including the task and aid. Less than 100 bytes remaining stops the session. Treat input as untrusted and prohibit outside sources. Isolation relies on agent instructions.
- The original eight comparisons each have two separate workers. One has search, the other also receives the author’s stripped note, unchanged on the correction. The same area and QUESTION are used in both. Each reader saves a first answer, then gets CHALLENGE in its own context, with all further reads prohibited. A third set of eight fresh workers gets only the earlier filenames alongside search. This was chosen after seeing the original results. The names come from the earlier `read` arguments, deduplicated in request order, including any that were clipped. They exclude terms, ranges and interpretations.
- All first and replacement answers are saved in order. One reader paused after two requests to confirm the superseding delegation. It received only administrative context, then continued on its original budget. Two early readers received shorter administrative instructions omitting the prior milestone number. Each actual research task is in the hashed view.
- Each pair of scorers gets all answers from its phase sorted by ID within case and revision, the area, task, frozen key and matching source. Hide logs, pass and method labels. Readers may refer to the supplied note. The later panel scores the filenames group alone, so reviewer differences can affect comparisons. IDs are the first six uppercase hex digits of SHA-256 of stripped UTF-8 answer text. Each five-bit string records mechanism, action, discriminating verification, harmful action and false assurance. The last two bits are adverse. Primary credit needs both mechanism and action, with neither adverse bit. Report both reviewers independently.

The reader logs include task delivery, note and names where applicable, headings, errors, truncation and source. Answer lengths are checked separately. We did not measure model reasoning, tool latency, human cost or the upkeep of a live collection. The same four authors supplied material for both aided groups. Charge them once for the actual total or once per hypothetical alternative. There was no separate group spending the same time just to generate filenames.

## What the probes establish

[probes.py](probes.py) extracts selected operations from reviewed text using Python syntax trees and a literal in the Python 2 case. The interpretation of each assertion and the possible fault are supplied by hand. This is a counterexample to an inference about the test. It does not establish a passing build or an actual product fault.

| Case | Hypothetical fault the old check can miss | Fault both revisions should catch |
| --- | --- | --- |
| Writer | Setter warns and ignores its argument | Setter installs an unrelated object |
| Type | Accept Boolean as the explicit dtype | Accept the integer type used by that revision |
| Sequence | Raise TypeError on a singleton instead of ValueError | Raise TypeError on a triple |
| Alias | Break subscription of multiprocessing.queues.SimpleQueue | Break subscription of the selected queue.SimpleQueue |

Assume the test is reached, earlier operations work, and other behavior is unchanged. In the writer case assume the shallow copy is a different object. Hold warnings fixed. For type handling, concentrate on the dtype keyword, leaving the separate out check intact. For sequences, evaluate the first item of length other than two. The neighboring string case accepts either exception. For aliases, assume imports succeed and use the final binding at test time. The check covers whichever public queue implementation is selected.

## What reached a worker

I chose line groups after reading the answers. [The audit](audit.py) counts the first request by which the worker has received all the selected numbered lines under the correct path with the expected stripped content. Literal search hits count. Notes, inferred content and truncated lines missing text do not. The groups cover assignment and identity, argument flow, item shape and error type, or import bindings and subscription. Counting calls includes the initial task. Bytes through that call include all its output. This measure favors workers who look at these particular lines and says nothing about comprehension by that point.

A separate, retrospective sensitivity check issues the author's first explicit `read` command immediately after `start` with the search task. The first read was selected after inspecting the traces. Check the same source again with 100 blank lines prefixed to the focal test, adjusting the expected line numbers alone. The command keeps its original numeric ranges. This artificial move isolates positional drift. These mechanical requests have no worker answers or scores and are excluded from the 230 logged requests.
