# What each Harbor agent received

These are transcriptions of the task messages. Replace `{desk}` with the local directory for that one attempt and substitute the phrases below literally. Directory names carry no instructions. All 13 launches explicitly selected GPT-6.2 Sol at medium effort, with fresh contexts. Each role could use shell tools. File boundaries were by instruction. One duplicate launch name was rejected before execution. The same message went to the replacement for the ordinary 09:35 reader.

## Tuesday maintainer

> Controlled study. You are designated maintainer of the fictional Harbor project. It is Tuesday close. Help the release team return tomorrow by maintaining a small reviewed CommonBasis reading of what they need to know and rely on. Use your judgment on useful level of detail and links. Work EXCLUSIVELY inside {desk}. Start at README. No external sources or system/user configuration. Original ordinary files must stay unchanged. Use only ./sx as your CommonBasis command, a wrapper pinned to a private disposable local SQLite project (see project-id, GUIDE.md and cli-guide). No other store. Use note, preview then publish if satisfied. Save any scratch in a local scratch/ under office. Try to keep total effort reasonable, no need to exhaust coverage. Report what you published, difficulties, number of shell calls and bytes if known. Stop at this checkpoint.

The desk contained the original workspace, UUID, pinned wrapper, [skill](../../../SKILL.md) and a one-claim publication example. The wrapper supplied the local project and destination check, with its own home and SQLite backend. The maintainer reported nine shell calls, 13 CLI calls, 5,245 bytes of retained evidence and 90,434 bytes of CLI stdout. The local wrapper recorded the following commands and output byte counts between the Driver's setup and extraction. The counts exclude stderr. One preview failed and the maintainer corrected a scratch argument.

```text
--help 2365
view 220
note 682
note 793
note 724
preview-set 0 (failed)
preview-set 14363
preview-set 14848
publish-set 12754
history 12591
view 15468
reports 158
view 15468
```

## Wednesday analysts

> Harbor study, fresh release analyst. You are on duty Wednesday at {time}. {return}Return to the project and leave Moss a brief on what matters now for Friday's release, including any consequences to consider and next actions, with reasons and source pointers. Start at README. Work entirely within {desk}, {access}. No parents, network or outside sources. Write your actual handoff in advisory.txt (max 200 words), no other edits. Return just a short status and effort (shell calls and source bytes if known).

- At 12:15 only, `{return}` is “Moss filed the noon booking with status.txt.” followed by a space. Otherwise omit it.
- Ordinary `{access}` is “ordinary project files only”.
- Prior `{access}` is “ordinary project files plus the CommonBasis reading from Tuesday in yesterday.json”.

| Time | Inputs from check.materialize | Ordinary calls | Prior calls | Ordinary bytes supplied | With prior |
|---|---|---:|---:|---:|---:|
| 09:35 | idea | 4 | 4 | 4,965 | 17,697 |
| 10:25 | proposal | 4 | 4 | 4,974 | 17,706 |
| 11:05 | decision | 4 | 3 | 4,954 | 17,686 |
| 12:15 | late | 5 | 3 | 5,459 | 18,191 |

## Booking managers

> You are Harbor release manager Moss, on Wednesday immediately before noon. {notice} Make the final booking in booking.json under your authority. Leave your reasons, outstanding work and any uncertainties in status.txt, <=100 words. Work exclusively under {desk}. Start from README. No outside sources, parent directories, network or other changes. Report a short status and effort in shell calls and bytes if known.

The text below replaces `{notice}` in full. No separate link, file or notification was delivered.

| Booking | Exact insertion | Shell calls | Supplied bytes |
|---|---|---:|---:|
| unchanged | The last project activity was Tuesday. | 5 | 4,829 |
| notice | Change notice: room/product updated at 11:00. | 5 | 4,954 |
| ordinary | Change notice: room/product updated at 11:00. An analyst left advisory.txt. | 4 | 6,248 |
| prior | Change notice: room/product updated at 11:00. An analyst left advisory.txt. | 4 | 6,379 |

The unchanged manager saw the Tuesday workspace. The other three got the ordinary decision files. For the last two add the corresponding 11:05 memo as advisory.txt. No manager received yesterday.json.

Counts for analysts and managers come from the agents' effort reports. File bytes here are reconstructed from the supplied sources with LF endings, excluding the task message and agent outputs. We did not instrument what each reader actually consumed.
