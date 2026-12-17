# Sol readers and implementers

[Decision and limits](../../../../docs/iterations/60-sol-workers.md) · [Reader plan](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20478173) · [Implementation plan](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20478473) · [Scoring key](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20477157)

## Reproduce the observations

Follow the [parent instructions](../README.md#reproduction) to populate `$sample` outside Git. From the root in the same shell, with Python 3.9 or later, run

```sh
python3 -B -m unittest discover -s experiments/replay -p test_sol.py
(cd experiments/replay && python3 -B -m coverage_cases.sol.compare "$sample")
(cd experiments/replay && python3 -B -m coverage_cases.sol.check_work)
```

[compare.py](compare.py) reconstructs the 24 shared inputs, checks both cohorts' request and response records, reports selected lines delivered, and joins the saved scores to both sets of answers. [check_work.py](check_work.py) checks the implementation inputs and edits. These steps run no submitted code. The unit tests run the local controls. The ordinary project checkpoint includes the unit tests. It neither downloads source nor replays the full archive or the submissions.

To repeat actual execution, first inspect the Python in [work.jsonl](work.jsonl) and the [withheld tests](held_out.py). Use a disposable environment suitable for that code. The runner uses fresh temporary directories, a timeout and isolated Python imports. It provides no security sandbox. After review, from the repository root run

```sh
(cd experiments/replay && python3 -B -m coverage_cases.sol.check_work --execute-reviewed)
```

## Who did what

[roles.json](roles.json) records model, reasoning effort and the basis for the attribution. The new readers and implementers had explicit launch settings. Their IDs and settings are in [workers.jsonl](workers.jsonl) and [work.jsonl](work.jsonl). The driver coordinated the study, supplied the local exercise and controls, inspected the edits and derived the comparison. Graders and the separate technical reviewer used inherited settings. The role file applies to this round. The historical entry is an inference about the [earlier cohort and authors](../readings.jsonl). None of these settings is a backend receipt or a token meter.

## Readers

Use the [same research tasks, bounds and isolation](../README.md#reader-isolation-and-cost). Each new reader starts without conversation history. Match case, revision and method to a previous view digest before collecting answers. Reuse the original author's note or the list of filenames from that author's requests. Do not reuse any reader answers. Save a first answer, then send `CHALLENGE` from [study.py](../study.py) in the same session without further source access. All replies fit the 180-word cap. Authoring, challenge prompts, reasoning and answer tokens are outside the source budget.

- Keep interruptions in `session_note`. Eight readings resumed, including the fresh replacement `w31b` whose predecessor stopped before requesting the task. Two others were stopped after both files were saved. Five search, three note and two filename readings have an exception. No extra source allowance was granted. Eleven initial calls included a trailing period as an extra argument. The reader ignores it. Replay accepts those exact start forms and still checks every response digest.
- Mix all 12 responses per case and revision, sorting by the first ten uppercase hexadecimal digits of SHA-256 of the stripped UTF-8 text. Recompute those IDs from earlier texts without modifying their six-digit records. Give each judge the area, question, key, matching source and responses. Hide reader identity, method, trace and pass. Writing style or reference to an aid can still give clues.
- [scores.jsonl](scores.jsonl) gives one pair of votes for each response. Judges A and B saw writer and dtype, C and D saw sequence and alias. Counts at positions one and two sum A with C and B with D. These are two ways of scoring the same observations. The five bits are mechanism, action, verification, harm and false assurance. Primary credit requires the first two bits and neither of the last two. Assess verification separately. The [original judgments](../readings.jsonl) remain available.

## Implementers

The runner converts CRLF from Git checkouts to LF before checking the [registered digest](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20478473). It stages exactly those verified bytes for execution.

Use [exercise.build](exercise.py) with a fresh folder, one of `attached` or `migrated` and one of `locations` or `reason`. Each cell has two separate Sol sessions. Supply only that folder and ask the worker to read `task.txt` and the three Python files, implement the request, write `decision.txt`, keep tests in `test_report.py` and run `python3 -B -m unittest test_report`. No other sources, Git or network. No follow-up challenge or access to the hidden tests. Folder isolation relied on instructions. Two workers resumed in place before editing. This task has no source reader or comparable token log.

[work.jsonl](work.jsonl) saves changed files in full, the decision, input and edit digests and five execution results per worker. The original test runs separately. Worker tests include that original test. Four hidden checks exercise basic routing, redirect during capture, writer ownership after stopping and repeated redirection. The registration fixes the SHA-256 of the hidden file. The final two runs put the worker tests on an identical minimal setter with each of the original listeners. A test discriminates if its assertion fails with the old attachment and passes with the migrated one. Count errors and skips separately. These checks cover the stated interactions with sequential, successful writes.
