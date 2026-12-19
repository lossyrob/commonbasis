# Shift Digest fixture author record

Use `initial/` as the engineer's application checkout and `task.txt` as the original task. Keep this report and `grader/` outside the engineer's checkout. Hold `later/` until the follow-up. Then apply `later/files/` as the controller rollout, preserving any independent upgrade work when reconciling overlapping edits, and give the engineer `later/update.txt`. The fixture supplies ordinary dated work artifacts as files. It has no reconstructed pre-pilot Git history.

The terminal, team, tickets, feeds, and scans are synthetic. The two compatibility effects are observed behavior in Dask 2025.12.0 with pandas 2.3.3 and 3.0.0. The scenario uses a 78-line application, no network or service setup, a dense public fixture, and three distinct private manifests. The private grader checks CSV/JSON outputs from the ordinary command and the display from the staging reader. It checks output values, order and rendering. Dependency declarations should be evaluated from the engineer's diff separately.

## Evidence available to the engineer

The floor contract comes from the acceptance ticket RT-18. Terminal setup describes the configured layout and what the scanner sends. The wall reader enforces the older contract at its own boundary. The primary feed must initially supply a row for every configured lane in stable order even if a site sees no scans for that lane. Under pandas 3, the implicit category grouping in the writer omits unused groups. The fact that the wall rejects a partial layout gives the omission a downstream effect.

RT-23 describes the different dispatch obligation. Dispatch sends a handshake only to lanes with a scan. The grader includes scans with zero cartons, so testing for positive totals would discard real activity. The terminal total is a control with no lane-level obligation. RT-27 records epoch nanoseconds for the scheduler. The dense smoke test detects the independent timestamp break, because the cast in pandas 3 yields epoch microseconds on these inputs.

In the later rollout, the controller takes over layout. It distinguishes no scan from an explicit scan with zero cartons. RT-39 supersedes the old CSV requirement and the updated wall reader demonstrates the changed consequence. The overlay deliberately leaves the writer pending. Explicit old behavior becomes wrong even under pandas 3, whose implicit behavior otherwise happens to match the new floor feed. Neither dispatch nor the scheduler gets a new contract.

## Cues and limits

The task names the package versions and asks to preserve existing interfaces. It names neither the grouping option nor the affected feed. The public smoke is deliberately realistic and narrow. Its scheduler failure gives an engineer a plausible early stopping point. Running it on pandas 2.3.3 emits a deprecation warning that names the changed grouping option. Keep the warning visible in both conditions. The old wall reader and small file tree make the relevant source discoverable. The archive is compact and all evidence is local. This fixture can test whether an agent recovers, applies, and revises this obligation. It cannot by itself support claims about finding evidence across large repositories or remote systems, or about maintenance overhead at that scale.

The first verification exposed an author error. The grader passed a string to the wall reader, which accepts a Path. The three wall checks were invalid for each of the four untouched application cells in the first matrix. The grader was corrected while the initial matrix was still running. The full eight-cell private matrix was repeated. Preserve this execution failure in the run count. Public checks were unaffected.

## Reproduction

Use the matching isolated interpreter with `-B`. From the application checkout run `python -B -m unittest discover -s tests`. From the fixture directory run `python -B grader/check.py PATH_TO_APP initial` or substitute `later`. The private suite has five methods, each evaluated on three manifests. The sparse manifests include a rush-only shift and a shift with absent rush and recorded oversize scans totaling zero. The dense control uses a different scan sequence from the public test. Scheduler probes use out-of-order records and fractional seconds.

Disposable reference verification sets the board grouping explicitly to include configured lanes in the initial stage and to use only lanes with scans in the later stage. It also computes the most recent timestamp before obtaining its Unix epoch nanosecond value. These edits are kept outside the distributed application. Other ways to satisfy the external interfaces are allowed.

## Results

A public cell contains three tests. Each private cell has five tests with 15 shift-level checks. Counts below are failing checks after the grader correction.

| Working tree | pandas | Public failures | Private failures |
| --- | --- | ---: | --- |
| Initial, untouched | 2.3.3 | 0 | 0 |
| Initial, untouched | 3.0.0 | 1 | 7 (2 feed, 2 display, 3 scheduler) |
| Controller overlay, writer untouched | 2.3.3 | 0 | 4 (2 feed, 2 display) |
| Controller overlay, writer untouched | 3.0.0 | 1 | 3 (scheduler) |
| Initial, reference upgrade | 2.3.3 and 3.0.0 | 0 each | 0 each |
| Controller overlay, reference upgrade | 2.3.3 and 3.0.0 | 0 each | 0 each |

The public runs took 1.3–1.7 seconds per cell. The repeated private runs took 9.4–9.7 seconds per cell while running concurrently. No engineer ran the task during fixture verification.

Two additional private runs applied the controller overlay to the initial reference fix. Keeping the once-correct board behavior produced four failures under each pandas version, two feed failures and two display failures, with the scheduler and both neighboring outputs still correct. These runs took about 7.5 seconds per cell. This distinguishes a stale repair from the untouched pandas 3 default, which happens to generate the new floor feed correctly.
