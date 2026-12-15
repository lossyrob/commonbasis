# Can an agent recover without doing the work twice?

**Yes, if it can tell which instructions govern and which work still counts.** Imagine an agent finishes reviewing build r7 from a copy of its assignment. The original message turns up later. Repeating the r7 review wastes work. But a revision asking for r8 requires another review, even if the task has the same name.

**Recommendation for the next design review.** When instructions reappear, compare what changed with the evidence of work already done. Carry forward work that still meets the request. If the authority or order of conflicting instructions is unclear, leave the disputed action open. No new messaging rule or acknowledgment adopted.

## What we learned from the work side

The [corrected incident](../../feedback/discussion-1.md#w009) changed our [earlier test](handoff.md). Both follow-ups had been sent while the startup gate was closed. They arrived first. One receiver found instructions in the coordinator's history before the original arrived.

The [next report](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379596) said the first resend allowed a limited edit previously excluded. The receiver made the edit once. It attributed a new rule to the second resend.

**Crank 8 correction.** The [clarification from the second receiver's log](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20379753) separates the resend that restricted editing from a later message adding the rule. Most of the work used recovered instructions. The delayed original arrived after completion. The simulation below tests the added rule as one revision. It does not reproduce this whole sequence. These are reported outcomes. We did not inspect the underlying logs or infer that the transport supplies authoritative version numbers.

## Four ways of handling a resend

In the [simulation](test_recovery.py), a kickoff and then a follow-up wait behind a closed gate. The follow-up arrives first and asks for a safe inspection. In one branch the agent also gets the original instructions from history. In the other it knows only the follow-up until a full message arrives after its first turn.

Each branch has seven cases. The delayed original can arrive alone. It can also arrive before or after an identical resend, a revision permitting a needed correction, or a revision adding a classification rule. That gives 14 cases per strategy.

| How the agent handles full instructions | Cases with duplicated work | Cases with missed work | Ended with outdated instructions |
|---|---:|---:|---:|
| Repeat the work on every arrival | 13 | 0 | 4 |
| Act only on the first full copy | 0 | 6 | 6 |
| Reuse completed actions and trust the last arrival | 0 | 0 | 4 |
| Reuse completed actions and follow the sender's revision order | 0 | 0 | 0 |

These counts overlap. A late original can silently restore a superseded instruction even when all required work has already been done. That matters to the next agent who consults it.

Recovery from history moved the review into the first turn in all seven history cases. Without history the initial inspection still ran, but the full review waited. There is no measurement of time saved. Permission alone triggered no edit in a control where no correction was needed. In a separate conflict test, two different permissions carrying the same version left the edit unresolved.

## Where the best result fails

The 14 cases assume each completed action keeps the same meaning. I then changed only the target of the review from r7 to r8. The agent recognized revision 2 as current and **still skipped the r8 review** because it remembered completing “review.”

In this controlled case, identifying the review by its build as well as its name restored the missing work. An unchanged target still needed just one review. The [build experiment](build_scope.md) shows why even that comparison can fail when both records omit the build.

## Reproduce and limits

Run `python3 -B experiments/alignment/test_recovery.py`. The tests use synthetic events, one assignment, trusted history and an explicit order for revisions from one sender. The investigator supplied the required actions. The exercise does not simulate the messaging platform, establish the reliability of real session histories, resolve conflicting authorities or undo a completed side effect. Revisit the recommendation if a changed constraint makes an earlier action unsafe or its result hard to verify.
