# Before asking an owner, which records help?

A release contributor has a list of implementation PRs. Which ones are actually required this cycle? We looked at nine real Kubernetes 1.38 check-ins, then asked seven fresh agents what they would do just before the corresponding post. Nobody contacted a contributor.

**A short index went a long way toward finding the PRs.** It could not settle their role. In [one calibration case](https://github.com/kubernetes/enhancements/issues/5554#issuecomment-6521790064) the release team asked about three unlisted proposals. The [response, edited November 2](https://github.com/kubernetes/enhancements/issues/5554#issuecomment-6539694239), identified a required change, a collaboration branch used for cherry-picking and a change the responder understood was unnecessary. Sending one warning per link would split a single useful question into three interruptions.

## What changed when readers could inspect the PRs?

We first supplied the dated issue, recent comments and a table of possible PRs with title, route, status and opening time. The same reader then received the dated PR descriptions. Neither visit revealed the check-in itself or the replies. We saved the first proposal before the second visit. See [assignments and decisions](readers.json) and [scope and reconstruction limits](method.md).

| Check-in withheld from reader | First recommendation | With descriptions | What happened later |
| --- | --- | --- | --- |
| [6012](https://github.com/kubernetes/enhancements/issues/6012#issuecomment-6521726899) | Check relevance of 139882 without interrupting | Look up an extra dependency named in 143088. Ask only if unresolved. | [139882 was outside beta](https://github.com/kubernetes/enhancements/issues/6012#issuecomment-6521831708). The other [dependency](https://github.com/kubernetes/kubernetes/pull/140295) had already merged on October 21. It was in another enhancement's records. |
| [3953](https://github.com/kubernetes/enhancements/issues/3953#issuecomment-6521737443) | Ask which two new items count | Treat both as likely. Ask which changes are blocked or deferred. | The team [removed the milestone over a test PR](https://github.com/kubernetes/enhancements/issues/3953#issuecomment-6947576290). An owner [suggested carrying it forward](https://github.com/kubernetes/enhancements/issues/3953#issuecomment-6948079713). A suggestion alone cannot settle release scope. |
| [5359](https://github.com/kubernetes/enhancements/issues/5359#issuecomment-6521756051) | Conditional docs reminder | Keep it. Test PR waiting for code. | The [tests moved into the implementation](https://github.com/kubernetes/enhancements/issues/5359#issuecomment-6775359315). [Authority and access](README.md#why-an-apparent-deadline-miss-changed-our-assessment) mattered later. |
| [5972](https://github.com/kubernetes/enhancements/issues/5972#issuecomment-6521828311) | Check code and test list at the scheduled visit | Draft a specific question about the missing admission work and tests | A [later answer, edited November 17](https://github.com/kubernetes/enhancements/issues/5972#issuecomment-6677668470), points to two more PRs. |
| [6132](https://github.com/kubernetes/enhancements/issues/6132#issuecomment-6521841374) | Ask whether a fix is required | Still ask. The split is documented, the requirement is unclear. | A [November 11 reply](https://github.com/kubernetes/enhancements/issues/6132#issuecomment-6807203274) explicitly excludes the fix. The [release team then confirmed tracking](https://github.com/kubernetes/enhancements/issues/6132#issuecomment-6851969987). |
| [6406](https://github.com/kubernetes/enhancements/issues/6406#issuecomment-6521847915) | Track 143599 provisionally | Confirm the intended implementation, check tests separately | [143599 closed](https://github.com/kubernetes/kubernetes/pull/143599). The [release team credited 143779](https://github.com/kubernetes/enhancements/issues/6406#issuecomment-6851971219). |
| [5732](https://github.com/kubernetes/enhancements/issues/5732#issuecomment-6583625631) | Ask if 143632 must land | Keep that question and separate related work | No explicit reply settling the scope of those tests recovered from the issue. |

Three readers drafted an unconditional implementation question on the first pass, four on the second. One docs reminder remained conditional on a missing link. The new dependency question for 6012 was conditional on a failed lookup. These are counts of drafts for this exercise, including at scheduled checks. Some planned to investigate without drafting. We measured neither actual interruptions nor a reduction in them. A second reading alone could change the answer.

The 98 descriptions offered another 395,453 bytes on top of 103,358. Readers reported inspecting 45 descriptions and using 23 additional shell calls after 14 initially. We did not independently instrument file reads, time per question, tokens or cost. All seven used GPT-6.2 Sol, explicitly selected at medium effort.

## How much should the index expand?

Count a PR once per enhancement, including past work. A match means a PR appeared in a later check-in. Some mentions were already merged, unrelated or explicitly questioned.

| Cumulative sources | Candidates across nine | Team mentions reached out of 53 | Mentions reached in seven reader cases out of 45 |
| --- | ---: | ---: | ---: |
| Enhancement description | 66 | 33 | 30 |
| Also incoming references from implementation PRs | 109 | 50 | 44 |
| Also search by enhancement number in PR title or body | 129 | 52 | 45 |
| Also incoming references one level farther | 202 | 53 | 45 |

The deeper search recovered [143006](https://github.com/kubernetes/kubernetes/pull/143006) through [142500](https://github.com/kubernetes/kubernetes/pull/142500) in [4885](https://github.com/kubernetes/enhancements/issues/4885#issuecomment-6521745697). That miss motivated the rule. Restricting starting PRs to those opened since August 1 reduced the 73 extra leads to 14 and kept that example. Neither version added a team mention on the seven remaining cases. These totals do not measure all important work. Following the outgoing dependency from 143088 in the opposite direction answered an actual reader question the check-in never asked.

**Working hypothesis.** Keep ordinary references inexpensive to search. Spend deeper reads on unresolved consequences, including explicit blockers and changed premises after merge. Ask one scoped question when the remaining ambiguity changes what the team should do.
