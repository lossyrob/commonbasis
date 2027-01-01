# Find the reason for a check

A report says the map index passed. Another report at a different location says the verifier opened last week’s archive. Both describe one run. A second check at the first location may concern another build entirely. Before sparing the check, ask which archive a customer can download today.

Use the [registered reader](participation.md) and start a [decision account](decision-account.md). The reading grant covers one project. Keep the private journal and caller’s beliefs with the authorized host.

## Work from the full guide

Send the decision alone. Follow the returned `account` for purposes. Keep the latest `journal` with each subsequent call. Supply the whole sealed object in a single-request host or its short reference in a registered stdio session.

```json
{"op":"consult","question":"What should we check before launching the map?"}
```

```json
{"op":"account","journal":"LATEST","read":{"route":"amendments"}}
```

**Follow each offered page.** For an account, pass the exact `next` selector as `read`. An incomplete purposes, amendments or origin walk leaves a gap. The last page closes the paging gap only for that route. An unreadable candidate keeps its own gap. Continue to later pages for the remaining records. After a failed batch, repeat the indicated `retry` with the latest journal. Restart that route at page one. On a stopped process use the last complete response. Keep earlier failures in the trail. Check `coverage.gaps` before relying. A successful lookup establishes which records matched. Open decisive originals, inspect their corrections and assess them separately.

Check the pointers too. Follow the `grounds` command in `reads` or the supplied `guide_read`. Send that object as a separate top-level request. Start at offset zero, compare each `offset` with the prior `through`, and finish at `total`. Reject repeated or missing positions, reordered pages or a changed `entry_version` or `at`. These stateless reads bind each continuation to the guide, cutoff and position. The host cannot see which replies arrived. Keep every revision even when two entries use one locator. The tool reads project records. Verify the named outside locations independently.

For planning, pass `after_purposes` as the next account read. `searched` shows which searches succeeded. Over 128 guide keys it gives the distinct key count, digest and guide read instead of repeating every key. For each distinct source the keys are `source:NAME` and `term:upkeep:source:NAME`. Standing searches also include `term:upkeep:subject:design/1`, `word:design` and `term:upkeep:word:design`. The digest covers the sorted list in the reader’s canonical JSON. A failed search stays unknown.

## Follow a lead past the preview

Choose a lead’s `related` selector from purposes, amendments or planning. Use a receipt present at this cutoff with a source name or a reported execution. A mistyped receipt, an absent lead or a note with neither key is refused. Keep the last valid journal and choose a different lead. The request looks like this.

```json
{"op":"account","journal":"LATEST","read":{"route":"origin","value":"RECEIPT","limit":8}}
```

If the receipt lookup itself fails, keep its gap and retry after restoring access to that lookup. Only a completed lookup can establish that the unconfirmed lead is absent or lacks an origin. In that case an explicit retry returns `retired_origin` with the cutoff and reason and a null total. Refresh reports these cases in `retired_origins`. The earlier failure stays in the trail. This closes only the unusable selector at that cutoff. It supplies no evidence and cannot satisfy a watch. If the receipt appears later, inspect it and complete a fresh walk.

The walk leaves out the lead itself and records already opened when it began. `previewed_before` and `screened_before` describe the trail at that point. Follow `next` with the latest journal. Opening a record between pages leaves the remaining positions intact. Start a new walk to exclude the newly opened records. Refresh compares the full matching set. A completed walk with unchanged membership needs no repeat. Restart a partial, failed or changed walk at the first page of the current cutoff. A refresh never supplies the missing pages.

After refresh, `coverage.inspect_routes` lists purposes, amendments and origin searches to inspect until you complete their explicit walks. A changed match calls for inspection. The size of the internal preview has no bearing on an unrelated action. An earlier incomplete walk or failed lookup still leaves a gap. An action that depends on the route must watch it and account for every matching record, even when that record has appeared on a page.

Check `same_execution` and `same_locator` separately. The first matches a reported issuer, project, run and attempt. A missing run cannot supply this match. The second compares exact source names across revisions. Several descriptions of one execution provide one reported origin. An unreadable candidate can have unknown flags and cannot confirm a watch. Neither flag establishes independence, freshness or relevance. Open a different original that could overturn the leading account. Check direct replies, other wording and unrecorded sources. The history sample still draws distinct reported origins. It can skip another item after a single preview of that origin.

Where this matters on return, include the same origin selector in the action’s `watch`. It checks the whole matching set including the lead and already opened records. Include a separate `{"route":"amendments"}` watch when the action depends on the configured amendment sources. Check the exact guide on [saved or portable return](decision-account.md). A changed pointer revision can matter even when the project pin is unchanged.

## Leave one reason

Compare the intended outcome with actual evidence and proposed work. Without a comparison the coverage is unknown. After `compare_work`, inspect `work.unmapped` and `work.links_without_assessment` for purposes without reports. In `adequacy` examine reported deferrals, planned work, mixed accounts and reported service separately. A deferred rollout can be justified while accessibility has no report. Verify any provision for the actual use. A missing report alone creates no obligation.

Open a dated project observation and supply its assessment. For example, record that keyboard access remains open and say why. Select that receipt to prepare a question. Supply only authorized text.

```json
{
  "op": "account",
  "journal": "LATEST",
  "read": {
    "route": "reason",
    "value": "RECEIPT",
    "question": "Can the map be used without a mouse?",
    "use": "Map launch.",
    "exception": "An independent keyboard check.",
    "reopen": "Before rollout."
  }
}
```

The `reason` identifies the original source, version, receipt, event, cutoff and attributed judgment. Inspect its exact limits. For an original with idea labels, the private `comparison` distinguishes no current comparison from an empty list of reports for an idea, and lists conflicting reported states. This context stays out of the draft. The optional `subject` defaults to `planning`. The reader offers a `draft` and a `prior` selector for related reports. Search other wording and the original source too. Check for equivalent contributions, changed uses, replies and applicable review. Correct a prior account instead when appropriate. Keep a separate sentence and source if a structured finding does not fit.

Only with a findings grant and authorization, preview the proposed interpretation on the same project at the same cutoff. Check all inherited information, the cited passage, conditions, scope and proposed exception. Confirm the actual text before using the ordinary [contribution and recovery procedure](participation.md#recover-a-participant-submission). Preserve the original request if a reply is lost. Neither reading nor drafting submits anything. A pending interpretation needs independent review.

A successor can start from the decision alone. In planning, inspect `reported_lesson`, open the full report and follow `reported_inputs.read`. Check the original, attribution, current qualifications and any later correction. Revisit an earlier omission if the task changes, even when an old tracker is quiet.

## Bounds and verification

The operator approves one complete guide of up to 131,072 canonical UTF-8 JSON bytes. Each search term still needs a word and at most 4,096 UTF-8 bytes. The first consultation shows six pointers. A guide with over 64 entries shows up to 64 per subsequent page. The catalog reader can issue up to 32 batches of 512 keys for a lookup. It checks for conflicting repeats and limits aggregate encoded reports across batches to 32 MiB. Native limits apply per call, including 512 candidate events and 512 unindexed events. A dense single lookup can still fail. Keep that gap open and try a permitted narrower route or a separately authorized history read. No automatic grant change occurs. The private trail is limited to 1 MiB. Split a large investigation into fresh questions, retaining every outstanding gap for review.

Run `python3 -B -m unittest test_discovery`. With a matching native client run `python3 -B tests/discovery_case.py CLIENT` and add `--postgres` for disposable loopback TLS. The [scripted check](../tests/discovery_case.py) uses public examples, independent profiles and a separate paged read of the original records. It measures calls and bytes for the indicated journey. It cannot establish ordinary discovery, owner use or total savings.
