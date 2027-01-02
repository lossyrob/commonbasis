# Discover project context

A handoff says “proceed”. Which version did the person agree to? A later note says “done”. What did it answer? Start with the question or something you already have. You do not need to guess the maintainer's filing system.

Already have a file or issue and a saved view? [Revisit the source](revisit.md) to check what changed, including decisions that dropped the citation.

On the [verified project](cli.md), check `commonbasis activity status` before searching. Exact questions and selectors, including misses, can reach other clients and backups. Use the original locator, including any fragment. Substitute your own project values.

```sh
commonbasis discover "Who can integrate this change?"
commonbasis discover "merge delegation" --source issue/7
commonbasis discover --topic subject-integration-authority
commonbasis discover --event 143
commonbasis discover --claim decision --receipt UUID --limit 5
commonbasis discover --claim decision --receipt UUID --limit 5 --at PIN --after NEXT_AFTER
```

**Read the result as a union.** A full page can leave a starting point in `unmatched`. A question can match just one word. Check `matched_terms` against `term_count`. If no record contains every retained word, `unmatched` includes `all_terms_in_one_record`. A miss means this search found no route. Try another expression or the original project artifacts.

**If the results are about the wrong work**, change the starting point. In [one return](https://github.com/lossyrob/commonbasis/issues/198#issuecomment-8139057760), “Can we still proceed?” matched all the words in 11 unrelated notes. The guide could only suggest checks on those notes. At the original pin, “Who can compare importers?” found the proposal. Adding its event to the generic question or starting from the design file also worked. For a new query, start again on page one. A complete word match alone says nothing about relevance.

Use the returned full `pin` for every follow-up. Repeat all inputs at that pin with `--after` set to `next_after` until null. This number counts ranked items, not project events. A page defaults to 12 results, up to 50. Replaying an offset requires the same query and client ranking rules. A project pin fixes the evidence, not the software.

## Read a margin note

Suppose a report on a test log says a retry reused a cached build. A maintainer connects it to `issue/7` because the proposed restart check uses that same runner. From `commonbasis discover --source issue/7 --limit 1` or `commonbasis context --source issue/7`, a hit on that suggestion now brings the observation, the reason to check the runner and a later correction together, even if the original would fall on a different page.

When a suggestion appears on the page, `margin_notes.notes` groups its `observation` with the proposed `uses` on **this page**. Discovery also includes matching suggestions behind a visible `via` route or at the root of a displayed reply’s thread. A reply can match more words than the suggestion and rank above it. A page can still omit routes. Check the target. In discovery, `matched` can mean as little as one search word. False means a nearby suggestion. Direct hits stand on their own. A whole withdrawal of either endpoint puts that route in `margin_notes.retired` with both receipt IDs. Other routes can survive.

Read each side separately. `review` records whether a reviewer selected the whole receipt at least once (`whole_selected`), only excerpts (`parts_only`) or neither (`unreviewed`). Selection can include a decision to make no change. `thread_changes` shows the latest challenge, correction and withdrawal in that thread, including replies to replies. Check the exact parent and part. A change marked `withdrawn` was itself withdrawn in full, even if its retraction is outside the preview. `other_changes` counts earlier entries of those kinds. When any of those omitted entries address this receipt directly, `omitted_on_receipt` counts them by kind. For example, a withdrawn objection can hide an earlier partial withdrawal of the use itself. Read that withdrawal before relying on the use. Corroborations are in the full thread.

Use `context --receipt UUID --explain --at PIN` for each side, especially when changes are omitted or `clipped` signals that text or attribution exceeded 180 characters. Read [the original and review history](cli.md#find-contributions-while-you-work) and check the receiving work itself. Outside review can change the answer at the same project pin.

## Choose the next read

A reader asking “Can we still proceed?” may need both the limits on the work and the record of who accepted it. In [one return](https://github.com/lossyrob/commonbasis/discussions/193#discussioncomment-20817033) the reviewed limits ranked 41st. A receipt on page one already led there.

Use `guide.reads` to choose a specific check. Each step names a visible `event`, an `action`, the reason (`why`) and an argument array (`args`) with the full pin. Nothing runs automatically. Pick the step that answers the missing part of your question. Reuse a result you already have at this pin.

| Missing information | Action | Where to look |
| --- | --- | --- |
| Who accepted this version and what remains uncertain? | `workstream` | Match the proposal in `entries` to its `delegation`, then compare `checks` and objections in `streams`. Confirm the actual instruction. |
| What else was said about this report? | `explain` | Look through `notes`, `withdrawn_matches` and `explanation.routes`. Follow the routes into `explanation.records` even if `reviewed_ids` is empty. Continue at `next_after` when present. |
| What supports this decision? | `trace` | Inspect the focused claim in `records`, its scope, inputs and challenges. Check the versions of incoming and outgoing links. |
| How do I reach a review with an oversized or unsuitable argument? | `history` | Read the single publication by revision. The ID is already in the discovery item. |

For example, from the first item of `discover "Can we still proceed?" --event 143 --limit 1`, choose the workstream step for acceptance and the explanation step for a pending connection. An example using a verified Python client wrapper that forwards individual arguments to the same executable, backend and project:

```python
page = read("discover", "Can we still proceed?", "--event", "143", "--limit", "1")
for step in page["guide"]["reads"]:
    if step["event"] == 143 and step["action"] in ("workstream", "explain"):
        result = read(*step["args"])
        assert result["pin"] == page["pin"]
```

Treat IDs as data. Keep the arguments separate, including any `--` before an ID. Never join them into shell text. The [two-client exercise](../tests/guided.py) follows both steps after a withdrawal. The earlier pin still shows the connection. At the new pin the withdrawal is visible and the subject no longer appears through that route.

**How much did this page cover?** `guide.not_on_page` lists exact selectors and complete word coverage found elsewhere but absent here. For example, `all_terms_in_one_record` there means some other page has a complete word match. The same label in `unmatched` means there is none in the search. Inspect each item's own words and routes. A quiet guide leaves other starting points open.

The guide offers at most five reads per page. It considers a review, a workstream and a receipt separately. It can add a second review or stream, preferring a different match and otherwise taking another exact hit. Each stream gets one representative. For explanation it favors exact receipts, breaking ties by disputes or withdrawals, then live suggestions, then replies. When space remains, a separate exact receipt with a live suggestion can get a second explanation if the first had none. `other_reads` counts additional distinct workstreams, reviews and receipt explanations on this page. It excludes later pages and other possible investigations. An optional `suggestion` is the event of a connection to inspect, possibly outside this page. Check for other suggestions and objections. A newer suggestion need not replace an older one.

The guide uses the existing scan. It leaves ranking and pagination unchanged. Activity records the offered actions and event references separately from calls the reader actually makes. Neither proves reliance.

## Check the route

An item carries a project `event` and a reviewed claim ID or report receipt. The `actor` is the publishing or submitting account. Reviewed items show `claim_scope` beside the excerpt, uncertainty and next check. These previews are clipped after 180 characters. Read the original before relying on one. A selected report is still its author's account, even if a reviewer used it.

| What surfaced | How to verify it at the same pin |
| --- | --- |
| Reviewed claim | `trace ID --at PIN` gives the scope, grounds, named links and challenges. Use `history --at PIN` for the published change and its reviewer. |
| Report, reply or suggestion | `context --receipt UUID --explain --at PIN` gives the thread and selected inputs. Check `reports UUID --at PIN` for whole or partial judgments and their dispositions. |
| Workstream | `workstream --event N --at PIN` gives proposals, reported decisions, objections and checks. Compare the requested revision and later amendments. |
| File or issue | `context --source LOCATOR --explain --at PIN` distinguishes direct citations, selected receipts, replies and related records. Finish every page. |

`exact` lists starting fields. A source can be cited directly in current evidence, recorded on a note or suggested for another receipt. A locator naming a missing or later receipt remains an ordinary source. A topic can name a pending suggestion or the same reviewed `subject-…` ID. A shared name makes the connection visible without making the suggestion reviewed. Use a reasoned `mentions` link at a specific revision to record a reviewed navigation route.

Follow each `via` from `from_event` to the displayed item. Ranking uses all routes. At most six examples are shown per item, keeping the strongest reasons when there are more. `more_routes` counts omitted reasons. There can be additional connections outside the search.

**When a check is missing**, inspect other items and their stream IDs. For example, a dispute on one report can take the last explanation slot while another report leads to a reviewed limit. Retry the other item's event alone with `discover --event N --at PIN`, or use its receipt directly. Likewise, if a comparison hint points to a revision outside the six displayed routes, retry the original publication event alone at that pin. Check the actual revision in history. A guide is a selection of leads, never an inventory.

- `selected_input` leads from a receipt to the current record. `reviewed_in` goes back to an input. The revision is that claim's last selection of the receipt. If `changed`, a later review replaced the claim. Check the selected part and disposition. A reviewer can decline a suggested change.
- `input_thread` means a member of the same thread was selected. Follow `input_event`. For a report, `latest_reply` names the newest reply anywhere in the thread. For a reviewed item it gives the newest reply across the threads of the claim's current and earlier inputs. Use `context --receipt UUID --explain --at PIN` on the inputs or locate that event in `changes`. Even a corroboration on a later page can narrow an earlier answer. A thread dispute flags a challenge, correction or withdrawal anywhere under the original, even on another part or after a repair. It is a prompt to check applicability. `withdrawn` marks a whole-receipt withdrawal.
- `suggested_here` leads from a live suggestion to its `target_event`. `suggestion_for` goes back to a suggestion, which can be withdrawn. `same_topic` joins a named subject to its suggestions. Withdrawing the connection closes that route to the original. Independent routes can still match.
- `links_to` follows a reviewed link. `linked_from` goes back to its authoring claim. The link names the target's review revision. `changed` means the target has since been reviewed again. `earlier_publication` leads from an older publication event to the current record.
- `same_thread` and `same_stream` point to other members. `named_in_check` and `check_names` connect a proposal with a claim named by a check. Use the workstream reader for borrowed checks and the actual proposal basis. An invalid workstream marker still contributes ordinary text. The diagnostic count covers the whole view.

## How the work director uses this

Start with the workstream, then look for the scope and decision owner using another route. Compare with the actual instruction and the current review requirements. Explain which proposal, acceptance and evidence you used, which action follows and which decision remains with the owner. If those accounts conflict or leave a consequential gap, ask the decision owner.

For example, in the [P6 handoff](https://github.com/lossyrob/commonbasis/discussions/193#discussioncomment-20815590), the director reads proposal 143, reported adoption 144 and acceptance 145. At 63:151 the integration topic leads to three accounts of earlier decisions. Research integration and a particular [product milestone](https://github.com/lossyrob/commonbasis/pull/180#issuecomment-8087029310) had different scopes. The [coverage change](https://github.com/lossyrob/commonbasis/pull/186#issuecomment-8098455454) needed a separate decision. With the governing instruction verified, the director can continue ordinary integration under the agreed checks. A release still needs its own direction. The project has reports of those instructions. The factory makes the call.

For “done”, follow the request event to the exact proposal and check, verify the outcome and look for changed limits. A late answer to a prototype request leaves a later deployment question open. A new passing assessment can leave a previous objection in `disputed_history`. Check who made the replacement and what it resolves. See [reconstruct a delegation](workstreams.md#reconstruct-a-delegation).

## Coverage and cost

The reader scans the pinned project event sequence in batches of 500. It searches current claim IDs, text, scope, owner, wait, alternatives, grounds, link and input reasons, evidence locators and passages, and submitted note text and locators. For a valid workstream entry the reader searches the reported author, reason, prose, check identifiers, named claims and assessment state. JSON keys, marker and numeric references do not count as words. Use the event selector for an exact entry. Attachments, superseded prose and external content are outside the word search. Earlier input selections remain discoverable. Use history for superseded wording.

Questions up to 512 bytes use lowercase whole words separated by punctuation, with [common English question words](../src/store/terms.rs) removed. There is no stemming or semantic model. Exact selectors help with short identifiers. A question with no retained words needs an exact selector. The result then has `term_count` zero and `no_search_terms` in `unmatched`. Maintained links can bridge different vocabularies. Unlinked paraphrases may still be missed. Partial word coverage alone does not expand the neighborhood.

Whole withdrawals sort last. Exact reviewed matches and explicit event or receipt matches come first, then decisions selected through exact inputs. Other exact and complete word matches precede indirect matches from a question. Suggested reports and decisions reached through matched inputs precede other neighbors and partial hits. Ties favor more exact fields, more matched terms, reviewed records and later events, in that order. The order says nothing about truth or authority.

In the [two-client exercise](../tests/discover.py) a new direct citation leaves the earlier input route visible on the next one-item page. A suggestion arrives between reads and stays outside the old pin. A later review changes a link target. Removing a suggestion keeps independent receipt recovery intact.

Run `python3 -B tests/discover_cost.py PATH_TO_RELEASE_BINARY` for a disposable SQLite comparison. One local Mac run measured the median of five new processes per query with activity enabled. A selective question over three events took 9 ms. With 10,000 extra short reports it took 77 ms and returned 1,678 bytes. Matching all 10,000 extra reports took 81 ms for the first 12 items and returned 3,510 bytes. The five calls added 8,575 and 17,180 activity detail bytes respectively, excluding indexes. Timings include client startup. Every page rescans the history and holds candidate summaries in memory. A small page bounds the number of results, not the bytes in identifiers or the cost of a scan. For known workstreams, prefer the targeted reader. These measurements do not predict shared database latency or whether anyone used a result.
