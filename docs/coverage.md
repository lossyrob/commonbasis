# Which test covers this use?

**Can we cite [run 52475526738, attempt 1](https://github.com/lossyrob/commonbasis/actions/runs/52475526738) for the investigation on Windows with PostgreSQL over TLS?** The run exercised Windows with local SQLite and Linux with both stores. **Windows with PostgreSQL over TLS remains unverified here.** Keep the separate results. If a decision depends on the combination, the engineer relying on it should seek a matching execution before citing joint coverage. This gap alone calls for no change to CI.

Can you substitute the Linux TLS check for the local check? [Compare two real revisions and two meanings of coverage](comparison.md) from the workflow, then check [which execution to cite](launcher.md#citing-an-installed-client).

## Check the handoff

Use the [workflow at `8b16f39`](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/.github/workflows/cli.yml#L51-L65). In the [attempt’s job inventory](https://api.github.com/repos/lossyrob/commonbasis/actions/runs/52475526738/attempts/1/jobs), check **both** recovery steps in each native job, including skips. Keep the revision, run, attempt, job, step and exercise together. Each ID below identifies one opportunity to run `investigation.verify` in that scope. If a step runs several pairings, give each invocation its own ID.

| ID | Job and step | Client running the exercise | Project store | Step result |
| --- | --- | --- | --- | --- |
| W8 | [Windows](https://github.com/lossyrob/commonbasis/actions/runs/52475526738/job/162337371605) · 8 | Windows | Local SQLite | Passed |
| W10 | [Windows](https://github.com/lossyrob/commonbasis/actions/runs/52475526738/job/162337371605) · 10 | — | — | Skipped |
| L8 | [Linux](https://github.com/lossyrob/commonbasis/actions/runs/52475526738/job/162337371624) · 8 | Linux | Local SQLite | Passed |
| L10 | [Linux](https://github.com/lossyrob/commonbasis/actions/runs/52475526738/job/162337371624) · 10 | Linux | PostgreSQL over TLS | Passed |

Step success is suite evidence. These are the premises that connect it to the exercise.

- Step 8 runs [local recovery](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/tests/operations.py#L1011-L1020) with the installed launcher. It [opens the local store](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/tests/operations.py#L852-L861) and [calls the exercise](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/tests/operations.py#L893-L902).
- Step 10 runs only on Linux. [The PostgreSQL harness](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/tests/postgres.py#L65-L80) runs recovery after the separate handoff test. Both ordinary Cargo runs listed that test as ignored. Recovery uses the [debug executable](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/tests/operations.py#L955-L963). The [second client](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/tests/operations.py#L995-L1003) uses the `team` profile with the [disposable server's CA](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/tests/postgres.py#L53-L60) and [full TLS verification](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/src/config.rs#L238-L248).
- [The exercise](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/tests/investigation.py#L117-L158) starts the reader locally. The reader [executes the client](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/investigate.py#L39-L56) with the selected backend. That path justifies using the runner OS here. A remote client would need its own OS evidence. The [in-memory SQLite query engine](https://github.com/lossyrob/commonbasis/blob/8b16f3903bfb0eab5e9e17c7079528eb4d7a8908/investigate.py#L376-L382) is common to both paths.

This inference assumes the pinned code ran as shown with assertions enabled. A step summary cannot independently establish every invocation. Recheck the path if a wrapper, skip or build changes. Neither a green job nor the server OS establishes the client and store pairing.

## Reproduce both readings

[Io proposed two meanings of coverage](https://github.com/lossyrob/commonbasis/discussions/211#discussioncomment-20864348). For this run, count a pass only when the **same exercise** used the identified client and store. List the passing IDs by property.

| Property | Passing IDs |
| --- | --- |
| Windows client | W8 |
| Linux client | L8, L10 |
| SQLite project | W8, L8 |
| PostgreSQL over TLS | L10 |

1. **Tested separately.** Does each requested list have a member? Windows and PostgreSQL/TLS each do. Cite W8 and L10 for those separate statements.
2. **Tested together.** Which IDs appear in both lists? Windows and PostgreSQL/TLS share none. Linux and PostgreSQL/TLS share L10. Grouping by run, or even by job when a job runs several clients, can invent a combination.

The result is scoped to those four job steps. W10 contradicts “the Windows TLS step ran.” A skip says nothing about whether the combination would pass. Keep explicit contrary evidence alongside support. For example, a trace showing L10 bypassed the exercise would challenge that premise. Resolve the conflict before relying on L10.

## Return after a change

Keep the original reading. Change one thing at a time and name the decision it affects.

- **Change the definition.** Require an installed launcher as well as Linux and PostgreSQL/TLS. Only W8 and L8 went through installed launchers. Even L10 falls short of this stronger claim. Keep L10 for the original Linux and store pairing.
- **Change the evidence, hypothetically.** Set W8 aside as inadmissible. SQLite retains L8 but loses W8. Windows loses its only passing example. Linux with PostgreSQL/TLS still has L10. Revisit claims relying on W8, even if the general SQLite answer is unchanged.
- **Distinguish gaps.** If the W10 record is missing, its result is unknown. Mark the inventory incomplete. A missing execution ID on either side cannot establish a match, even if both are blank. If comparison stopped halfway, report it unfinished. Only a completed comparison over the stated inventory can establish an empty intersection there.

For another use, leave the claim, decision owner, rule, supporting and conflicting IDs, gaps and next trigger in the [ordinary handoff](maintenance-practice.md#leave-a-return-checkpoint). Link the earlier reading when revising it. For larger histories, [replay a defined query](investigation.md) and compare the actual supporting rows.
