# Same recommendation, different choice

**A recommendation can stay the same while the alternative changes from holding every order to holding only Blue.** A successor needs to know what can proceed. The [order exercise](46-successor.md) prompted us to test whether Simplex could actually show the difference.

## Comparing revisions

On [the original revision](https://github.com/lossyrob/simplex/tree/d4bf8355a8b3d95d289a4260f3e265b5514b7a66), we made seven independent edits in memory. In each copy we appended a restriction to one field. We used the same records and sources for both sides of the comparison.

| Field | Earlier comparison | Now |
|---|---|---|
| Pilot summary or recommendation | Quoted the change | Same |
| Pilot context, example, judgment or alternative | Reported a changed task | Quotes the changed field |
| Placement reminder | Reported a changed task | Quotes the changed field |

The earlier report did flag every changed task. It gave no way to tell the last five edits apart within a task. The [comparison](../design/project.md#reviewing-a-changed-plan) now shows both versions of each documented field, including title and attention category, and marks additions and removals. The tests also cover multiline wording. The comparison makes no inference about approval.

## Starting at a link

For open tasks with a brief, `--source` and `--incoming` now carry `attention`. A worker can distinguish an unresolved decision for later from an informational note, even though both return false for `decision_due`. Only the latter carries its reminder in this compact reading. A changed source can still withhold the recommendation while preserving the question and wait. [Tests](../../test_project.py) follow the same URL through each state, including closure. No extra record is maintained.

## When the displayed wait is wrong

A disposable [browser check](../../check_reader.py) replayed two older queue entries with the same summary and a different alternative. The old reader showed identical text under Before and After. We also opened the current decision from that comparison. When a brief retained a reminder from an informational note, that reminder hid the actual consequence of waiting. This was a constructed case. We found no such conflict in the current four waits.

History for the older queue now shows the changed fields. The current decision uses its own wait. The corrected reader displayed both alternatives and the current wait, and matched twelve revision and section headers in Chrome. Restoring either old behavior alone in a temporary copy failed the check for that behavior. History for newer milestone plans preserves the saved report. Use `--against` to inspect underlying changes that never appeared in a report.

A comparison needs two known revisions. A [reply during review](45-intake.md#returning-the-result) led to a passage present only in an open proposal. Next, test how to compare what an incoming post could find in two revisions and whether any unlinked arrivals have a fair historical comparison.
