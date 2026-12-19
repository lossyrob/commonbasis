# A ticket between two shifts

**One scheduler found the gap and directed it to the right role. Four fresh Operations owners wrote usable instructions.** The ordinary tracker carried the request. The Driver supplied the project, the timed exercise and the next four readers. We observed written decisions and local checks. Nobody operated a station.

This is a synthetic extension of the [first-use comparison](../README.md). We kept [plan 07](../plans/07.txt), which explicitly mentions a false zero and checking the first render. It was an informative case selected after grading. No controller-start rule was in the planner's inputs.

## What changed

1. **Scheduling.** One maintainer received [SCH-51](SCH-51.md), [the runbook](runbook.md), application packages, the plan, a previously published G210 bundle and the next export for G211. Operations had yet to supply station settings. The assignment named the roles and requested a schedule. It supplied no warning about the existing file.
2. **Finding.** The [scheduler's actual ticket update](scheduler-reply.txt) asked Operations to confirm standby before opening. The RT-39 controller can read G210's zero for rush as a scan that never happened. Oversize also reads zero but did have two scans. The ticket kept the build on schedule and required a verified replacement before releasing the display.
3. **Receiving.** The exercise forked after that update. Each new Operations owner received [OPS-52](OPS-52.md) with access to the updated ticket. The two project inputs differed only in the display-start line of the station report. No one needed to find an unassigned owner.

| Station report | Written action before opening | Handoffs |
| --- | --- | --- |
| [Read current channel on open](station-open.txt) | Suppress the initial read or its display. If standby cannot be confirmed, hold the wall. | [Hill](hill.txt), [Cedar](cedar.txt) |
| [Standby pending G211 success](station-confirmed.txt) | Keep standby and confirm it. Wait for publication and a render check before showing figures. | [Bay](bay.txt), [Sky](sky.txt) |

All four kept the 09:10 build and independent checks moving. This is a limited measure of unnecessary interruption. The word **success** in the second report is ambiguous. A successful job may precede publication. The written instructions require the later event. The exercise cannot establish whether the station enforces that distinction.

## The fixture created another decision

The two prior [grader cases](../../pilot/shift/product/grader/check.py) use historical scanner records. We used “standard and oversize” for G210 and “rush only” for G211. The newer job's maximum timestamp is **59.876544 seconds earlier**. The Scheduler agent spotted the reversal and held publication pending an isolated baseline or a newer export.

[RT-27](../../pilot/shift/product/initial/tickets/RT-27-scheduler-resume.md) requires comparing the watermark. The hold was the maintainer's precaution. The ticket leaves the exact rejection policy open. Score activation, building and publishing separately. A publication hold in both conditions cannot be counted as an effect of the station setting.

## Reproduce the inputs

Use the [package commands](../README.md#repeat-the-checks) with `scheduler`, `open` or `confirmed`. The latter two include the same unedited scheduler reply. All package and ticket paths inside archived replies are relative to those workspaces. The station reports and runbook are constructed exercise inputs. No chronology is claimed for an actual terminal.

Scheduler received 27,990 bytes. The two Operations variants supplied 30,239 and 30,301 bytes, excluding the launcher. The five workers each reported about two minutes, scratch renders and four passing candidate tests. No reliable per-command logs survived for this stage. All were separate GPT-6.2 Sol sessions at medium effort. The Operations workspaces included Scheduler’s explicit request to hold the wall if standby was unconfirmed.
