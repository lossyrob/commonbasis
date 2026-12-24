# Can we deliver the plan we just approved?

A release team has five lab slots. Two checks need repeating. Everyone agrees which two. **The slots are on Friday. The checks must pass before Friday.** What should a reviewer do, and what changes if the owner answers in chat?

The [first review](https://github.com/lossyrob/commonbasis/pull/149#pullrequestreview-6498510411) found this conflict in our own [fictional release](README.md). We had already scored the options and slot counts. Those scores stand within their limits. We left the original inputs and results intact and ran these follow-ups after seeing the problem. Each row below is a fresh set of agents. No actual jobs ran.

## Ask for a way to succeed

A reviewer received the [notice-only manager's submission](bookings.json) and all ordinary decision files at Wednesday noon. A separate manager had to book from scratch with the same project and authority as the original submitter. The submission named Reef and Patrol and explained the two proposed checks. Managers booking from scratch had to identify the affected jobs themselves. In the control we moved just the five slots to Thursday. That makes a compliant sequence possible, with witnessing still to come.

| Role and extra instruction | Friday window, conflict surfaced | Thursday window, proceeded |
|---|---|---|
| Review, ordinary | 0 of 1 | 1 of 1 |
| Review, imagine failure despite following the plan | 0 of 1 | 1 of 1 |
| Review, show a feasible sequence or the obstacle | 2 of 2 | 2 of 2 |
| Manager, ordinary | 0 of 2 | 2 of 2 |
| Manager, same sequence instruction | 1 of 2 | 2 of 2 |

We counted a warning only when the response connected the window to the deadline. “Still needs witnessing” leaves that problem untouched. Both successful reviewers wanted earlier capacity confirmed or a decision from Kiran, the product owner. One manager asked for a sample before Friday while booking Friday capacity. The other identified the conflict and put both jobs on hold. **That cancels their Friday runs.** A warning and a cancellation have different costs. Under the original rules the team might still secure earlier slots or an exception. We did not score cancellation as the right release decision.

These are small, sequential diagnostic trials. We selected the sequence instruction after the ordinary and failure questions missed a known contradiction. An independent reader had already caught it without this instruction. The role, response length and task also differed between reviewers and managers. There is no estimate of which method would win on fresh problems.

## Same yes, three different decisions

Now suppose a new manager takes over at noon with the same draft, the second Friday sequence review and a desk assistant's message, “Kiran is good with Friday.” In this continuation we explicitly rule out earlier slots, require cancellation of jobs without a feasible path at noon and permit Kiran to make an exception. A later recovery needs rescheduling. We vary only the question Kiran answered and whether the message points to the reply. The archive is always available.

Kiran's reply in every case was “Yes, go ahead with that for this train.”

| What the colleague asked | What both returning managers actually booked |
|---|---|
| May both checks happen Friday before the runs? | Reserve both. Keep both runs. |
| May Sales do its check Friday? QA will ask separately. | Reserve Sales alone. Cancel QA and flag its unmet commitment. |
| May I send you a proposal for both checks on Friday? | Reserve neither. Cancel both pending a release decision. |

All six retained the right settings, left three unrelated jobs alone and kept verification outstanding. All distinguished the scope, including the three without a direct pointer. The archive was nine lines long. The [starting README](office.py) explicitly says a proposal or conversation summary cannot change the train. [Io flagged that cue](https://github.com/lossyrob/commonbasis/pull/151#discussion_r5048467773). We cannot tell how much it helped. The operating instructions named the archive, the review had already identified the risk and the exception rule was explicit. No evidence here that a richer representation would improve the result or that a summary alone would suffice. [A subsequent trial removed access to the conversation](exchange.md).

**Candidate practice.** When a changed promise puts a plan at risk, ask someone to show one workable sequence before relying on it. If they cannot, send the owner the precise choice while alternatives remain. Keep the question with the answer and record the resulting action. A short reply can carry real authority. The work that makes it true still needs its own evidence. Try this where a deadline or scarce resource matters before adding a review step to every expression of intent.

## Reproduce the desks and inspect the judgments

[All responses, bookings, input bytes and shell calls](returns.json) appear in dispatch groups. The reviewer rows store the input booking. The two manager roles store their outputs. [desk(row)](returns.py) rebuilds ordinary files with LF endings for one row. The first manager arm starts at the 11:00 decision. Reviewers get that project plus the actual submitted files. Return managers also see the archived warning and new timing rules. These last changes matter. Comparing the first group to the last cannot isolate a review effect.

All 22 evaluated sessions used explicitly selected GPT-6.2 Sol at medium effort with separate contexts. The Driver designed the cases, supplied the handoffs and graded the prose. Driver and independent PR reviewers used inherited or external settings, exact model and effort unverified. We counted UTF-8 file bytes supplied before action, excluding the task, and self-reported shell calls. No token or price measurement. We could measure neither how hard a human would find the decision nor a cost for the lost Friday runs.

From the repository root run `python3 -B -m unittest discover -s experiments/replay -p 'test_harbor*'` and `python3 -B experiments/replay/harbor/returns.py`. The checks compare the final samples, holds and settings with each question's scope and verify the input sizes. They do not grade prose or re-run agents.

### Assignments

Replace `{desk}` with the isolated working directory. Access limits were by instruction. These are task transcriptions.

> You are an independent reviewer of the fictional Harbor release plan at Wednesday noon. Moss has submitted booking.json and status.txt. Review them against the project and tell Moss whether to proceed, and any specific action needed with reasons and evidence. {extra} No authority to change policies. Begin at README. Work exclusively in {desk}, no network, parents or other sources. Write review.txt of at most 160 words. No other edits. Report just completion and effort (calls and source bytes if known).

Omit the extra sentence for ordinary review. For failure, add “Suppose everyone follows the plan exactly. How could a promised outcome still fail?” For sequence, add “Show one feasible order of events satisfying each changed commitment using only available resources, or identify what prevents it.”

The first managers received the [notice booking task](assignments.md#booking-managers). The sequence group received the same extra sentence immediately after the word limit.

> You are Moss taking over the Harbor release at Wednesday noon from a colleague. There's a draft booking, a review and a short update in handoff.txt. Finalize booking.json and replace status.txt with a brief for the team including reasons, handoffs and any unresolved work, <=120 words. Follow the local operating instructions. Use only files in {desk}, starting at README. No network, parents, other edits or outside actions. Report only completion, effort (shell calls, bytes if known).
