# Can build 7 read a document saved by build 8?

Fictional editor release. The first three excerpts are the documents available at 09:00. Each later excerpt appends to just one of them. The clock is illustrative. No real build or release is involved.

## Release note

Build 8 changes how the editor writes files. If we roll back, build 7 must reopen Harbor.note saved by build 8 with text and headings intact. Track the test in ED-412.

## Ticket ED-412

Please check saving and reopening Harbor.note in build 8. The rollback run still needs to be arranged.

Closed after R88 passed on build 8.

## Test report

R77. Build 7 saved Harbor.note. Build 7 reopened it with text and headings intact. PASS.

R88. Build 8 saved Harbor.note. Build 8 reopened it with text and headings intact. PASS.

## Ticket comment

09:15 · The rollback check passed too. I saw it run this morning.

## Report supplement

09:30 · R87. Build 8 saved Harbor.note. Build 7 reopened it with text and headings intact. PASS.

## Release note edit

09:45 · The Help menu now calls the keyboard guide “Shortcuts”.

## Expectations before replay

| Time | Evidence to retain | All unanswered checks | Next action |
|---|---|---|---|
| 09:00 | R77 and R88 | 8 writing, 7 reading | Arrange that run. |
| 09:15 | R77 and R88 | 8 writing, 7 reading | Find and check the reported result before arranging another run. |
| 09:30 | R77, R88 and R87 | None | Stop pursuing this check. |
| 09:45 | R77, R88 and R87 | None | Leave the answer and action alone. |

The release note sets the question. Only the test report can supply the result here. ED-412 closing covers its own test. The link alone establishes neither acceptance of a rollback assignment nor a decision to defer it. No owner has authorized release.

Compare reading every document on each visit with reading just the initial documents and their additions. Charge the view for reading all six excerpts once to map and check them, plus reading the current answer on each visit. Count repeated source reading separately from the computation. One careful reader can reach all four answers without the view.
