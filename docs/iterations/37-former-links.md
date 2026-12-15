# What disappears when a prerequisite is removed?

15 December 2026 · [Starting revision](https://github.com/lossyrob/simplex/tree/843edfeb004a06f432207f9af863d0f7455c0129) · [Issue handoff](https://github.com/lossyrob/simplex/issues/6#issuecomment-7738495444)

**Check both revisions before deciding what can be ignored.** One open question still depended on the strength of the earlier check. A second appeared along the same path because of the order of past work. Neither required a decision from Rob.

## Following a long thread

At [the first implementation of mentions](https://github.com/lossyrob/simplex/commit/044616866e2e4fb1f220a459fe874509a4b7c9ee), a lookup of Discussion #1 returned 59 mentions of 45 URLs. We asked two fresh readers what the exchange about split tickets established about ownership and delivery. One used ordinary file search and one started with the thread lookup. Both consulted the [design note](../design/project.md#when-work-splits) and [example](33-split-work.md). Each reported three commands or lookups and under a minute. Both distinguished the missing behavior from unknown ownership and the separate deferral. The first result about Windows was unrelated to the question. The link label for the correction helped. These observations give little reason to introduce ranking on this evidence.

## A joint change

Start a disposable Git repository from an export. In [support.py](../../experiments/alignment/support.py) change only the loop in `challenge` to `for key in PASSAGES[:1]:`. Remove `"after": ["support"]` from `passages` in [work.json](../../work.json). The real probe and queue remain intact.

- With only an edit to the file, `python3 -B loop.py --against HEAD` named `adopt` and `placement`. With the prerequisite removed too, the same check reported the removed link and **no open work** for the changed file.
- The revised comparison finds those tasks via the base. A prerequisite change alone, substituting a different prerequisite, or pointing the earlier task at different evidence also identifies the open consumers. The unchanged and restored cases stayed quiet.
- [Regression tests](../../test_project.py) include an old path to an intermediate task and a new path from it to an unrelated task. Combining revisions would invent a connection. A consumer with newly recorded evidence stays out of the open list.

## What the reviewers did

Two fresh reviewers saw the same two-line proposal in separate local snapshots. One used the starting comparison and one the revised version. We asked for a first reading from the comparison alone, then a recommendation after inspecting the change. They could read the checkout. Historical revisions needed to rerun the archived probe were unavailable.

The first reviewer initially named `passages`, then recovered `adopt` from the plan, task records and scripts. The second named both outstanding tasks immediately, then checked four task records, code, turn notes and tests. Both requested restoration of the prerequisite and both receipt checks. The narrowed loop still printed the summary state but skipped the assertions on it. The separate nine-case comparison still stood. The second reviewer explained why the question about misplaced verification notes could wait.

One reviewer per version is a diagnostic. The result improved visibility in this case. It cannot establish fewer errors or lower total effort. The [method update](https://github.com/lossyrob/simplex/discussions/1#discussioncomment-20424655) shared the handoff and the review finding. No actual study, task wait or release decision changed.
