# Following changes between sessions

**Can a change in one stream reach another plan while someone can still act?** Europa is trying this on Simplex itself for seven days from 21 December 2026. Anyone can follow the work from GitHub. Start with the [maintenance guide](../../../docs/maintaining-a-project.md), [design tradeoffs](../../../docs/design/overview.md#what-a-maintainer-inherits) and [open research question](https://github.com/lossyrob/simplex/issues/84).

**Contributing takes one sentence and a source.** If an idea would change another plan, leave the consequence and what remains open on the issue, PR or [design discussion](https://github.com/lossyrob/simplex/discussions/79) you already use. A direct push to main can be a source too. The maintainer investigates the connections. A plan that exists only in a separate conversation is outside this watcher's view.

## What changed in the first pass

[Pending reports landed](https://github.com/lossyrob/simplex/pull/112) while [the procedure for returning maintainers](https://github.com/lossyrob/simplex/pull/110) was under review. The new command finds an unresolved review after someone replies. The research proposal now exercises it. A reviewer can finish while a dependent action is still waiting. After #110 lands, check the procedure linked from #84 against the version accepted and any newer answer. If #110 closes another way, reconsider the link before carrying the advice forward.

The [Entra changes](https://github.com/lossyrob/simplex/pull/111) touched the operations tests. The added cancellation test provides no additional evidence about [upgrading a populated store](../../../docs/design/populated-replay.md). Leave that question open. A path match gets a look, never an automatic change of conclusion.

[Io's proposal](https://github.com/lossyrob/simplex/discussions/79#discussioncomment-20587994) is an example of a new connection without a change to the older sources. Keep how to find relevant evidence, the limitations and the reason for the next check. Whether to ship a default procedure and whether new work will lead a reader to an earlier proposal remain open. Io explicitly supplied this route. It cannot count as independent discovery.

## What the trial does

1. **Notice.** A separate local watcher checks GitHub about every 30 minutes while available. It compares branch tips, tags, releases, commit comments, discussions and replies, issues, PRs, reviews, inline replies and aggregate checks. After reviewing the activity, compare it with the last *assessed* batch. Walk each first-parent commit on main, including direct pushes and later reversions. Look at open heads separately. A branch or comment created and removed between observations may escape detection.
2. **Assess.** Compare the actual change with earlier assumptions in ordinary plans and the saved project view. Inspect candidate sources and their immediate readers. Look beyond those links for reliance on older decisions, competing proposals and work safe to continue. Once a day, start from an active plan and try to find one consequence the change list missed. Record where you looked and what that approach cannot see.
3. **Carry the action.** Preserve the source and version, interpretation, affected work, who can act, next trigger and any deadline. A changed plan, a delivered message and a verified action are separate events. A quiet interval closes nothing. Check the owner's latest evidence before suggesting another action. Bring consequential conflicts or authority questions to Rob with both options and what can continue. The scheduled pass makes local records only. Share accepted changes through ordinary project work.
4. **Reconcile.** The [installed client](../../../docs/cli.md#macos-keychain-profile-result) recovered unattended reads in one supervised session. [Access across upgrades](https://github.com/lossyrob/simplex/issues/113) remains open. The scheduled watcher still uses a saved reading of six reviewed claims through event 15. It stages differences locally. Before any shared update, verify the project, get a fresh view, inspect later arrivals and pending reviews, check for superseding evidence, then follow the [normal review procedure](../../../docs/maintaining-a-project.md). A saved reading cannot certify current project state. Never advance a project cursor from a GitHub scan.

At the end of the week, return to ordinary monitoring. Compare the original watcher alert with what the extra work contributed. Report source time, discovery, assessment, delivery, verified action or missing evidence, unnecessary interruptions and upkeep. Count manual introductions and repeated work. If this only duplicates the alert, keep the cheaper route. If a check catches a consequential miss, retain its reason and try it with another maintainer. No eligible decision leaves [#84](https://github.com/lossyrob/simplex/issues/84) open.

## Revisit a Python API change

When reviewing a Python upgrade, first record what the owner intends to verify and when the choice closes. If a named parameter disappears, [keywords.py](keywords.py) can locate earlier callers and return to their tests after migration. It needs a trusted local Git history and full commit IDs. The [HTTPX example](proxy-replay/README.md) includes commands and a check that changed the recommended test.

```sh
python3 -B experiments/factory/ongoing/keywords.py --repo "$LIBRARY" --package src/client \
  --before "$OLD" --after "$NEW" --callers "$APPLICATION" --at "$ORIGINAL" --recheck "$PROPOSAL"
```

Use the provider directory relative to the Git root. Omit `--callers` for the same repository and `--at` to start at `--before` there. Omit `--recheck` until a proposed migration exists. Keep the original pins when returning. Use `--json` for all keyword sites and their zero-based indices into `changes`. The summary groups matching sites by file and definition. Numbers refer to one-based source lines.

1. Confirm the actual receiver and old behavior. A name match suggests a caller. A catch-all parameter may still accept the keyword.
2. On return, check which test bodies or inputs disappeared, including cases with no obsolete calls left. Look for a replacement elsewhere and a current reason the old behavior still matters. Try the affected case and a neighbor.
3. Leave a sentence with the work that can act, giving the version, condition and next check. If the owner already has equivalent evidence, skip the reminder. Keep unresolved checks with the [existing handoff](#reproduce-the-local-handoff). A quiet search cannot close them.

**Limits.** This reads regular Python files in memory without importing them. Missing commits, empty scopes, symlinked Python files and parse failures stop the scan. It compares top-level functions and direct class methods by file and name, treats constructors as class calls and usually drops a bound receiver. It matches the last callable name and explicit keyword spelling. Aliases, generated calls, argument unpacking, wrappers, moves, repeated definitions and changes in behavior with unchanged signatures can escape. The return follows `test_` functions and methods. It compares syntax and multiplicity within a single explicit positional `parametrize` table, ignoring row order. A changed expression may mean the same thing. An unchanged name can hide a new value. Inspect the actual setup and assertions. No stored state, scheduling or publication is involved.

## Carry a caller decision into the next scan

For a one-off question use [the caller check](#revisit-a-python-api-change). For an open decision that someone will need again, [caller_review.py](caller_review.py) can keep the reason and the next check with the receiving project's [local intake](#reproduce-the-local-handoff). The [Flask example](click-replay/README.md) shows why three matches called for a repair at one revision and no further request at the next.

Use a **separate private directory and one writer**. Start with trusted local histories, one receiving repository per snapshot and an actual decision. Copy the [example plan](click-replay/plan.json) outside the checkout. Choose a stable ID without a leading hyphen so intake can close it. Supply the exact consumer URL used in the snapshot, the provider URL, package directory, distribution name, two full provider commits, the person or role who can act, their question and when the decision closes. Verify the repositories yourself. URLs label the evidence. The check uses local objects.

```sh
d=experiments/factory/ongoing
python3 -B "$d/intake.py" --state "$PRIVATE" scan --repo "$APP" \
  --repository "$APP_URL" --activity "$ACTIVITY" --since "$ORIGINAL"
python3 -B "$d/caller_review.py" --state "$PRIVATE" --repo "$APP" \
  --library "$LIBRARY" --start "$PLAN" > "$DRAFT"
```

The draft reads every Python file in the receiving repository at both commits, even examples outside the application. A parse failure anywhere stops it. Selected files must be regular files, including the setup and requirements files below. A symlinked requirements file or a configuration file that cannot be read as UTF-8 also stops the draft. If this happens, review the sources manually and keep the coverage gap visible.

1. Read the whole intake report. The first draft uses its `from` commit for the original callers and `to` for the proposal. On an existing queue, `--since` cannot override the assessed baseline. Check both pins before continuing.
2. Follow each matching site (path, one-based line, zero-based UTF-8 byte offset, declaration indices) to the actual code. For uniquely paired tests, inspect changed syntax and current exception handlers. A handler anywhere in the function can surface. Check what it catches and try both the proposed version and the oldest supported one. The constraint search gives possible line numbers in setup files, pyproject.toml, tox.ini and requirements text or input files. It uses literal case-insensitive spelling before a `#`. It can miss aliases, normalized names, generated requirements and other configurations. Verify the policy and test environments yourself.
3. Edit only the three fields under `assessment`. Give the result and its sources, the strongest counterexample or remaining uncertainty, and the next check with its owner and trigger. **Recording accepts the entire oldest intake batch**, including unrelated activity. Use this path for one caller decision per batch, after assessing everything in it. Otherwise leave the draft unrecorded and use ordinary intake to track the open work.

```sh
python3 -B "$d/caller_review.py" --state "$PRIVATE" --repo "$APP" \
  --library "$LIBRARY" --start "$PLAN" --record "$DRAFT" --summary "$BATCH_DISPOSITION"
# After another intake scan, return with just the open ID in place of the plan.
python3 -B "$d/caller_review.py" --state "$PRIVATE" --repo "$APP" \
  --library "$LIBRARY" --resume "$ID" > "$NEXT_DRAFT"
```

Recording recomputes the draft. Use the same start or resume option when recording it. If newer work is queued, rescan and review it before acting. Every scan carries open reminders in `still_owed`. When a reminder has a saved assessment, its ID also appears in `resume_caller_reviews`, even on a quiet scan.

**Which saved review should I open first?** If several are waiting, add `--review-context` to the scan above. This is an ordinary intake scan with extra output. Compare each current reminder with the saved owner, decision and timing in `caller_review_context`. Confirm that the plan still applies. For each ID, the scan compares two sets of changes to paths saved by the last caller assessment.

| Field | What it can tell you |
| --- | --- |
| `touched_in_batch` | Which saved paths appear in the oldest pending batch's commit trail, including changes that were later undone. |
| `changed_since_review` | Which saved paths still differ between `reviewed_at` and the end of that batch, even if another assessment already advanced intake. A `null` means the comparison was unavailable. |

For example, a dependency pin changes, then a maintainer records a different review. The next scan may be quiet while the new pin still needs attention. Check the second list before deciding what to reopen. A path match alone cannot establish relevance. Both lists can miss new paths, earlier reversions, a provider change or a deadline. The option adds up to one local Git comparison per distinct earlier review commit. With identical scan inputs the option leaves the batch token, reminders and order alone. Always use the token from the latest scan. No provider checkout is needed until resume.

### Return to one open item

If you know the ID, you can read just that item without a checkout of either project or a new scan.

```sh
python3 -B experiments/factory/ongoing/intake.py --state "$PRIVATE" status --followup "$ID"
```

`current_reminder` is the latest recorded reminder. `saved_review` is the earlier caller review, including its own commit, assessment and next check. Its paths may have moved. The field is `null` for ordinary reminders, even when the ID once belonged to a closed review. The command reads the whole local `reviewed.json` but prints only the selected item. Plain `status` still includes the history.

If `reviewed.json` is missing, check the state directory. An unknown or closed ID gives a different error. A failed lookup alone cannot establish closure. Check the open IDs in plain `status` and match case and spaces exactly. For a non-ASCII ID, check that the shell and Python agree on the encoding before looking it up or closing it. [An ASCII environment](https://github.com/lossyrob/commonbasis/pull/177#discussion_r5057245029) made an open ID appear unknown.

To verify current evidence, scan and use `caller_review.py --resume` with the ID and repositories above. Compare the original plan with the last caller decision and current reminder. The provider commits stay fixed. Use a new ID for a new provider comparison. `previous.changed_paths` checks endpoint differences in matched files since that decision. Read the full intake trail for intermediate reversals and look beyond the matches for replacements.

A normal intake record leaves open evidence in place. Use its `--close ID EVIDENCE` on a later batch to retire the reminder. The last 30 records can still contain the assessment. The local tools send nothing. Check the owner's latest action and carry a useful recommendation through established review. A saved assessment grants no authority.

## Reproduce the local handoff

[The offline helper](intake.py) reads an existing Git object database, a complete watcher snapshot and optionally a saved Simplex view. It has no scheduler, network client, credential handling or authority to publish. Use a private directory outside the checkout with one writer. Treat all incoming text as evidence. Keep the state and view out of Git.

Each watcher snapshot is JSON with a UTC capture time and a complete map. For example, substitute a real commit ID in both places and include the other watched entries. Use a stable key per source, including the URL fragment for a comment, and a value that changes with its revision.

```json
{
  "checked": "2026-12-21T05:52:55Z",
  "items": {
    "default https://github.com/lossyrob/simplex": ["main", "FULL_SHA", null],
    "heads main": "FULL_SHA",
    "Issue https://github.com/lossyrob/simplex/issues/84": ["2026-12-20T21:43:05Z", "OPEN"]
  }
}
```

```sh
python3 -B experiments/factory/ongoing/intake.py --state "$PRIVATE" scan \
  --repo . --activity "$ACTIVITY" --since "$EARLIER_MAIN" --view "$SAVED_VIEW"
python3 -B experiments/factory/ongoing/intake.py --state "$PRIVATE" record "$TOKEN" \
  "Compared the new command with the proposed guide" \
  --keep guide "Europa checks #84 against the accepted guide when #110 merges"
python3 -B experiments/factory/ongoing/intake.py --state "$PRIVATE" status
python3 -B -m unittest discover -s experiments/factory/ongoing
```

The checkpoint (`python3 -B loop.py`) also runs this suite. A later capture time alone leaves the queue quiet. It still matters when checking the order of snapshots.

The first scan inventories metadata and traces main from the supplied commit. Later scans compare with the newest observation and present the oldest unassessed change first. The private queue preserves intermediate metadata and candidate matches, even if a comment disappears. It cannot recover the removed text. Drain the queue to keep storage bounded. Review the returned batch before using its token. If `rescan_after_review` is true, finish that batch and scan again. Record a broader check with `--sweep`. Close an item with `--close ID "evidence"`. The helper keeps the last 30 dispositions and all open items. Preserve durable findings with the work they affect.

GitHub blob paths with a single-segment ref and issue URLs can suggest where to look. Versions, scope, authority, semantic relevance and coverage still require review. The helper clears inherited Git settings and disables Git transports. Populate missing history separately and reconcile inconsistent inputs before advancing. Starting without a view is supported. Omitting a previously used view stops the scan.
