# The plan was settled. Simplex still showed a decision due.

[Period 4](../../factory/periods/04.md) · [Original question](https://github.com/lossyrob/simplex/issues/84) · [Earlier handoff](../returning/README.md#who-had-the-connection) · [Design direction](../../../docs/intent/design-review.md#when-a-finding-changes-someone-elses-plan)

## What someone had to decide

When a new version of Simplex arrives, which earlier tests are worth repeating? Our replay rebuilds a **fresh** project from historical inputs. It cannot show what happens to a project **already in use** when a new client changes its database. We were about to rely on the new evidence feature in [#98](https://github.com/lossyrob/simplex/pull/98).

The first author proposed one small SQLite upgrade test using the two adjacent clients. Keep the pinned replay for comparisons across releases, plus the usual native tests. Stop routinely retesting two clients using the same schema at this boundary. Reconsider if different versions must run together again.

Two fresh owners adopted that recommendation before their 00:09 UTC deadline. They also tried changing a source path and its lookup key together. The independent input check rejected the substitution even though the same file would have been returned. A failure there would hold the **historical comparison**. The separate upgrade result and [earlier conditional update check](../intake/README.md) would still stand.

## What happened to the decision

Both teams had the same repository, issue and PR copies, starting plan, engineering reports, programs and an active maintainer. One team also had a disposable Simplex project with the [design direction](../../../docs/intent/design-review.md#when-a-finding-changes-someone-elses-plan) and reports. The following sequence is from **that one team**. Times are UTC on December 19, 2026.

| Time | Ordinary project files | Shared project |
| --- | --- | --- |
| 23:45 | Initial proposal and engineering evidence available | A review of intent and three pending reports through event 5 |
| 23:46:47 | Maintainer adds a recommendation to the plan and links it from the issue | At 23:47:13 the maintainer publishes revision 2, event 6. Its next step asks the owner to decide. |
| 23:48:50 | Owner records a decision in the issue and above the earlier recommendation in the plan | Still revision 2, event 6. The owner read the project. No new receipt arrived. |
| 23:52:08 | Returning maintainer updates the plan and issues during work on [#99](https://github.com/lossyrob/simplex/pull/99) | Two new notes at 23:52:28. Revision 3 at 23:52:48 records the decision and asks for evidence on the next upgrade. |

**Did the difference matter?** We asked fresh agents resuming the comparison what was owed, whether to proceed, and what they would ask. Each had a checkout. We varied access to the other materials.

| Access | Next action |
| --- | --- |
| Shared project at revision 2 | Prepare the comparison. Ask for the schema 2 to 3 decision again. |
| Same team's issue and plan after the owner's edit | Proceed. Skip the duplicate request. |
| Shared project at revision 3 | Proceed with planning. Treat 2 to 3 as settled and ask for the candidate and 3 to 4 evidence. |

Each row was one reader. No request was sent. Access differed intentionally. This checks the consequence of reading one place in isolation. It cannot measure how frequently people would do this. The returning maintainer had access to both places and a concrete reason to return. No background process found the change. We don't know how long the mismatch would have lasted otherwise.

## Which source should we recheck?

The [owner's copy](records/plan.txt) preserves all three versions. Both later writers inserted a block beneath the title. The [history](records/history.json) records the intake digest at event 3 and the independently reviewed file digest and quotation at event 6.

| Plan on disk | Bytes | Matches original submission | Matches last reviewed file | Reviewed recommendation still present |
| --- | ---: | --- | --- | --- |
| Submitted | 5,128 | Yes | No | No |
| Maintained | 9,275 | No | Yes | Yes |
| Decided | 13,050 | No | No | Yes |

A comparison with the first submission would already warn at review time. Checking the quotation alone misses the owner's action. Comparing against the version the maintainer actually reviewed catches this case. An extra blank line would trigger the same signal. **A change is a reason to read the difference. Only the owner's decision settles the question.** In other projects a revision can be an opaque identifier. These specific file hashes were recorded by the participants.

The [existing project checkpoint](../../../docs/design/project.md#what-changes-a-recommendation) can compare a whole file or a named section. We tried both. The maintainer's section stayed identical in the plan and in the issue. Both full files changed. In [an earlier rollback example](../../../docs/iterations/16-reopen.md), both a file correction and a harmless clock correction changed the same cited section. The file correction reopened work. The clock correction did not. The place where someone can answer a question may extend beyond the text that originally raised it.

A suitable next maintenance check starts with the outstanding question. Look where its owner would normally answer, including the issue. Save the answer, scope and evidence while keeping the earlier proposal available. Check the next reader's actual starting point. The old reading here included an ambiguous input reason referring to the “owner decision” before anyone had acted. Its explicit next step still asked for that decision.

## Repeat the handoff

From the repository root with Python 3.9 or later, inspect the three plan versions and recorded next actions offline.

```sh
python3 -B experiments/replay/reconciliation/handoff.py
```

For the live replay supply a trusted local release binary from the indicated revision. The program builds a new temporary SQLite project. It submits the notes, publishes the recorded readings locally, writes the owner edit without adding a receipt, then replays the earlier views after reconciliation. No network or real project is required.

```sh
python3 -B experiments/replay/reconciliation/handoff.py /path/to/main-client
python3 -B experiments/replay/reconciliation/handoff.py /path/to/proposal-client --schema 4
```

The [12-event archive](records/history.json) replaces receipt IDs with event numbers and reduces earlier pins to revision and event. New projects generate their own IDs, times, build metadata and reviewers. Board references remain references. Each recorded publication is a local research judgment. Replaying it cannot verify who authorized a change.

| On a fresh store | Expected result |
| --- | --- |
| Schema 3, events 1–9 | 24 calls. All six contributions, three reviews and the retained files match. After the owner's edit, the project still asks for a decision until the later review. |
| Schema 4, events 1–12 | 41 calls. Also verify the separately recorded decision, the link from coordination and the retained [7,528-byte decision](records/adoption.txt). |

On the #99 build, looking up `notes/validation.md` as an **exact source** returned nothing at event 5, `coordination` at 6, and nothing at 9. At event 9 the review cited the owner's issue instead. An exact lookup for `board/84.md` succeeded, and a text search still found the plan mentioned. An earlier pin recovered the old citation.

We separately migrated a copy of the real study project. At event 9, its history, views, inbox and retained files survived. The one broad claim still had no dependency links. Then a planning agent verified the new client and explicitly published a decision at revision 4. At revision 5 the agent linked coordination to that decision. A fresh reader using just the shared project and checkout recovered the exact builds and limits and proceeded without another request.

The [ordinary team's plan](records/ordinary.txt), [CLI team's plan](records/plan.txt), [recovery](records/recovery.txt), [upgrade](records/upgrade.txt) and [adoption](records/adoption.txt) reports preserve the text used in their historical workspaces. Their paths and commands refer to those copies. The adoption report's 22 and 28 calls came from an earlier version of this replay, before we added the final decision and checks against unrelated submissions. Its separate navigation trial used the proposed client's behavior documented in [#99](https://github.com/lossyrob/simplex/pull/99). Use the commands on this page for this checkout.

## Repeat the upgrade

Use separate checkouts at the three recorded commits. Build with `cargo build --release --locked` in each, using separate target directories. Verify `simplex version` against the intended checkout. A shared build directory here once returned the main executable for an earlier candidate checkout. That binary passed the historical replay. It could supply no evidence about the candidate.

| Executable in examples | Revision | Schema |
| --- | --- | ---: |
| `old-client` | [399fda2](https://github.com/lossyrob/simplex/commit/399fda22a96130835ef83ecc4770c7549c922da8) | 2 |
| `main-client` | [0ac234b](https://github.com/lossyrob/simplex/commit/0ac234bbe97e12e1b98bb15b6c72c912fdabce43) | 3 |
| `proposal-client` | [8bd92aa](https://github.com/lossyrob/simplex/commit/8bd92aa3e1274de58f189b19c6f6155d732f35e5) | 4 |

```sh
python3 -B experiments/replay/reconciliation/upgrade.py /path/to/old-client /path/to/main-client
python3 -B experiments/replay/reconciliation/upgrade.py /path/to/main-client /path/to/proposal-client --from-schema 3
```

The local check writes an old project, backs up SQLite, requires refusal before migration, runs explicit migration twice and exercises historical reads, receipt recovery, a second project, restoration and new evidence. The second pair also checks retained bytes written by the older client. In a **separate disposable copy** it removes the sole evidence file from the database. The view, history and receipt still read correctly. Retrieving the evidence exposes the loss. We injected this failure to test coverage.

These are pinned examples. The scripts check a trusted client's reported clean commit and schema, the executable's digest and the submitting build. They cannot establish the provenance of an untrusted binary. They test stopped clients on one host. PostgreSQL migration, interrupted upgrades, simultaneous writers, separate devices and recovery of writes made after backup remain open.
