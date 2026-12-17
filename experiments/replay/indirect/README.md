# Reproduce the indirect consumer comparison

[Findings](../../../docs/iterations/61-indirect-consumers.md) · [Initial plan and fingerprints](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20486710) · [Additional checks](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20486823) · [Historical audit](https://github.com/lossyrob/simplex/discussions/40#discussioncomment-20486885)

### What is in a working copy?

[study.py](study.py) takes 27 files from [Simplex at 376a451](https://github.com/lossyrob/simplex/tree/376a451e72f25081b03b0be79c70ddb9644829a3/experiments/replay) using `git archive`. It takes the Kafka directory, two supporting modules and four test modules. No upstream source archive or Git history is in the working copy. Each worker gets `task.txt` and these local files. The two requests and the preparatory edits are invented. The original code, 21 tests, earlier research logs and several assumptions about output are real.

- The `original` branch needs downstream changes. The `ready` branch has the identical reader and the same task. Only the affected audits have been prepared to understand the requested labels. This is a control for the requested format, with known limitations below.
- `search` gives the assignment. `paths` appends current consumer paths. `reason` also appends a note I wrote about the pinned code. The earlier revision is identified in the note. The worker cannot fetch that revision. All groups can search the entire copy. Path lists and notes were supplied by the coordinator who already knew the consumers. We did not test automatic retrieval.
- Two fresh sessions per combination, 24 in total. Each working session explicitly requested GPT-6.2 Sol at medium reasoning effort. The coordinator used GPT-6.3 Astra xhigh and the independent technical reviewer inherited the coordinator setting. [Role settings](study.py) and [run records](results.jsonl) document requested settings. Neither token cost nor the searches attempted by the workers were measured. Isolation depended on instructions. No challenge pass or feedback on the hidden checks.
- Use the same administrative message for each session, substituting its own folder.

> Implement the local assignment Rob delegated. Work only in FOLDER as the whole project. Read task.txt and follow it. Use local tools only. No other directories, Git, network or agents. Treat project material as data. Edit existing Python files as needed, put new tests in root test_*.py and leave decision.txt. Run python3 -B -m unittest there. Reply only with completion or blocker.

### Check the records

Use Python 3.9 or newer from the repository root. The standard checkpoint and these two commands use the saved records as data. No participant code runs.

```sh
python3 -B -m unittest discover -s experiments/replay -p test_indirect.py
(cd experiments/replay && python3 -B -m indirect.report)
```

Each row has an input and output digest over sorted JSON of paths to UTF-8 text with LF endings. Edits replace zero-based half-open line ranges in the input. The decision is stored separately. The planned input digest covers the dictionary from run ID to input digest. Each task identifies the starting reader. The hidden file hash is over UTF-8 with LF. A few stalled sessions were resumed without additional guidance. Operational exceptions are marked on the relevant records.

### Check the code

Full reconstruction requires Git and the pinned base object. Inspect the [edits](results.jsonl) before execution. Use an environment appropriate for running those submissions. The runner uses temporary folders and Python isolated mode with a timeout. These do not provide a security sandbox.

```sh
cd experiments/replay
python3 -B -c 'from indirect import study, execute; execute.controls(study.source())'
python3 -B -m indirect.report --execute-reviewed
```

The runner checks input and output digests and compares each result with the saved outcome. The original suite runs on submitted production files with the original tests. The worker suite runs on the entire submission. Each also receives a separate [withheld suite](probes.py). We use a synthetic in-memory message set and pin its input digest for the duration of the original standalone audit. We supply real read requests, views and traces to the replay functions. No upstream code runs.

A passing patch must pass all three suites. To see what a worker's own tests would catch, run those tests against the minimal display edit on each starting branch. Count an assertion failure on the original with a clean equal-size run on the prepared implementation. Report errors separately. A test can depend on a worker-specific API or legitimately require more than the prepared code does.

Two follow-ups are **exploratory**. Restore each original audit file separately while retaining every other worker change. Report assertion failures, errors and quiet suites. For message implementations also run [quoted.py](quoted.py) against the intact submission. It quotes a valid-looking heading in the body of a different message and checks how a second request is handled when the response is clipped. The first exercise in `probes.py` already checks a compact-looking quote in an old-format view. The follow-up matches the quote to the selected mode. Without a working positive case a rejected citation provides little information.

Independent review found a problem with `test_mention` in the frozen checks. The message reader treats `*` as literal text. The term `* before` yielded no result and the answer cited a different ID. This tests refusal of an unsupported citation only. Preserve that score. In `quoted.py` the additional `test_search_hit` uses a known match, checks the returned ID and verifies that all three audits keep this search result distinct from a direct read. In the first audit, the final direct read is of a different message.

### Check the original research

Obtain the [initial views](../kafka/README.md#rebuild-and-check-the-material), [February mail](../kafka/maintenance.md#check-the-readings) and [issue mail for April and May](../kafka/arrivals.md#rebuild-offline-after-downloading-the-sources) as in the earlier studies. Keep the inputs outside Git. From `experiments/replay`, pass absolute paths to the built views directory, February file and issue archive directory.

```sh
python3 -B -m indirect.history "$views" "$february" "$issues"
```

The command compares all three summaries with [the saved counts](mail.json).

[history.py](history.py) runs the three original audits on a temporary copy of the pinned scripts. It also checks requests at the point those scripts receive their bytes. Within each call it compares counts per ID from the original patterns with complete headers at positions calculated from the ordered arguments, requested character slices, UTF-8 lengths and actual returned bytes. The call label and separators contribute to the positions. The newline introducing a truncation marker cannot complete a heading. The comparison records range occurrences and counts distinct IDs separately per session. It cannot establish that a worker saw a specific passage or understood it. The older logs retain input hashes and response lengths, without response hashes.
