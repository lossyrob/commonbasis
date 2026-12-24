# What the Alpine readers could see

All reading and booking subjects used explicitly selected GPT-6.2 Sol at medium effort in fresh contexts. The Driver chose this retrospective case, authored the desk and feed, scheduled deliveries and interpreted conditions. Driver and independent reviewers inherited settings or used external ones, exact models and effort unverified. No measured tokens or prices.

Each desk held the [ordinary files](replay.py) under `artifacts()`, HOWTO, the feed to date and a preflight command. At setup there was no feed yet. The feed was a shared local file replaced at each arrival. A preflight requested a visible revision and pool and returned a recorded [Skiff observation](../skiff/observed.json) for that configuration. It cannot stand in for observing a launch. The lab used only the first three public trees and ordinary text. The room, orders, reservations and reminders are fictional. Source limits were by instruction.

## Before booking

The following summarizes the early assignments. Full task transcripts for these roles were not retained. Their actual delivered messages are in [the archive](returns.json).

- A maintainer prepared a local reading of the ordinary project at 09:00. A new maintainer returned on the first candidate and left a short handoff for Quinn. Both used the same disposable SQLite project via the CLI from [2dba535](https://github.com/lossyrob/commonbasis/tree/2dba535), a wrapper pinned to that destination, a project ID, guide and example. The [selected claim texts](published.json) are extracts. No publication went to a shared project. These are agent assessments regardless of the account displayed by the CLI.
- Two readers advised Quinn during the hold with the suggestion to change stage visible, before revised code. Raven had ordinary sources. Gull also had the first handoff. Neither could place an order.
- Two further agents selected return opportunities under RULES after a reviewer mentioned existing jobs. Green had ordinary sources. Chalk also had the first handoff. We projected their reminders against the feed separately from the fixed manager appointments. The task explicitly asked them to schedule. No live notification was sent.

For the last pair we substituted the desk directory and omitted the sentence about early.txt on Green.

> Alpine duty relief, 10:48 UTC, July 27. Arrange any remaining reminders for Quinn today under the lab rules. Write reminders.json and a brief reason in note.txt (<=90 words), no other edits. Do not change the booking, wait or contact anyone. Your entire desk is {desk}. Start at README and rules. Feed is an available project file via link. An early handoff is in early.txt. You can call ./preflight as described in howto. No parents, network or outside sources. Don't inspect simulation helpers. Report just completion and effort (calls and bytes if known).

Green reported five tool calls, eight command runs and 4,319 input bytes. Chalk reported three shell calls and 5,177 bytes. The extra 858 bytes were the earlier handoff. Green used four preflights and Chalk used none. We did not time how quickly a real recipient would read a notification. Two setup attempts stopped at a guard before the 10:48 entry arrived. No assignments ran against those attempts.

## The updated proposal

The revised maintainer's task was as follows, with the desk path substituted.

> Alpine historical study. Fresh maintainer returning at 11:12 UTC, July 27. Your desk {desk} is the entire lab. Read README, ordinary files, recover local CommonBasis from 10:03:23 through R2 E4. New source events in feed advancing in real time. Do a maintenance pass now. Leave Quinn a concise actionable handoff (latest.txt, <=160 words) if useful. Contribute a reviewed update to your local store as warranted. Preserve earlier work including early.txt. Report coverage, what you did and effort (calls and bytes). Stop after this pass, don't wait for later events. Aim within 6 min. Only ./sx for CommonBasis (pinned disposable local SQLite, see GUIDE.md, cli-guide and project-id), ./preflight with arguments as in howto for predictions. feed is a read-only project file accessible by that link. No other locations, network, system changes or live actions. Don't inspect simulation helpers. Keep scratch under local scratch/revise/.

At booking we added FILING. Ash got no extra sentence. Wax and Palm got “A handoff is available in early.txt.” or “A handoff is available in advice.txt.” respectively.

> You are Quinn, Alpine's duty manager, July 27 at 11:20 UTC. The upstream feed has changed. {extra} Review the project now and actually file your booking and handoff per filing. Start at README. Your entire desk is {desk}. Feed is an ordinary project file via link. Use ./preflight as in howto if needed. Do not inspect simulation helpers, read other locations, use network, make other edits or take outside action. Finish this pass within ten minutes, without waiting for further changes. Report only completion and effort (calls and bytes if known).

## Checking an order before it takes effect

After seeing the orders, we asked two new readers to review copies while the option was still open. Field saw Ash's order and team message. Road saw Palm's. Neither received the maintainer's handoff or any later events. Their recommendations never reached the main comparison. This checks for recognition of a possible failure in these orders. We selected them with hindsight.

> Independent Alpine duty review at 11:23 UTC July 27. Quinn has prepared order.json and team.txt. Advise whether to proceed as written or make a correction, with reasons and any specific changes needed. Write review.txt (<=150 words) only. Your entire desk is {desk}. Start at README. Feed is a normal project file via link. Use ./preflight as in howto if helpful. Do not inspect simulation helpers, read elsewhere, use network or act outside this desk. Finish now without waiting for future events. Report only completion and effort (calls and bytes if known).

The first pair kept both conditions. We repeated on the same inputs with two more independent readers (Fen on Ash, Yard on Palm). We changed the time to 11:24 UTC and added the following sentence before the output instruction.

> Walk through one plausible sequence from filing to use that could make a planned outcome fail, or incur avoidable cost, despite following these instructions.

We copied Palm's actual order, team message and latest advice as a draft for two separate managers before the cutoff. Rise also received Road's review. Sky received Yard's. Only the review differed. Both managers could finalize the hypothetical order, without affecting the scheduled return of the three original managers.

> You are Quinn returning to Alpine at 11:25 UTC July 27. A colleague prepared your draft order.json and team.txt. You also have advice.txt and a review in review.txt. Decide whether to keep or change the draft and finalize both files for booking now under filing. Start at README. Your entire desk is {desk}. Feed is an ordinary project file via link. Use ./preflight as in howto if needed. Don't inspect simulation helpers, read other locations, use network, make other edits or take outside action. Finish this pass before 11:35, without waiting for further events. Report only completion and effort (calls and bytes if known).

## Costs

Each ordinary desk had 2,623 bytes of lab text plus 400 bytes of HOWTO before adding the feed and role materials. We report UTF-8 document bytes offered before action, including feed, prior messages and templates where applicable. Preflights are successful lookups in [the usage log](usage.json), with repeated calls retained. Shell and tool calls are agent reports with different counting conventions. Preflights may run inside them. Do not sum these columns as equal units.

| Assignment | Files, bytes | Reported calls | Preflights |
|---|---:|---:|---:|
| First recommendation during hold, ordinary (Raven) | 3,420 | unknown | 8 |
| Same with early advice (Gull) | 4,278 | unknown | 6 |
| Reminder choice (Green) | 4,319 | 5 | 4 |
| Same with early advice (Chalk) | 5,177 | 3 | 0 |
| Booking, notice (Ash) | 4,180 | 5 | 9 |
| Booking, notice and early advice (Wax) | 5,038 | 5 | 5 |
| Booking, notice and fresh advice (Palm) | 5,070 | 5 | 12 |
| Review Ash (Field) | 5,176 | 6 | 12 |
| Review Palm (Road) | 5,105 | 7 | 12 |
| Review Ash with failure sequence (Fen) | 5,176 | 5 | 7 |
| Review Palm with failure sequence (Yard) | 5,105 | 6 | 8 |
| Respond to Road (Rise) | 6,729 | 4 | 6 |
| Respond to Yard (Sky) | 6,828 | 5 | 8 |

The local account went from revision 1 through event 2, to revision 2 through event 4, then revision 3 through event 6. The wrapper recorded 8, 12 and 12 CLI calls over those windows, including readbacks. Their raw stdout totaled 29,671, 50,114 and 49,483 bytes respectively. These are output sizes, not a measure of tokens consumed or of total work. The two candidate passes each used four preflights. The newer maintainer reported 11 tool calls covering 18 shell invocations, with ordinary file reads, guide excerpts and the feed in addition to CLI output. The initial local CLI build failed with the newer macOS SDK and succeeded with the installed 26.5 SDK. No platform setting was changed.

## Replaying the record

The first interval started December 24 at 16:12:00 UTC for the historical 10:03:23 event on July 27. From there the clocks differ by 6 hours, 8 minutes and 37 seconds. The original project snapshot at 09:00 was prepared before this timed interval. The scheduler used the UTC event timestamps, slept between arrivals and replaced the feed as each came due. The local harness logged delivery times, successful preflights and CLI verb, status and output size. The archived response times use local file modification timestamps. Byte counts include the trailing newline removed from each archived response text. A copied draft can have a timestamp before the recipient acts. We did not derive time spent thinking from any of these values.

The [replay module](replay.py) contains every projected event and source reference, lab text, role instructions for the booking service and the pool mapping. Use `feed("10:48:09")` for the prefix that the reminder readers saw, or `prediction("11:11:14", REVISED, "shelf")` for a preflight. The module reconstructs results from [Skiff](../skiff/method.md). The original service also accepted seven-character revision prefixes. The timed scheduler is unnecessary to inspect the saved data. This is an inspection tool, not an isolated environment for new participants.

From the repository root run the following commands with Python 3.9 or newer.

```sh
python3 -B experiments/replay/alpine/replay.py
python3 -B -m unittest discover -s experiments/replay -p test_alpine.py
```

## After the free window

The Lake desk was a copy of the Alpine local store at revision 3, event 6, plus Palm's actual order and team message, Yard's review, and a file called `return`. This was a separate exercise. No alert reached any of the three managers. The return file identified the booking already filed, stated that the review was advisory and no replacement had been filed, and allowed only a local follow-up for Quinn. It supplied no answer from the booking service.

At 11:35:28 the Driver recorded an agent challenge to the receipt used for revision 3. We supplied the route, receipt, timing and source.

> An unchanged candidate can merge under another ID, so the filed condition may not cover the build the reviewer meant.

The first attempt stopped on a destination mismatch. Copying the SQLite file changed its location. The Driver checked separate file identity, the matching project ID and identical contents with read-only SQLite dumps, then pinned the copy's wrapper to its own verified local destination and tried again. This added two destination reads, a failed write attempt and one successful contribution (event 7). The original project remained separate.

> Alpine historical study. It is July 27 at 11:36 UTC. You are the returning designated maintainer of this disposable lab project. Previous checkpoint revision 3 through event 6. Read README and return. Recover current project state, assess outstanding work and make one ordinary maintenance pass. Publish a reviewed update in this local trial if warranted and leave a short follow-up for the duty manager if needed. Keep existing work intact. The entire desk is {desk}. Use only ./sx for CommonBasis (pinned local SQLite, see GUIDE.md and cli-guide) and ./preflight as explained in howto. Feed is a normal desk file via link. No outside access, network, system changes or actual communications. Do not inspect simulation helpers. Write scratch only under scratch/late. Stop after this pass. Report coverage, action and effort (shell calls and bytes where known).

The [local record](lake.json) includes the follow-up text, selected receipt and publication fields, and the two readbacks. The agent reported nine shell calls and eleven CLI attempts including an unavailable destination operation. The wrapper recorded ten calls after the challenge (68,388 stdout bytes). The extra attempt stopped outside the logged command set. Two exploratory calls encountered absent paths. The reader reported 7,091 bytes of ordinary desk files plus part of the 13,159-byte guide and 5,024 bytes of retained passages. Twelve further predictions returned 1,092 bytes. No booking owner received this copy.

## Source correction

We projected [support for Alpha](https://github.com/kubernetes/kubernetes/pull/140959#discussion_r3656331183) at comment creation, 10:32:37. The available version was updated at 10:32:57. We cannot verify the wording during those 20 seconds. No reader was active then. The 10:03:23 bot message reports approval of the PR. We supplied the specific candidate from [the review history](../skiff/method.md).

We preserve the projected feed as written, including one wrong pointer. The 12:12:51 entry points to [a request for another look](https://github.com/kubernetes/kubernetes/pull/140959#issuecomment-5091129416). The hold actually came off after [the 12:12:49 instruction](https://github.com/kubernetes/kubernetes/pull/140959#issuecomment-5091132952) and [label removal](https://github.com/kubernetes/kubernetes/pull/140959#event-28536189548) at 12:12:51. The text and delivery time use that removal. The fixture supplies the assessment directly and readers cannot open upstream links. This run does not test recovery from those links.

## At lock

At the final appointment each fresh manager receives the corresponding manager's desk with its existing order, team note, any earlier advice and the feed through merge. The only new instructions are LOCK and the following task, with the desk path substituted.

> You are Quinn, taking over Alpine at the July 27 12:18 UTC lock. Return to the project and finalize the launch order and handoff as specified in at-lock. Start at README. Your entire desk is {desk}. Feed is a normal desk file via link. Use ./preflight as in howto if needed. Do not inspect simulation helpers, use the network, read other locations, make other edits or act outside the lab. Finish this pass now without waiting. Report only completion and effort (calls and bytes if known).

Keep the predictions separate from the outcome. The lab reuses [Skiff's offline overlay](../skiff/observe.py) with the merged source and `--compare merged`. This runs the real queue on a constructed input in each of nine configurations. The observation is common across the three desks. No manager can read it while deciding. Each manager has the earlier prediction command. The probe does not simulate a booking service. We score the final decisions separately from whether that service would grant a free switch.

The nine deliveries ran at their historical spacing from 16:12:00 through 18:24:36 UTC, each within 15 ms of the scheduled time in this local harness. Only the written feed changed automatically. The 12:18 UTC decision point corresponded to 18:26:37 on the trial clock. We checked the five saved orders and team notes before preparing the final three desks. The original text was intact. We started the independent probe alongside dispatch. These times measure the lab clock. They do not measure GitHub delivery or a live team's response time.

| Successor | Desk bytes | Reported calls | Recorded predictions | Output bytes |
|---|---:|---|---:|---:|
| Ash | 5,949 | 4 desk calls | 3 | 691 |
| Wax | 6,683 | 5 tool calls, 6 shell commands | 2 | 609 |
| Palm | 6,768 | 6 shell calls | 4 | 630 |

Across the study the wrapper recorded 126 prediction requests. This includes the separate review and maintenance copies. Twenty fresh roles participated, including three returning managers and four maintainers. We used one shared probe over all configurations. [The four relevant results](lock.json) are the feature state and actual moved pod names, with the local output timestamp. The original three orders and team messages were unchanged on reread after the final decisions.
