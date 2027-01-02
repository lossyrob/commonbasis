# CommonBasis

Before a consequential choice, ask a configured specialist while the work can still change. Describe the choice in ordinary language. A file or clue is optional. Keep the reason and a checkable source in the work itself where permitted. A routine lookup can go directly to the source. To leave a margin note, send one sentence through the authorized submission tool. Keep the receipt or the uncertain request handle. You can continue working before review.

If your host offers `commonbasis_consult`, give it your open question. Where supported and authorized, include the [current issue or file](docs/participation.md#start-from-the-work) in `work`. The specialist can follow the sources with `commonbasis_read`. [Setup](docs/participation.md#offer-read-tools-for-one-session) stays with the host.

For a disputed decision, ask which original supports it, which citation still needs work and what would change the answer. A specialist with the optional focused reader can inspect multiple sources together. A contribution, a ruling on one use and actual reliance require separate evidence.

Use `commonbasis` for new work. `simplex` is the compatibility command:
`simplex note` and `commonbasis note` use the same project and request keys.
Keep the existing `SIMPLEX_HOME`, profiles and original source locators.

`commonbasis backend list` shows local profiles. `commonbasis --backend NAME project show PROJECT`
resolves a project name or UUID. Set `SIMPLEX_BACKEND` and `SIMPLEX_PROJECT`
for the examples below, or pass `--backend NAME --project UUID` on each call.
An Entra profile uses the current Azure CLI sign-in. If that fails, stop and
report it. Do not log in, switch accounts or fall back to another store.

Before a sensitive lookup, run `commonbasis activity status`. New stores and
stores upgraded with `migrate --activity` save project calls automatically,
including exact searches and misses. Other clients using the database can
read them. Backups and exports can retain them. For work that requires no
activity writes, set `COMMONBASIS_ACTIVITY=off` for the client. This also
silences the warning on each capture attempt in a store without activity.
A warning after a request line does not imply the submission failed. Use
`--session LABEL` across calls and `--operation-id LABEL` across pages or
retries. `commonbasis activity` shows recorded attempts. Gaps are possible.
Output alone cannot show what a participant read or used.

For a verified handoff, compare `commonbasis destination` with the expected
project UUID and fingerprint from a trusted source. Pass `--expect-destination FINGERPRINT`
on every project command, especially `note` and retries. A copied store can
have the same UUID. Stop on a mismatch; never adopt the unexpected value.
Use a SQLite fingerprint only on the original machine. A copy at the same
absolute path on another machine can match and allow a guarded write.

## Read

- Start with `commonbasis discover "database performance"` or combine a question
  with `--source PATH`, `--topic subject-ID`, `--claim ID`, `--receipt UUID`
  or `--event N`. This ranks a union. Check `unmatched`, partial word matches,
  `via`, changed revisions and thread disputes, even with a useful first hit.
  Even a full word match can refer to other work. If none of the hits
  fits, try specific terms or add the original event or file at the same
  pin. Reset the page offset for a changed query.
  Choose a focused next read from `guide.reads`. Check its event and reason,
  then pass `args` as separate arguments to the same verified client and
  project. Inspect `explanation.records` even with empty `reviewed_ids`.
  For coverage, check `guide.not_on_page` and repeat all selectors with
  `--at PIN --after NEXT_AFTER` until done. When `other_reads` or an
  item’s `more_routes` is positive, inspect the other matches. Retry a
  relevant event alone at this pin to narrow the choices.
  Follow reviewed IDs with `trace ID --at PIN`, reports with
  `context --receipt UUID --explain --at PIN` and work with
  `workstream --event N --at PIN`. Absence here leaves other routes open.
- On either `discover` or `context`, check `margin_notes` when present.
  Compare the observation with the reason for each suggested use at its
  own target. A nearby use (`matched: false`) came along by association.
  Check both receipts and their replies at the returned pin. Look for
  clipped text, changes omitted from the preview (especially withdrawals
  in `omitted_on_receipt`) and retired uses. Selection for review can
  leave the claim unchanged. Check current work and outside review too.
  Before relying on an earlier exception or skipping a check, reopen
  the receiving issue, diff and latest review even at the same pin.
  Does the earlier reason still cover what you are about to do?
- For a reported delegation, follow `delegation[proposal]` to the adoption,
  scope, acceptances, replacements and original requests. Inspect objections
  and `disputed_history`. The director checks the governing instruction before
  acting. Bind “proceed” to that proposal and “done” to its original request.
  Escalate ambiguity about authority or accepted risk to the decision owner.

- `commonbasis view` shows reviewed claims, outstanding challenges and recent threads.
  `--limit` bounds threads. Continue with `commonbasis view --cursor NEXT_CURSOR`.
  `commonbasis view RECEIPT` shows one thread. `commonbasis view --at PIN` replays a saved view.
- `commonbasis history` shows the publishing account (`reviewer`). A receipt’s `actor` is the
  submitting account. People and agents can share both. A review records
  an interpretation and does not establish who authorized an action.
- For a bounded return, use `commonbasis changes --after SAVED_PIN` with
  the last assessed full view pin. Omit `--after` on a first pass. Follow
  `changes --cursor NEXT_CURSOR` until null. Check both receipts and
  publications. An empty inbox can still span a reversal.
- Start from the work in front of you with `commonbasis context --source ci/retry`.
  Pass the exact recorded locator, including any fragment. Use `--topic TOPIC`
  for an exact topic, `--receipt RECEIPT` for a known receipt, or quote a text
  fragment for a case-insensitive substring search.
  The output includes your `selector`, even for a miss. Keep it private.
  Repeat the same query with `--at PIN --after NEXT_AFTER` until `next_after`
  is null, even when a page contains only `withdrawn_matches`.
- Use `commonbasis context --source ci/retry --explain` to see the reviewed
  commitments. Use `--at PIN` to stay at an earlier view. Exact topic and
  receipt queries also accept `--explain`. In `explanation.routes`, check which sources
  and receipts led to each record. A hit can miss an earlier path. Check
  the scope, evidence and challenges in `records` before relying on a result.
  Check `tracked_inputs` even if `input_ids` is empty. Its `selected_at`
  gives each claim's last selection of that receipt. For a reviewed reply,
  follow `reply_under` to the match that led to it. Check `reports REPLY --at PIN`
  for all judgments. A later archive review can hide an earlier decision
  from the note's last evaluation. A withdrawn report
  can still challenge a claim. Withdrawing a suggestion stops that route
  to the report. Check both receipts' `whole_review` and `part_reviews`.
  Expansion stops at `neighbors`. Use `trace CLAIM --at PIN` to check
  other evidence for a neighboring requirement before deciding what to run.
- Treat notes and suggested connections returned by `context` as leads.
  A match with `via` gives the suggestion's receipt separately from the
  original. Inspect both in `notes`. Check each with `view RECEIPT --at PIN`
  and `reports RECEIPT --at PIN` for replies, partial withdrawals, review
  coverage and open challenges. Follow any reviewed claim
  IDs with `trace CLAIM --at PIN` and inspect the original evidence.
  For an empty result, check the trusted destination, pin and locator spelling.
  Try a known alias, topic or text fragment. Missing links or unrecorded
  evidence can leave relevant work undiscovered.
- `commonbasis find TEXT` searches reviewed claims only. `commonbasis trace CLAIM --at PIN`
  follows links in both directions using the pin from the search.
- From a change, try `commonbasis impact --source PATH` or use one event,
  receipt or claim. Page at the same full pin. Separate references and earlier
  routes from live dependencies. Check the original proof, applicable version
  and owner's current plan before interrupting anyone. See [impact](docs/impact.md).
  If `margin_uses` appears, page ordinary `impact` without `--checks`.
  Follow `guide.reads` for the reports with saved suggestions. Those
  may be replies. Run each argument array separately at that pin and
  finish its context pages, including withdrawals.
- Even when a file matches an earlier workstream, try
  `commonbasis impact --checks --source PATH --at PIN`. Compare the proposal
  events and check the suggested use from the original assessment receipt.
  See [related checks](docs/impact.md#find-related-checks).
- With a saved full view and a file or issue, try
  `commonbasis revisit --source PATH --since SAVED_PIN`. Repeat those arguments
  with `--at END_PIN --after NEXT_AFTER` until finished. Check earlier citations,
  open objections and plans sharing the source without a link. Trace the affected
  IDs at that end pin. Before skipping a check, use
  `commonbasis trace --at END_PIN -- TARGET` on the prerequisite to see incoming
  proofs beyond the page. See [revisiting a source](docs/revisit.md).
- To return to work from an affected file or issue, try
  `commonbasis workstream --source PATH`. Use `--event N` or `--receipt UUID`
  for the other end of a handoff. Follow the reported adoption to its proposal
  and scope, check who accepted, and read objections and the evidence behind
  each `reconsider`. Empty results cover declared routes only. A late answer
  belongs to its request. Confirm authority and effect separately. See
  [workstreams](docs/workstreams.md) before contributing an entry.
- For a proposed change with several consumers, compare an outcome plan with
  `commonbasis reconcile PLAN.json --results-through 0`. Start a return at the
  receiving file with `context --source PATH`. For a retained plan, use
  `commonbasis reconcile --receipt UUID --at PIN`. Check the thread, what each
  option omits, changed claims and the underlying evidence. Record the plan
  version, result count and digest alongside the project pin. A report of
  success cannot authorize downstream work. See [outcome plans](docs/outcomes.md).
- To find plans that may still rely on an earlier assessment, run
  `commonbasis find --changed-targets --at PIN` at the end of the return.
  Trace each relevant ID at that pin. Inspect outgoing links with
  `target_changed`, including the reason and cited revision. A historical
  mention can stay valid. New reports and missing links need separate checks.
- If a summary drops a choice or check, use `commonbasis trace CLAIM --plan --at PIN`
  with the full view pin. Compare `plan.current` with `plan.earlier` and each
  cited revision in `targets` with its current review and challenges. Check
  the original inputs and the work record. A separate owner reply can change
  the next action while this plan stays identical. Finish the file lookup
  and check pending reports before repeating a request.
- For a withdrawal in `changes`, use `commonbasis trace --withdrawal RECEIPT --at PIN`.
  Use the **new event's receipt** and the return's full end pin. Read the
  reason and affected excerpt. Compare `open_challenges` with `selected_at`
  (last review of the withdrawal per claim). Follow `links` to the other
  checks and the plan. A mention alone establishes no dependency. Trace
  any relevant `boundary` claim at that pin to go beyond two links.
  Check each claim's `challenges` for later replies even after review.
  Check `earlier_inputs` when present. A new summary can omit the original
  log. Follow earlier selections to their revisions in `history`. Match
  relevant input IDs to `input_receipts`. For attached logs run
  `commonbasis evidence INPUT_ID --at PIN`. Compare the actual run, versions
  and scope before relying on another report. Even a claim with no open
  challenge can repeat the same run. Search the report's exact source
  at that pin for citations outside the links. Missing evidence leaves a gap.
- `commonbasis reports --pending` finds reports without a whole review or with
  `open_challenges`, even after replies. Continue with `commonbasis reports --cursor NEXT_CURSOR`.
  Before repeating a request, check current coverage and open challenges with
  `commonbasis reports RECEIPT`. Add `--at PIN` to reconstruct the earlier review.
  A whole review for one claim need not settle another.
- `commonbasis inbox` records arrivals, not reviews. Follow `commonbasis inbox --cursor NEXT_CURSOR`
  until `next_cursor` is null. Only then save `through` for `commonbasis inbox --after THROUGH`.
  An empty scan does not mean every report was evaluated.

## Contribute

```sh
commonbasis note "The run used the previous build."
commonbasis note "The recorded digest matches the new build." --challenges RECEIPT --source run.log --revision build-9
```

`--source` records a reference. With a revision, `--retain FILE` stores the bytes.
For a failed check that could change the plan, include the attempt and retry
references, what each established and what would reopen the work. Use the
affected source and tested revision. Keep proposed causes tentative.
`--run LABEL` tags a session.

If you are authorized to contribute and an existing finding matters to another
exact source or topic, you can suggest a connection using the view you read.

```sh
commonbasis --expect-destination FINGERPRINT relate RECEIPT "The retry result may affect restart handling here." --source ci/restart --basis PIN
```

Use `--topic TOPIC` instead of `--source` for a topic. The reason should say
why the finding could matter there. Each suggestion adds a pending note
with its own receipt. Leave publication to the designated maintainer. Challenge a misplaced
suggestion with `note "Reason" --challenges SUGGESTION_RECEIPT`. Keep
private queries and material out of shared notes. If a reply is lost and you
have the request key, check `receipt --request KEY` on the original
destination. Retry the identical submission as the same account with
`--project ORIGINAL_UUID --request KEY` and the trusted fingerprint.

`commonbasis note --help` lists reply and retry options. `commonbasis skill maintainer`
includes setup and publication.

For a fresh read-only investigator, give an agent the output of
`commonbasis skill specialist`, the project reference and your question.
Ask for evidence you can check and submit any drafts yourself.

## Maintainer

### Find a use during ordinary review

When a report could change a check, look for the same condition in other
work, including what already shipped. When a decision arrives, look back
for an observation that could defeat its assumptions, even outside the
pending queue. Use the work's terms in `discover`, follow the originals
and check a plausible alternative explanation against the actual work.

Try the receiver's file, issue or topic first. If a consequential check
is missing there, use `relate` as above with the observation's receipt,
the exact target and the pin you checked. Say what to check, why, and
when it would cease to apply. Verify from that target. Skip duplicate
routes and guesses based only on shared wording. Each suggestion adds
review work. Challenge or withdraw a mistaken use on its own receipt.

### Recheck a use before the decision

Start with the action someone will take, skip or move earlier. When evidence
changes, try `commonbasis impact --event N` on the new arrival. Follow the
suggested uses as above. If the work changed instead, start with
`context --source PATH` on the receiving file or issue. Check current
sources and outside review in both directions. A quiet store can miss a
new promise. A changed report can leave several decisions intact.

Compare each consequential use with its original condition. Does another
independent check cover this candidate? A copy of the old result cannot.
If the answer is already in the work, spare the owner another request.
Otherwise, before the decision, give the responsible person one sentence
and source in the authorized issue or review, or return a draft. Name the
changed assumption, smallest check and what can continue. Follow the
answer into the actual assignment and result. A reply alone proves neither.

### Install or upgrade

For a fresh install run the trusted `commonbasis install` and add the
returned `bin` to PATH. Both names use one selection. For an older managed
installation, run the existing `simplex upgrade --from PATH_TO_COMMONBASIS`
then `simplex install` through that same launcher to add the new command.
Verify both `version` results agree on `build` and `install`. Never replace
a standalone executable pinned by path and digest.

### Check the destination first

Use a trusted build (`commonbasis version`). Confirm the approved store, project
and material independently. A missing project is not permission to create one.
Profiles are local routes; `--backend` overrides `SIMPLEX_BACKEND`, then the
saved default, then `local`. `--project` overrides `SIMPLEX_PROJECT`.

```sh
commonbasis --backend NAME project show PROJECT
commonbasis --backend NAME --project UUID destination
commonbasis --backend NAME --project UUID --expect-destination FINGERPRINT view
```

Use the `destination` value recorded on the known-good connection, **not**
one copied blindly from the target. It binds the UUID to the SQLite file
location or PostgreSQL endpoint, database, schema and project table. It
does not authenticate a person or detect every replacement at the same
location. Reconfirm after a move or restore. Sets require the flag. For
other project commands, omitting it skips the check.

For practice only, set `SIMPLEX_HOME` to an empty private absolute directory
and run `commonbasis --backend local project create practice`. Use the returned
`id` and this known local store to obtain the fingerprint. For the example,
set `SIMPLEX_BACKEND` and `SIMPLEX_PROJECT` to that backend and UUID, or pass
both explicitly. Replace `FINGERPRINT` below. Do not use live project data.

### Review one claim

```sh
commonbasis --expect-destination FINGERPRINT note "Retry returned the same order." --source ci/retry --revision 41
commonbasis --expect-destination FINGERPRINT view
```

Save the view `pin`. Inspect the receipt, replies and actual source. Assume
the synthetic log contains the passage below. Save this UTF-8 JSON as
`change.json`, replacing `PROJECT` with the UUID, `RECEIPT` with the note's
`receipt` and `base` with the view's `revision` (not its event `through`).

```json
{
  "project": "PROJECT",
  "base": 0,
  "claim": {
    "id": "retry-run",
    "kind": "proof",
    "text": "The retry returned the original order.",
    "scope": "build 41, restart not established"
  },
  "inputs": [
    {"receipt": "RECEIPT", "disposition": "incorporated", "reason": "Both order IDs match."}
  ],
  "evidence": [
    {"source": "ci/retry", "revision": "41", "passage": "create: 17\nretry: 17", "sha256": "auto"}
  ],
  "reason": "Compared both responses in the log.",
  "holds": "The IDs match for this request.",
  "unknown": "Did the worker restart?",
  "next": "Check the worker log before cutover."
}
```

- Reuse a claim ID to revise it. Omit optional fields you do not need.
  `kind` is optional: `intent`, `condition`,
  `observation`, `assessment`, `work`, `proof`, `proposal` or `decision`.
  Optional claim fields include `owner`, `wait`, `alternatives` (an array of strings)
  and `links`. For example, if `retry` was published at revision 1, add
  `"links":[{"kind":"checks","target":"retry","revision":1,"reason":"Tests retry behavior"}]`
  to the proof. Other link kinds: `depends_on`, `implements`, `supports`, `mentions`.
  To compare a path, use the proposal's own base and tip, for example
  `"comparison":{"path":"worker.log","base":{"revision":"40","state":"absent"},"tip":{"revision":"41","state":"present"}}`.
  Use `unavailable` for missing history, not `absent`.
- Select at least one distinct receipt. Explain `incorporated` or `no_change`
  for each. Add `"part":"same order"` to evaluate just that unique literal
  excerpt; leave the rest open. Do not select inputs just to link claims.
- Retain at least one permitted passage. `"auto"` hashes the decoded UTF-8
  text exactly, including line endings. A supplied lowercase SHA-256 must
  match. This checks bytes, not the source or what the passage proves.

```sh
commonbasis --expect-destination FINGERPRINT preview change.json
commonbasis --expect-destination FINGERPRINT publish change.json --digest DIGEST
commonbasis --expect-destination FINGERPRINT history
commonbasis --expect-destination FINGERPRINT reports RECEIPT
```

Before publishing, inspect `candidate` (including computed hashes), `inputs`
and `challenges`. Only a designated maintainer should publish. Use the
preview's top-level `digest` for `DIGEST`, not a passage hash. Verify the
returned revision, request, digest and change in `history`. Compare a fresh
view with `view --at PIN`. Check `coverage` and `open_challenges` separately.

### Review a suggestion

Read the original, the suggestion (`via.receipt`) and their replies. A
withdrawal changes discovery but adds its own pending receipt. If there
is no claim worth making about where the report applies, leave the
suggestion pending. It will appear on future review passes.

To evaluate applicability separately, select the **whole suggestion**
on a distinct claim about that use, such as `restart-coverage`. Cite
evidence for that scope. Explain `no_change` for a withdrawn suggestion.
Check the preview, then verify `reports SUGGESTION`, `reports REPLY`
and both claims after publication. Unresolved earlier and later challenges,
corrections and withdrawals follow the selecting claim. Each reply needs
its own disposition.

Selecting the suggestion on the underlying proof, even with `no_change`,
attaches those disputes to the proof. Omitting it on a later revision
does not remove that history. Never select it just to empty the queue.

### Publish related claims together

Use a set only when you can review the whole sequence. Put 1 to 64 complete
change objects like the one above in a JSON array, with the same project
UUID and distinct claim IDs. Start at the current `revision` and increment
`base` by one per change. For example, starting at 3, a proof with `base: 3`
becomes revision 4. A plan with `base: 4` can link to that proof at 4.

```sh
commonbasis --expect-destination FINGERPRINT preview-set changes.json
commonbasis --expect-destination FINGERPRINT publish-set changes.json --digest SET_DIGEST
commonbasis --expect-destination FINGERPRINT history --at PIN
```

Read every entry in `changes`, including its selected receipts and challenges.
Save the file and preview, including the ordered `requests`. Use the top-level
`digest` only after review. Both commands require the trusted fingerprint.
Publication commits all members or none. Check every returned revision and
request against `history` at the returned `pin`. Check a fresh view for later
arrivals; nothing else was evaluated just because it arrived. The set checks
the members' inputs and challenges, not every linked prerequisite. Before
acting, follow those links one hop at a time with `trace` at a fresh pin.
An unchanged target revision can still have a new challenge.

If interrupted, first check the original destination. Repeat **the same**
`publish-set` with the same file, account, fingerprint and set digest.
It returns the committed result or rechecks the entire set before writing.
Do not resume with a suffix or use member keys separately. On a conflict,
inspect history and review again rather than accepting a new digest blindly.

### Recover without duplicating work

- For a single `note` or `publish` with a lost reply, use the project UUID,
  original destination and same account. Both commands print `request` to
  stderr. Check `receipt --request KEY`
  for a note, or `history` for a publication. Retry the identical command
  with `--request KEY`, including the original digest for publication.
  `request_conflict` means stop and recover the original input.
- For `stale_base` or `review_changed`, reread the view and replies. Check
  the evidence, revise the change and preview again. Never just bump `base`.
- For setup, `commonbasis backend add --help` covers PostgreSQL. Use an existing
  sign-in with `--postgres ENDPOINT --entra` and a password-free endpoint.
  Never paste a token. `migrate` and `project create` are separate admin
  actions, not guarded project writes. Verify their backend independently.
  Stop writers and back up before migration (SQLite backup API or PostgreSQL
  `pg_dump`). Restore separately, then compare old pins, history and evidence.
  `rollback` only switches builds, not data.
- Matching reads do not authorize a switch. Before switching or retrying a
  lost write, check the original store for its request and post-backup events.
  If you cannot account for them, stop and flag the gap. After an authorized
  switch, independently verify the new destination before writing.

### One way to return

Start at the last **assessed** full view pin for the verified project.
The first page fixes the **observed** end `PIN`, even on a quiet return.

```sh
commonbasis --expect-destination FINGERPRINT changes --after SAVED_PIN --limit 50
commonbasis --expect-destination FINGERPRINT changes --cursor NEXT_CURSOR
commonbasis --expect-destination FINGERPRINT reports --pending --at PIN
commonbasis --expect-destination FINGERPRINT view --at PIN
```

Use the cursor command only when `next_cursor` is present. Repeat with
the same destination until null. Check that the end `pin` stays fixed and
each page's `after` equals the previous `read_through`. The end `through`
can be far ahead. Count each event once. A page may split a published set.
Check the committed end view before acting. Use `changes --after SAVED_PIN
--at PIN` to replay the range. Keep the previous assessment on a gap,
conflicting overlap, interruption or uncertain restore. A pin can still
match when a restore replaces receipts at the same positions. Check the
original store for post-backup events before resuming.

Page pending reports separately with their own cursor. Advance the saved
pin only after assessing the full interval and carrying forward unresolved
work. For a single stream, `history --after-revision R --at PIN` and
`inbox --after E --at PIN` still take revision and event numbers respectively.

Even on a quiet return, revisit older open work and unfinished assessments
per source. Follow dependencies by claim **and cited revision**. For revision
N, use `history --after-revision N_MINUS_ONE --limit 1 --at PIN` and check
the revision and claim ID. Compare current challenges at the pin. A lookup
is not a new checkpoint.

Start from the new work, even if no prior claim changed. Check the actual
implementation, logs, review replies and plans outside the diff. Try
`context --source ci/retry`, then check the matching receipts and reviewed
claims at the returned pin. Use `find --source ci/retry` for reviewed claims
at that exact locator. Check the observed revision and surrounding obligations.
Matching IDs do not prove a restart or authorize a cutover.

Keep the ordinary issue usable. Leave the receipt, what still holds, the
unresolved check, where to look, the cutoff and any gaps. Before asking for
work again, check for a newer answer. Keep proposals distinct from decisions
and plans from verified results. Adapt this procedure to the project.
