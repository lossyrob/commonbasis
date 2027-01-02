# What could this change affect?

Start with one clue from the change. You don't need the plan or the name of the person deciding. On the verified [project and destination](cli.md#verify-a-project-destination), check [activity capture](activity.md) and use one exact selector.

```sh
commonbasis impact --source tests/postgres.py
commonbasis impact --source tests/postgres.py --at PIN --after NEXT_AFTER
```

You can also start at `--receipt UUID`, `--event N` (including a reply or earlier publication), or `--claim ID`. Use the first full `pin` on **every** subsequent read. Keep the selector and repeat at `next_after` until null. The default page has 10 items. Use `--limit` from 1 to 25. A revision alone omits pending arrivals.

## Recheck a margin note

Suppose a lab corrects a test matrix. Three runs that supposedly covered two import modes all used the live mode. The observations still describe those runs. Which decision needs another check?

```sh
commonbasis impact --event EVENT
commonbasis impact --event EVENT --at PIN --after NEXT_AFTER
```

1. **Find the uses.** Start from the correction's event, receipt or exact source. It can be a reply to a reply. `margin_uses` counts suggestions connected to the starting threads, including `retired` routes where either endpoint was withdrawn in full. `receipts` counts the distinct reads offered across ordinary impact pages. One receipt can lead to several uses. An objection to just one use leads back to that suggestion. It does not call the other uses into question.
2. **Read the reason.** Page without `--checks` even if the checks view is empty. A page can have no `guide.reads` yet. For each offered report event, pass `args` as separate arguments to the verified client. This opens [the observation and its uses](discovery.md#read-a-margin-note) at the same pin. Finish the context pages and read omitted replies. Check exactly what was corrected, by whom and for which version. Nearby statements can share a thread without sharing an assumption.
3. **Check the receiving work.** In the archive desk's review, the team is about to waive the missing-data test for backfill. The current importer reads missing samples as zero in that mode. The daily digest only uses the live mode, where the test still passes. Check for a separate run on today's candidate. A renamed copy of a live run leaves the backfill question open.
4. **Reach the decision in time.** If still needed, [return one consequence](maintenance-practice.md#return-one-consequence) in the authorized review or as a draft. “Before printing, check a missing sample and a genuine zero through backfill. The corrected matrix only tested live import. The daily digest can proceed.” Verify the resulting instruction and run separately. If the owner already covered it, spare the repeat.

**What if only the work changes?** When the digest later starts using backfill, its existing waiver can fail at the **same project pin**. Start at the receiving issue with `context --source PATH`, reopen the actual review and compare the new input list with the reason. Keep the earlier assessment in scope. Missing access leaves the new use open.

These reads add no graph edges or notifications. Totals and paths still describe the original impact search. A suggestion is a lead, including when disputed. Nothing here detects a change outside the store or an unrecorded use. Try the language of the receiving work in [discovery](discovery.md) and check ordinary review.

The [two-client check](../tests/impact.py) starts with a correction on a nested reply. It follows suggestions saved against two different receipts, then challenges and retires one waiver. With activity enabled the saved guide records the offered action and event. Following it is a separate query. Neither record establishes that anyone acted.

## Find related checks

An exact file match can lead to a finished proposal while another one still needs a decision. For example, a scanner might support named lookups and refreshes. A measurement of refresh alone cannot settle whether lookup needs another run.

```sh
commonbasis workstream --source jobs/scan.py
commonbasis impact --checks --source jobs/scan.py --at PIN
commonbasis workstream --event PROPOSAL --at PIN
commonbasis context --receipt ASSESSMENT_UUID --explain --at PIN
```

1. **Keep the exact answer.** The first read suggests a separate lookup in `guide.reads`, even on a hit. Each suggestion gives a reason and arguments. Choose the relevant read. Keep the verified project and destination, and pass each argument as data. Never evaluate a returned string as shell code.
2. **Compare proposals.** The second read follows the same paths as ordinary impact. It pages only checks. Live paths to checks still open or worth reconsidering come first, including suggested routes. Compare `event` (proposal version), `check`, `reported`, `reconsider` and the steps in `path`. The same check name can belong to different plans. Follow the guide once per relevant proposal to verify its reports. Stop when you have the evidence you need. Following every guide recursively can take you back to the same read.
3. **Check the use.** Find the assessment’s receipt in the workstream. From that receipt the last read can reveal a suggested use, its reason and an objection specific to that use. An event lookup for the assessment also offers this read. Look at withdrawn matches and finish the pages. Verify the original run and its exclusions before deciding to reuse it.

**What did the objection challenge?** On either impact view, `thread_objection` marks a reply in the thread. Check `objection_target.event` and `relation` for the direct target and receipt. For example, a challenge at 6 can target suggested use 5 (`suggested_use: true`) while assessment 4 stands. A correction of 6 targets the challenge itself. Look for `partial` and read the exchange with `view TARGET_UUID --at PIN`. Verify both event numbers in `threads` and inspect the reply’s wording before deciding what still holds. A single `reports TARGET_UUID --at PIN` shows only the targeted report. Check the use even when the proposal has no objections.

Keep `--checks` and the selector on every page. `total` counts reachable checks. `all_items` also counts other reachable items. When only the latter is positive, a starting point exists but no recorded path reached a check. To see other decisions or recover omitted intermediate steps, repeat without `--checks` at the same pin **from the first page**. Both modes scan the same history. A shorter page can still require a long investigation.

If you only have the changed revision, look for it in the review or handoff. Try the exact assessment URL at the same pin. Before [suggesting a connection](cli.md#suggest-another-place-to-look), check for an existing one from the receipt. State the use, its limit and what would change the answer. To correct a location, identify the earlier suggestion receipt in the replacement reason and have the submitting account withdraw the obsolete suggestion. The reference is explanatory text. A newer suggestion alone does not retire anything. Other uses of the original report can still stand.

Try [the two-proposal example](../tests/related.py) with `python3 -B tests/related.py ABSOLUTE_BINARY NEW_HOME`. Use its disposable home, local backend and project. Compare `before`, `after` and `disputed` with a one-check page. The open integration check appears via the proposed use. The objection attaches to that use while the proposal’s own objections stay empty.

## Decide whether to interrupt someone

Suppose a change shortens a CI job. The [disposable example](../tests/impact.py) leads from the driver to a restore requirement, a release plan and the checks named by a workstream. The route says why that plan is worth reading. It cannot tell you what the diff does.

1. **Check the change.** Read the driver, its caller and the exact test selection. If the only invocation of the ignored test disappears, ask where the release candidate will exercise recovery over TLS. A faster build that keeps the invocation can proceed on this evidence. An archived timing comparison only mentions recovery.
2. **Check the promise.** Follow `path` in order. Compare the recorded source revision with the changed one. For the plan use `trace --plan --at PIN -- ID`, then trace the requirement itself for other proofs. Check their original inputs. For a reported check use `workstream --event N --at PIN` with its proposal event. Read the applicable adoption, acceptances, reports, objections and alternatives. A reported observation can still merit reconsideration.
3. **Check the opportunity.** Verify the owner's actual plan and last useful time with current sources. A recorded `owner` or `wait` can be stale. A consumer needn't be the person who accepted the work. If ordinary review already covered the change, preserve its answer. Otherwise hand off the source, assumption, smallest useful check and what can continue. Leave owner or timing unknown if unverified.

A new implementation can replace a full scan when the same evidence reaches the reader in time. If it misses a withdrawal, return to the last trustworthy view, run the full read and recheck decisions that used the gap. Keep unrelated work moving. Changing who supplies a required check calls for reconciling the handoff. Accepting weaker coverage belongs with whoever retained that decision.

## When the link is missing

In a new scratch directory run `python3 -B tests/impact.py ABSOLUTE_BINARY NEW_HOME` from the checkout. This creates a disposable SQLite project. Use the printed project ID, that home as `SIMPLEX_HOME` and the local backend. Compare `impact --source workflow.yml --at PIN` at the three printed views.

- At `before` the exact lookup misses. Inspect other sources and [search](discovery.md) for the behavior or an earlier name. The plan may already exist.
- At `suggested` a contributor has linked the original report to the file with a reason. A returning reader can investigate the claim even though the link hasn't been reviewed. With permission, [suggest a location](cli.md#suggest-another-place-to-look) for an existing receipt with `relate`. If the evidence itself is new, leave a sourced observation in the [existing handoff](maintenance-practice.md#leave-a-return-checkpoint). State what relies on it, for which use and when to look again.
- At `questioned` someone challenges the suggestion. Read `reports UUID --at PIN` on the suggestion and original separately. A dispute about using the result here leaves other uses possible. Follow `thread_objection` with `impact --event N --at PIN` or inspect the thread. It records the latest non-corroborating reply in that thread, even if a review later handled it.

**Which check should you repeat?** Compare the suggestion’s reason with the assessment’s `follow_up`. If the job moves, verify that the locator still leads to the same invocation and repair the suggestion if needed. If independent evidence shows the same test runs for the same candidate before freeze, the move alone needn't reopen qualification. If coverage changes or you cannot establish continuity, verify qualification before relying on it. Each follow-up names the assessment it came from. Read the full workstream for competing accounts.

## Interpret a path

Each item gives one route to a reported check, a contribution or the latest reviewed version of a claim. The reader prefers recorded routes, then suggestions, earlier routes and references. Within each group it puts decision and work records and checks needing inspection near the front. Rank does not establish urgency, reliance, an outstanding decision or authority.

- `recorded` includes direct matches, replies, review input selections and declared links. Read `disposition` and `partial` even for a selected input. Follow `checks` and `supports` toward their target and `depends_on` and `implements` back to the referring work. Compare `cited` with `target_current`. A revision difference calls for checking scope.
- `suggested` follows a pending locator to the original receipt. `historical` can follow a previous citation, evaluation, link, superseded assessment or withdrawn suggestion. A `suggested_citation` follows an exact citation of the original report’s locator even if the report itself was never selected. A path can combine different review dates. Use an earlier full pin or [revisit](revisit.md) before attributing earlier knowledge.
- `reference` stops at a mention or a borrowed part marked as reference only. Checks follow explicit claim names, prerequisites and borrowed uses. Check the exact proposal version. Inspect `reconsider` and `reported` together. Look up `claim_event` as a publication event. The summary gives up to three adoptions, reports, disputed earlier assessments and reconsideration reasons per list alongside totals. A replaced dispute can remain in `disputed_history` without reopening the check.
- `to` identifies a receipt event, claim publication event or proposal event and zero-based check position. Check names appear alongside. Map each claim event to the reviewed item on the page or the `path_claims` dictionary for off-page claims. Long paths show the last eight steps. `omitted_steps` and `prior` indicate where to continue in the same result. `omitted_attention` points to a sample objection outside the excerpt. `omitted_reconsider` separately identifies a check with an outstanding prompt. Inspect all omitted steps and competing evidence before acting. Text excerpts stop at 160 characters.

This read scans project history through the pin on every page. It follows recorded connections, not semantic similarity or inferred ownership. Missing or malformed data, other unrecorded relationships and alternate paths remain possible. `invalid_workstream_entries` counts malformed markers project-wide. An empty result cannot clear a change.
