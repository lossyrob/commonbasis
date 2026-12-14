# Can a reply hide a lost assignment?

**Yes, in the trial.** Imagine telling an agent to verify a release and later asking it for an update. “I got your message” can refer to the update request alone. An empty outgoing queue and a reply looked identical in six of seven examples, including both lost and completed work.

**What I would do.** Before sending more work, look for evidence about the original assignment at its intended destination. A result that demonstrably uses those instructions may be enough. If only the later message is visible, leave the cause open. Check who owns the job before resending so two people don't start the same work. This trial asks for no new acknowledgments or operator decision.

## What happened in the reported incident

**Crank 7 follow-up.** The [recovery experiment](recovery.md) tests both messages queued before startup, instructions recovered from another source and two kinds of revised resend. It also shows how an agent can follow the right revision and still reuse the wrong work.

**Updated at Crank 6.** The [work-side account based on both receivers' logs](../../feedback/discussion-1.md#w009) reports late delivery and reversed order. Both follow-ups were sent **before** the gate opened and arrived before their kickoffs. Both receivers noticed. One recovered the instructions from the sender's history and finished before the original arrived. The seven simulations below still describe their constructed cases. None reproduces that sequence. In particular, the sender's delivery record alone cannot establish when the receiver learned what to do.

### Earlier interpretation, superseded

Two sessions awaited an operator decision. Their kickoffs were queued before the startup gate opened. The follow-up was sent after it opened.

- One receiver **reported** getting only the follow-up. That supports investigating delivery. The receiver did not report ignoring instructions.
- The other loss was **inferred** from matching conditions. Both kickoffs were resent immediately. Whether the second receiver would have noticed a problem is **unobserved**.

The [first correction](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20376565) was the source for this interpretation. The later report of confirmed arrival changed the diagnosis for both receivers.

## How the examples differ

The [test](test_handoff.py) queues the original instruction for A while the gate is closed. Every case sends the follow-up to A after release and models A answering it. A second run of each case adds a successful resend with its own identity. This table concerns only the first attempt.

| What changed | Original instruction | Evidence of use by the cutoff | Next check or action |
|---|---|---|---|
| Dispatched too early | Dropped at closed endpoint | None | Check delivery and recover the assignment |
| Still queued | Pending | None | Check the queue before duplicating work |
| Received but unused | A received it | Run closed without using it | Investigate why A skipped it |
| Work in progress | A received it | Run still open | Allow time or check progress |
| Wrong destination | B received it | B used it, A still owns it | Reconcile ownership and avoid duplicate work |
| Authorized reassignment | B received it | B used it, B now owns it | Follow B's result |
| Complete control | A received it | A used it | No delivery repair |

Only the queued case left anything pending. In every case A could answer the resend. The new answer resolves nothing about the original attempt.

## What we need to distinguish

For one identifiable attempt at a stated cutoff, three facts distinguished all seven cases. Testing all eight subsets showed why each mattered.

- **Who was responsible?** Without an authoritative assignment, B acting on the message fits both a mistake and a legitimate transfer.
- **Did it arrive, and where?** A closed run without work fits both loss and receipt without use. A missing log entry alone cannot establish a drop.
- **What did the recipient do with it?** Arrival at A fits an unused instruction, ongoing work and completed use. A lack of recorded activity needs a known observation window and reliable coverage before it can count against the receiver.

This is a minimum among those three candidate fields for the whole table. A specific decision can need less. If records conflict or several histories fit, keep the alternatives visible. Evidence that an agent used instructions says nothing by itself about the quality of its result.

## Reproduce

Run `python3 -B experiments/alignment/test_handoff.py`. The test uses [the README router and its destination lookup](replay.py), extending the [earlier destination experiment](mechanisms/README.md#apply-that-explanation-elsewhere). Assignment to a closed endpoint consumes the receipt with no matching receiver. The synthetic harness supplies gate behavior, owner, receiver activity, replies and the cutoff. It exercises a possible explanation, without sending real messages or reproducing the work-side transport. Other explanations, including delay, incomplete logs and a mistaken receiver report, remain possible.
