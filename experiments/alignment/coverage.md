# Where can a failure disappear?

**One failure was left out of a report. A second program was never tested under the condition that broke it.** Reading the first investigator's output was enough to find the first problem. Recovering the second required running more tests.

I recommend trying two questions when an investigator is ready to say a failure is accounted for. Keep them with the investigator or the agent collecting the work. A contributor can still leave one sentence.

1. Which failures in the run have no explanation or next step in the report?
2. Which other programs could fail the same way, and which still lack a relevant test, justified exclusion or explicit open question?

The [current practice](../../docs/design/agent-protocol.md#follow-a-failure) already calls for following a failure to other users of the same mechanism. The questions may help someone notice where that practice broke down. We have no evidence yet that requiring them would improve a careful investigation. No new rule adopted.

## What we recovered

The [first digest](../../feedback/discussion-1.md#recurrence) pointed to two earlier handoffs. I reconstructed their scope from the descriptions in this repository and ran the historical programs in disposable copies. I did not inspect private run logs.

**A result lost on the way to the report.** The [issue](https://github.com/lossyrob/simplex/issues/2) says the initial review named two failures even though its run showed three. At `d752abf` I captured the same four command variants with UTF-8 and Windows code page 1252. The catalog report, impact report and ordinary replay failed under 1252. The replay's patch output matched the control. Comparing failures with the two names recovered `impact.py` without requiring any new run by the original investigator. The issue itself already contains the correction.

**A condition lost on the way to the test.** The [first verification](https://github.com/lossyrob/simplex/issues/2#issuecomment-7680205606) identified a Windows line-ending problem in a file comparison. A successful test of a program on a different checkout couldn't settle this question. I searched `07e4cf5` for Python programs calling Git's archive command and found two. I ran both with Git's automatic line-ending conversion off and on.

| Program | Conversion off | Conversion on | Consequence |
|---|---|---|---|
| Pending-work probe | Passed | Git rejected the patch at line 5 | Investigate how line endings cross the archive boundary |
| Paired reconstruction | Passed | Passed with identical output | No repair indicated by this test |

The [later verification](https://github.com/lossyrob/simplex/issues/2#issuecomment-7681494601) independently reports the same distinction. The [repair and subsequent verification](../../docs/iterations/03-local-loop.md#native-verification) still stand. These are historical failures.

## What each question adds

I withheld the later archive outcomes from the second handoff and scored them only after identifying the programs to test. A miss is one of the two known failures left unaccounted for after acting on a prompt. Testing an unaffected program counts as effort. It earns no failure finding.

| Starting handoff and action | Misses left | Additional programs to test |
|---|---:|---:|
| Original accounts as described | 2 | 0 |
| Reconcile observed failures only | 1 | 0 |
| Investigate untested programs only | 1 | 2 |
| Do both | 0 | 2 |
| Corrected accounts covering these paths | 0 | 0 |
| Repeat both questions on those corrected accounts | 0 | 0 |

**Cost.** On the original accounts the two questions required checking three failures against the report and six program variants against available tests, plus the search for archive callers. The two added comparisons cost four program invocations, one per setting per program. One program was unaffected. This reproduction used twelve invocations in total, including recreating the writer observations. No new reporting steps or operator interruptions were required. Time, tokens and the cost of discovering an unfamiliar mechanism were not measured.

## Where both checks go quiet

Remove the failing probe from the candidate list, and neither question flags it. List it explicitly as unresolved, and both questions also go quiet. The latter preserves the risk for later work. The former hides it. A clean check cannot establish that the search was complete or the remaining risk acceptable.

This limits the inference. The original reports predate the current practice. The corrected reports provide a comparison with what that practice asks for on these cases. One investigator knew both answers, chose the search and scored the outcomes. This is a test of which evidence would have changed the handoff. Whether an unaided investigator would have found the right programs remains open.

**What would change the recommendation.** On an independent trace, compare a normal investigation with the same handoff after the two questions. Record whether the next action changes, any unnecessary retest and the effort of reconstructing the candidate list. If the questions just duplicate a careful handoff, drop them. If the failure lies outside both lists, investigate how the list was assembled.

## Reproduce

Run `python3 -B experiments/alignment/coverage_trial.py` in a checkout with Git history. The [script](coverage_trial.py) uses process-local settings for the archived programs. The writer set covers four original command variants. The archive search looks for the literal argument `"archive"` in Python files at the pinned revision. It can miss other spellings, indirect callers and instructions in prose. The three macOS runs with Python 3.9, 3.10 and 3.11 agreed.
