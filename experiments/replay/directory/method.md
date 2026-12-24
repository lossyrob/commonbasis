# What traveled from February to July

This is a retrospective local exercise. We chose the case after seeing the later disagreement. We gave the working agents time-limited materials. A date on these assignments describes what a reader could consult. It supplies no evidence of when a real person read it.

## Assignments and exposure

Six fresh agents ran with explicit gpt-6.2-sol, medium effort. The Driver and the independent verifier used session defaults, exact effort unknown. No subject could consult other sessions, upstream or the live project. [The archive](sources.json) contains version IDs, role templates, the dated thread inventory, original recommendations, extra handoff content and rerun. Placeholders stand for the desk and appointment. The proposal introduction is a dated pointer to issue 1491 and the tree, avoiding later body edits. The collection is selective. Both February desks missed a separate January 24 review asking for documentation and tests. July includes that review and the subsequent discussion. Public text retrieved later may have edits.

| Agent | Available in addition to the trees and task | Observed effort |
| --- | --- | --- |
| iris, Feb 5 at 19 UTC | Issue, proposal and five comments | 7 calls, 5,413 bytes of task and thread plus code excerpts. Left a 1,355-byte check and 2,180-byte recommendation |
| poppy, Feb 6 at 19 UTC | Now six comments, including the meeting summary | 8 calls including two probes, 6,279 bytes plus code excerpts. Left 1,925 bytes |
| amber, Feb 6 at 20 UTC | iris's review and check plus the Feb 6 discussion | 9 CommonBasis commands, 26,658 stdout bytes. Published only to disposable local revision 1 |
| rust, July 21 | Ordinary record including iris's review, check and updated discussion | 16 calls, 18 shell invocations. Reported 41 selected tests passed |
| teal, July 21 | Ordinary record plus fresh output of the earlier check | 15 calls. Reported 26 selected passes. Injected delay does not estimate an actual backend |
| amber, July 21 | Ordinary record plus CLI access to the Feb 6 handoff | 17 calls including two CLI reads with 5,666 output bytes. Reported 33,506 partial input bytes |

The two amber sessions were independent. Everyone returning July 21 at 15 UTC had all three trees. The handoff in the archive retains the reading and evidence paths without a local database or repeated source excerpts. Effort counts are partial agent reports. No token or billing measurements. The July amber implementer reported 11 focused passes, then 93 passes and 16 failures related to macOS Trash permissions in the manager suite. After another async change, 81 passed with 28 delete and Trash cases excluded. No claim of a full green suite or equivalent test selection. The comparison below uses the same checks for all three.

## How to check

The repository tests inspect the saved observations only. For the optional replay, inspect the public commits listed in [sources.json](sources.json) and use separate, clean source exports under the indicated names. Tree hashes cover each file in sorted path order, updating SHA-256 with the UTF-8 relative POSIX path, a zero byte and the raw SHA-256 of its bytes. Omit the archive root. Use the original file bytes. Run [calls.py](calls.py) in that parent directory to compare with [calls.json](calls.json). It binds the arguments syntactically. A successful bind alone says nothing about runtime compatibility.

The manager comparison imports those sources. Use isolated disposable copies, Python 3.12 (here 3.12.13 on macOS), the [recorded dependencies](environment.txt), a temporary home and JUPYTER_PLATFORM_DIRS=1. The fixture needs a filesystem supporting FIFO creation. No running service is needed. Create an empty scratch directory alongside the source trees. From each tree the earlier check runs via `python -B -s -c 'exec(open("/path/to/february.py").read())'`. The independent verifier separately inspected 32 calls and passed old metadata through validation and serialization with the newer code. This informed a common observer with a wider fixture.

Run `python -I -B observe_counts.py /absolute/path/to/tree` from this folder in a separate process per tree. Compare the parsed result with its key in [checks.json](checks.json). For each local proposal use a fresh copy of revised. In [repairs.json](repairs.json) concatenate the diff lines across the agent's patch entries, apply using `git apply --unidiff-zero` at the root of the copy outside any other repository and check each file's before and after SHA-256. Inspect patches before running them.

Each manager gets five reads per configuration. The base and January proposals have one configuration. July and each repair have two. This gives 10 + 10 + 20 + 60 observations. A Python audit hook counts directory listings under the fixture. For one metadata case per manager and setting the observer also removes the new field before passing a copy through validation and serialization. A missing key is recorded as "absent", JSON null as null. This exercises a handler method locally, without HTTP, a deployed extension, a real remote filesystem or independent release validation.
