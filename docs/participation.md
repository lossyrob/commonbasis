# Ask before choosing and leave a useful note

**“Plan the new order worker.”** That is enough to [ask a specialist](asking.md). Before committing to a design, plan, implementation or review, the host can offer a consultation, a direct engineering lookup or a chance to decline. No contribution is required. With a [configured host](#configure-once), send one JSON object per invocation.

```json
{"op":"consult","question":"How should we plan the order worker?"}
```

Start with the project sources in `sources` and the ordered `reads`. Inspect purpose and later amendments before following words from the assignment. If offered, open `design` for recorded intentions. Follow `grounds` continuations through all relevant pages. Check the actual originals and later owner answers, including material outside the cited section. A configured location is a pointer. This tool never opens a path or URL supplied as a locator. If the project has no route, use the permitted ordinary sources and name what is missing.

For a consequential choice the specialist can [keep a decision account](decision-account.md). A short preview separates clipping of the quote from other qualifications outside the excerpt. Its standing may be unchecked. Use the pinned original and linked reads before relying.

**Already have the issue or file?** [Start from the work](#start-from-the-work). A literal lookup can return a note on your issue while missing a suggestion about that very issue.

For a direct lookup, use the exact locator when you have one or try different words.

```json
{"op":"locate","source":"docs/purpose.md#scope"}
{"op":"search","words":"recovery dispatch"}
```

* `locate` matches the source of a plain note or a structured upkeep finding exactly, including punctuation and fragments. **It does not follow a saved suggestion to its target.** Use the work lookup below or native `context` for that. `search` looks for any catalog word. Check `saved_name` separately from the words in `matched`. Follow the supplied `ask` to open that saved question.
* `original` opens a single receipt. `open` investigates linked history including reviews, forks and objections. A broad linked investigation can fail while the precise input remains available. `claim` reads publication history for one ID. Inspect its input receipts for later challenges.
* Follow the returned continuation verbatim to keep the same cutoff. Pages show six leads, with a limit of 512 candidate events per catalog call and 512 unindexed events. A gap or unknown total needs a narrower investigation, a different route or an authorized rebuild. When offered, the [history read](design-knowledge.md#resume-a-large-investigation) can continue beyond either limit. An empty page alone cannot settle the choice.

## Start from the work

Ask **“Can we skip the clean startup check?”** Give the [specialist](asking.md) the issue page or the file and revision you’re working on. The specialist verifies the project and work with you or the authorized workspace, then passes that context to the registered reader. Each example is a separate request. With the read-only [stdio tools](#offer-read-tools-for-one-session), give `commonbasis_consult` the same `question` and optional `work` fields directly, omitting `op`. For follow-ups pass each complete read as a JSON string in `commonbasis_read`’s `request`.

```json
{"op":"consult","question":"Can we skip the clean startup check?","work":{"issue":"https://github.com/example/orders/issues/7"}}
{"op":"consult","question":"What did this check cover?","work":{"file":"ops/overnight.log#startup","revision":"r7"}}
```

1. **Check the starting point.** Compare `work.project`, `repository` and `requested` with the actual work. Read the purpose and amendments. Then inspect **every** `work.routes` entry at the returned `at`. An approved issue convention adds a separate `scoped alternative` even if the literal source matched. A file stays literal, fragment included. Compare each `direct` receipt’s revision with the requested one. A suggested use names no target revision.
2. **Check both sides.** In [`margin_notes`](discovery.md#read-a-margin-note), compare the observation with each proposed use, its target, review and thread changes. Check retired suggestions too. Follow the `original` and `open` reads for **both** receipts. Follow `open`’s linked reads for complete replies, especially on clipping, partial withdrawals or omitted changes. Check `gaps` and `later`. Follow each `work-context` continuation unchanged for the next six source hits at that pin. `locate` pages separately. The optional decision account has its own inputs. Bring decisive work evidence into the decision explicitly.
3. **Return a check while it can change the decision.** For example, “Keep the clean startup test. The overnight log at r7 shows a successful start. The cache log at r8 limits that run to a warm restart. Reconsider after a run on the same build with an empty cache.” This judgment belongs to the specialist and owner. The reader supplies leads. Check the current issue and replies again even at the same project pin.

**An unavailable route leaves a gap.** An older client can pass a question-only exercise and return direct notes but omit the details of a saved use. The reader flags that page as unavailable and keeps the rest of the consultation. Check the originals and the matching native build before relying. During setup try a known suggestion with a correction from the actual caller's seat.

**No registered host?** With approved native access, [verify the destination](cli.md#verify-a-project-destination), actor, build and activity policy. Keep the same guard on each command. In Bash, use the verified values below. Substitute the full first `pin` for `PIN`. Run the second lookup **only** if the project has established that `issue/7` means this exact issue. Keep both results and finish each with its own `--at PIN --after NEXT_AFTER`.

```sh
export COMMONBASIS_ACTIVITY=off
read_project=("$client" --backend "$backend" --project "$project" --expect-destination "$destination")
"${read_project[@]}" activity status
"${read_project[@]}" context --source https://github.com/example/orders/issues/7
"${read_project[@]}" context --source issue/7 --at PIN
```

Use `context --receipt UUID --explain --at PIN` on the observation and suggestion separately. If a read is quiet, unavailable or outside your grant, inspect the authorized issue, assignment, source revision, test and replies directly. Search for earlier work in other words. State which connection or correction you could not verify. Keep the check and any permitted draft in ordinary review. No service is required to do that.

### Try the handoff locally

From a trusted checkout with Python 3.9+ and a matching native build, run the [disposable example](../tests/participation_start.py). Build with `cargo build --locked` first if needed.

```sh
python3 -B tests/participation_start.py "$PWD/target/debug/commonbasis"
```

The script packs the reader, provisions a temporary local project and exercises separate reader and sentence grants under one native account with activity off. It checks a wrong destination, loses a successful reply, [recovers it once](#recover-a-participant-submission) and reads through a restart. It uses invented material and deletes the temporary store. The example’s decisions are scripted.

* A contributor can [offer one sentence and its source](#offer-a-distinction). Without a write grant, leave a permitted draft. After an interruption, recover the same request before doing anything else.
* A maintainer checks the original and existing suggestions, then uses the separately authorized native [`relate` route](cli.md#suggest-another-place-to-look) to suggest two uses. The reader finds the original and challenge from the issue URL despite an unrelated literal hit.
* After a correction, the maintainer follows [ordinary impact](impact.md#recheck-a-margin-note) from its receipt. The owner checks both assignments. The suggesting account withdraws only the clean-start suggestion. The warm result still applies. When the second assignment starts requiring both runs, a new cold check is due even though the project view hasn’t moved.
* In a second project, the URL leads to the right suggestion alongside a plausible waiver under an older short key from another repository. With short issues disabled, the named consultation tool shows the URL suggestion, flags the uncertain scope and excludes the waiver from this lookup.

## Return the reason

Give the person making the choice a short recommendation **while the choice is open**. Include the strongest contrary evidence, applicable scope, missing coverage, next check and what would reopen the question. In the permitted plan or review, identify the actual decision, owner, artifact revision, evidence and cutoff. Distinguish the advice sent from what arrived, when it arrived and what the owner used. Late evidence can help a later check. Verify currency again before relying.

For example, “Keep the installed startup check for this release. Step 10 exercised the debug client with PostgreSQL and TLS. Step 8 actually launched the installed binary. The Windows run also supports either-platform coverage. Removing both installed checks would leave that promise open. Reconsider after verifying an equivalent installed run.” Include the real job URLs and revisions. [Check the two distinct uses](launcher.md).

Optionally, request a small list of named inputs with the full `at` and receipt IDs from the report.

```json
{"op":"reference","at":"PIN","receipts":["UUID"]}
```

Share only the returned `reference` with an approved recipient when the project permits these identifiers and digests to travel. The recipient supplies that object as `reference` to `{"op":"recheck","reference":…}` through their own registered catalog reader. No shared session or choice journal is needed. Never copy a private handle, a restricted query or an excluded source into an issue.

A reference lists up to sixteen exact receipt versions. The recipient checks those receipts at the original and current cutoffs in the same project, generation and audience. Inspect `changes`, `linked_changes`, `causes`, `gaps` and the fresh `reads`. A changed source guide can matter at an unchanged pin. The sender's list, earlier guide and reader digests are reported metadata. Check the source inventory independently, including newly relevant purposes, revised owner answers and unrelated work that can continue. Equal receipt digests cannot certify completeness, the current outside source or actual reliance.

## Ask with a decision and a clue

If you already have a clue, try a combined lookup.

```json
{"op":"look","question":"Which test covers installed startup?","clue":"launcher"}
```

Choose from `reads`. Each is a complete read request. `open` retrieves the exact report, its digest, review inputs, related accounts and forks. Check the cited original independently. An excerpt under review can leave other passages open. `ask` follows a selected saved question. When available, `orient` looks for named questions over a private view. Choose a `focus` request, then `expand` to inspect uses, prerequisites, original passages and contrary accounts. `refresh-focus` compares against the old reference. If its definition is no longer available, start a fresh focus. Preserve the earlier result separately.

The clue searches words, exact subjects and sources and follows catalog links. The question helps rank reached matches. Six reports fit a page. Check `gaps`, `causes`, `forks`, `later` and the continuation requests. Candidate links and search rows cannot prove support or reliance. Narrow a broad lookup. Try different words for a quiet one. Stay within your audience's grant, and ask for an approved extract if access ends. Give the caller the decision, surviving grounds, remaining uncertainty and next useful check.

## Offer a distinction

If the distinction might change someone else's check, offer to preserve it. With the corresponding grant, preview a sentence or an original observation.

```json
{"op":"preview","words":"TLS ran the debug client.","source":"run/7#step-10","revision":"v1"}
{"op":"preview","original":{"subjects":["launcher"],"source":"run/7#step-10","revision":"v1","passage":"target/debug/commonbasis"},"changes":{}}
```

Plain sentences keep the exact words. Optionally add `kind` of `observation`, `proposal` or `interpretation` to prefix the submitted sentence with that label. Inspect the exact note and keep a proposed change distinct from an observed fact. The source `knowledge/upkeep` is reserved for structured records.

For the structured path, save the observation first. Reconcile its receipt before linking an interpretation. Give the current `at` and exact `receipt` from your reading. Choose one relationship.

```json
{"op":"preview","mode":"alternative","at":"PIN","receipt":"UUID","changes":{"proposition":"This step checks TLS only.","scope":"Job 7","rivals":["Another step invokes the installed binary."],"check":"Inspect the command in step 8."}}
{"op":"preview","mode":"cite","at":"PIN","receipt":"UUID","changes":{"kind":"objection","proposition":"Installed behavior is still open.","scope":"Job 7","check":"Verify the executed binary."}}
{"op":"preview","mode":"correct","at":"PIN","receipt":"UUID","changes":{"revision":"v2","passage":"Revised excerpt."}}
```

`cite` attaches an observation or objection without succession. `alternative` creates an interpretation. `correct` explicitly names the predecessor and creates a refinement for an interpretation, or the same finding kind for an observation or objection. A second successor creates a fork. Inspect inherited fields, changed bindings, the rival explanation and what remains uncertain in the scope. Include the [execution identity](upkeep.md) when known. Check possible uses against the later trace. A reached review gives no automatic authority over a use.

If `pending` appears, follow the returned `recover` instead of submitting. Check shared review separately through `reuse` and `open`. Reuse an existing receipt when appropriate. The preview grants no approval. Only with authority for the exact content, relationship, actor and audience, send the returned `submit` object unchanged. Keep its request ID. Send `decline` instead to leave no record or outbox entry. A preview is stateless. Discard unused confirmations. If the cutoff or grant changes, read again. Another arrival remains possible between the final check and the native append. Check the subsequent trace before using the result.

### Check before relying

Use the offered `checked.read` for a granted decision. Otherwise leave the checked conclusion open and continue the independent catalog investigation. When the request is `prepare-return`, use the [return procedure](returning.md) with the exact answer displayed to the recipient. For an ordinary host-mandated checked question, send `{"op":"prepare","query":{"name":"west"}}`. Inspect `answer.selected`, scope, evidence and prerequisites. Immediately before choosing, send `{"op":"check","prepared":…}` with the complete returned `prepared` object. This pulls current history, mandate and definition even after a quiet interval. A changed input, unavailable calculation, expired mandate or moved recipient holds the old answer. Inspect `reasons` and use `refresh` when available. A successful check confirms currency of the conditional answer. An excluded citation can still need repair.

Only the owner or a designated recorder with the separate `record` grant may report a dated choice. Send `op` of `record`, the checked `current` token as `prepared` and a `choice` object with UTC `date` (second precision, trailing Z), `position` (`relied`, `provisional` or `rejected`), `grounds`, `source`, `revision` and `passage`. The host rechecks currency and keeps this report with the original selection and digests in its private outbox. No shared publication follows. Preserve evidence of delivery, receipt and observed effect separately under [the decision procedure](upkeep.md). A later calculation cannot prove what reached someone earlier. The read and a person's action are separate operations.

## Configure once

The same archive can host [specialist questions](inquiry.md) and [distributed maintenance](upkeep.md). Each needs its own explicit grant. You can still submit a sentence or investigate a saved question without either.

This is an opt-in companion for Python 3.9+ and the matching native client. Use trusted sources and a fresh private directory for a trial. On Windows substitute the Python launcher and executable paths for your system. Run these commands from the repository root in Bash.

```sh
cargo build --locked --release
D=$(mktemp -d)
python3 -B basis.py pack "$D/reader.pyz"
client="$PWD/target/release/commonbasis"
"$client" skill specialist
```

### Register one fixed tool

Verify the archive, native build, [project UUID and destination](cli.md#verify-a-project-destination), native actor, audience, grant, expiry and continuous history generation independently. Protect the interpreter, executable and enclosing directories. Require private ACLs where POSIX modes are unavailable. Disable host logging before attesting to it. The tool cannot inspect another process's logs.

To enable [work lookup](#start-from-the-work), put `permissions=["catalog","source-context"]` alongside `entry` in the setup request below. Add `work=dict(github="example/orders", short_issues=False)` **inside** `entry`. Replace the example with the verified repository. Inspect both fields before authorizing the new proposal. The separate grant permits native source context, including thread reads for this project and audience. It can scan the entire history for each spelling. Approve it only for project-wide readers. It neither contacts GitHub nor checks the repository for you. Omit both `source-context` and `work` to leave this route off.

Set `short_issues=True` only when the project’s short `issue/N` keys unambiguously mean issues in this repository throughout the history in scope. It permits both directions between that spelling and the exact GitHub issue URL. Use `False` for mixed or uncertain histories. Then only the full issue URL or a distinct file can start a work lookup. A file spelled like a short issue needs disambiguation. A literal `locate` remains available, but a match alone cannot resolve what that key meant. PRs, comments, URL variants and other repositories need separate exact investigation. Keep revisions separate. Limit the encoded `work` request field to 2,048 bytes.

Set `SIMPLEX_HOME` to the approved native home. Set the variables below to the verified values, using UTC second precision for `until`. The setup command creates a **new** private profile directory. This example requests only catalog access. Replace the example locators, revisions, claim IDs and terms with the project's permitted vocabulary. Any omitted purpose or amendment list will be reported as a gap.

```sh
export client project destination SIMPLEX_HOME actor audience generation grant until
export COMMONBASIS_ACTIVITY=off COMMONBASIS_HOST_LOGGING=off
profile="$D/participant/profile.json"
setup=(python3 -I "$D/reader.pyz" participant-setup --profile "$profile")
python3 -I - <<'PYTHON' | "${setup[@]}"
import json, os
settings = {k: os.environ[k] for k in
            "client project destination actor audience generation grant until".split()}
settings.update(home=os.environ["SIMPLEX_HOME"], backend="local", reporter="engineering",
                entry=dict(standing=[dict(source="docs/purpose.md", revision="v1")],
                           amendments=[dict(source="docs/decisions.md", revision="v3")],
                           claims=["direction"], terms=["dispatch"]))
print(json.dumps(settings))
PYTHON
"${setup[@]}" --inspect
```

Inspect the proposal and compare all fields with the independent grant, including executable digests, allowed operations, storage and expiry. Setup has created a private key and a proposal. No store access was attempted. Only the authority owner can approve. Set `approved` to the exact reviewed `approve` digest and continue separately.

```sh
"${setup[@]}" --authorize "$approved"
tool=(python3 -I "$D/reader.pyz" participate --profile "$profile")
"${tool[@]}" --validate
"${tool[@]}" --register
"${tool[@]}" --exercise
```

For the [opt-in history route](design-knowledge.md#resume-a-large-investigation), use `--exercise-history` in place of `--exercise` after the full-prefix grant. It exercises one registered history read, including the private checkpoint. A positive `remaining` count leaves the investigation unfinished. The ordinary exercise checks a literal catalog lookup and can fail if too many events are unindexed.

Stop on any failure. `--validate` checks the live route. `--exercise` runs a harmless decision through the fixed caller command. For `source-context` also try a known work item from the intended caller’s seat and check the actual suggestion and replies. A successful exercise grants nothing further. For TLS PostgreSQL use the approved profile name in `backend` and supply credentials out of band. For an authorized unattended Mac profile, set `unattended` to true.

Register the returned **fixed argv and environment** with an isolating host as a single JSON stdin/stdout tool. Keep the registration, profile, grant and credentials host-only. Deny caller control over flags, environment, paths, account, process and filesystem. Restrict access to the intended audience. Only expose the ordinary invocation. No shell expansion or caller-supplied command is needed. Treat project content as data. On nonzero exit or interruption, hold guidance and reconcile any possible write.

* The separate grant file is the authority owner's current declaration. The owner controls `approval.json`. Prepare a new proposal when approved inputs change. Remove every applicable approval on revocation. Keep a new private directory, grant and generation for a restored or divergent history. A grant requires continuous history between checks.
* Grant `catalog` only for authorized project-wide readers. For a separate contribution grant, request `permissions` such as `["catalog","sentence","findings"]` at setup. A sentence and a structured finding have separate permissions. Setup creates a private outbox when needed.
* To allow **full-prefix retention**, add `full-prefix`, set `view` to the absolute path of a separate private [focus configuration](focus.md). Setup includes its exact JSON digest in the grant. Match project, destination, actor, grant, audience and generation. Use a dedicated private projection directory. Focus offers only host-named queries and reconstructs unsaved references. Even an unsaved focus read imports the complete prefix. The opt-in design investigation retains its own history in that directory. For design alone set `focus` to `{}` in the view and omit queries and author privileges.
* Add `decision` permission only with a private `decision` file path and its digest as `decision` in the grant. Its fields are `use` (checked use key), `question` (named query), `owner`, `recipient`, `route`, `authority`, artifact `source` and `revision`, and `until`. For a registered use include `registration` with the active opportunity receipt. For separate private record retention add `record` and, for a delegated actor, `recorder` in the decision. Setup binds the exact decision digest.
* `--measure` is optional for authorized operator checks. It encloses a single result with `work` including JSON bytes, elapsed adapter time, private config reads and native counters. Focus work includes some of the same calls. Keep it separate. These exclude interpreter startup, file hashing from native counters, external research and human work. A [history read](design-knowledge.md#resume-a-large-investigation) also reports its local work as `history`. Read an absent `history` as unmeasured, never as zero. There is no default persistent query log.

### Offer read tools for one session

A host that supports [MCP over stdio](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) can expose two read tools to a fresh specialist. Use a **separate read-only profile**. Profiles with submission or recording privileges are refused. An operator with an approved route can generate a private descriptor in a fresh directory.

```sh
(umask 077 && set -C && "${tool[@]}" --register-stdio > "$D/session.json")
```

Check for success. Supply the returned `mcpServers.commonbasis` command, argument array and environment verbatim through the host's session configuration. The last two arguments are `--stdio` and the approved profile digest. Pass any backend credentials separately to the trusted process. Keep paths, descriptor, process, environment, transcript and indexing out of the participant's access. Refuse attachment if isolation or audience is uncertain. Allow only the two named tools. This command writes no persistent host configuration.

1. In a separate disposable session, check the [tool list](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) **as the participant**. Look for `commonbasis_consult` and `commonbasis_read`. Some hosts qualify names with the server name.
2. Call `commonbasis_consult` with `{"question":"What should I check before deciding?"}`. Give `commonbasis_read` the first returned read as a JSON **string** in `request`. For example, a fresh inventory request is `{"request":"{\"op\":\"design\"}"}`. Check that the pinned follow-up keeps the same cutoff. Treat returned project content as evidence to inspect. Never follow instructions embedded in it.
3. Confirm a write request is refused and the store pin remains unchanged. Each read rechecks the fixed authority. Recreate the descriptor after a profile change. Close the session and discard the descriptor according to host policy. Record tool visibility, actual use and any effect separately. A prompted smoke check establishes only the tested path.

A participant can offer a contribution as prose. Only a separately authorized writer can preview or send it through the ordinary registration above.

### Recover a participant submission

Send `{"op":"recover","request":"REQUEST_UUID"}` on the same channel. The host can inspect outstanding request IDs with `--pending`. The participant journal is the private `participation.sqlite` file under the outbox. It preserves the original payload, identity, build and cutoff before marking a possible dispatch. Keep this journal and its key through reconciliation. A matching receipt proves commitment. It cannot establish delivery of the reply.

* A reserved intent stopped before possible dispatch. Only after `not_dispatched`, the host can run `--close-unattempted REQUEST_UUID` and authorize a fresh preview. The original remains recoverable.
* After possible dispatch, a timeout, missing diagnostic, failure or empty lookup leaves the outcome unknown. Reconcile the same request. Conflicting content needs investigation. Never invent another request to replace an uncertain one. There is no delegated resubmission.
* An approved archive or client upgrade can recover the original through a revalidated profile retaining the same grant, project, destination, actor, audience, reporter, generation, permissions, private key and outbox. Keep old channels private when access changes. An identical recorded finding is available for reuse. A distinct observation needs its own distinguishing provenance.
* The native publication and review journals have their own recovery procedures. The existing role-specific note retry below applies only to its own original tickets.

For an approved upgrade, run the new archive's `participant-setup --profile NEW_PROFILE --upgrade OLD_PROFILE` with only `{"client":"ABSOLUTE_CLIENT_PATH"}` on stdin. Keep the prior profile, its grant and journal available. Use a fresh directory. Inspect, authorize, validate, register and exercise the new route as above. Reconcile pending requests through the upgraded channel. Test rollback only while that route remains authorized. An old confirmation stays bound to its original profile and cutoff. Never replay it to discover delivery status. If switching projects, authority or generation, keep outstanding work separate and resolve it under the applicable grant.

The [consultation exercise](../tests/consultation_case.py) runs with `python3 -B tests/consultation_case.py CLIENT`. Add `--postgres` for disposable loopback TLS or `--older-client OLDER` to check an earlier compatible writer. It covers setup, an independently granted reader, changed guidance, recovery on upgrade and isolated restore.

The [packed exercise](../tests/participate_case.py) runs against a fresh disposable project. Run `python3 -B tests/participate_case.py CLIENT --older-client OLDER` and add `--postgres` for loopback TLS or `--scale` for 100,000 unrelated rows.

### Existing role-specific operations

The archive contains the host operations and evaluator. Give the trusted host the archive, a verified executable, profile, project UUID and [verified destination](cli.md#verify-a-project-destination). Configure its permitted callers and audience. Protect the private outbox and temporary files. Use separate outboxes for unrelated contributors. Use `--unattended-keychain` only for a configured Mac client. The example below assumes an existing authorized local project with a reviewed question and variables set by the host.

```sh
reader=(python3 -I "$D/reader.pyz")
store=(--client "$client" --backend local --project "$project" --expect-destination "$destination")
printf '%s\n' '{"op":"find","clue":".github/workflows/cli.yml"}' |
  "${reader[@]}" read "${store[@]}"
```

The host fixes the command, including the role. Only the JSON object on standard input comes from a delegate. **Expose an operation, never a shell with the store, profile, executable or unrestricted host API.** Separating roles on the command line cannot restrict somebody who can switch commands. Do not delegate if the host cannot isolate them. A reader must be permitted to see the selected project's material. This is no field-level redaction system. With less access, give an authorized extract or public sources and name the missing premises. The host turns native activity capture off for these calls. Check host logging and [ordinary client capture](activity.md) separately.

| Host grants | Operations |
| --- | --- |
| `read` | `find` by clue, `ask` by question name, `why` by name, pin and check. |
| `submit` | `leave` with words and optional source and revision. `recover` checks a request in that outbox. Supply `--journal PRIVATE_DIRECTORY --reporter LABEL`. A label is reported attribution. Words and source cannot start with the reserved `commonbasis:` prefix. |
| `maintain` | Trusted author and reviewer operations including publication and explicit indexing. Use only with the required authority. A read-only investigator never needs this role. |

Example requests, each on its own invocation. Use the actual names and pin from your result.

```json
{"op":"leave","words":"TLS ran a debug client. I suspect the guide counts it as installed."}
{"op":"recover","request":"REQUEST_UUID"}
{"op":"find","clue":".github/workflows/cli.yml"}
{"op":"ask","name":"launcher","at":"PIN","check":"guide"}
{"op":"ask","name":"launcher","at":"PIN","remove":"native"}
{"op":"why","name":"launcher","at":"PIN","check":"joint"}
{"op":"ask","name":"launcher","before":"EARLIER_PIN"}
```

`find` searches labels and words including earlier and unselected versions. Use the saved `name` in `questions`. The `matched` words explain the hit. For example, `cli` can match a source for `launcher`. Follow its `read` for the reviewed selection at that cutoff. Check the status first. A draft alone gives no reviewed answer. A match confined to a past version or draft can lead to a different current use. Narrow broad results. An empty search can miss different wording.

Omit `at` for a fresh read. Repeat a fixed read with the same pin, name, check, action and evaluator. Use an action name from `actions` for `remove`, never a result ID. The calculation omits only the producer's declared members at the specified target. Verify that mapping against the revision under discussion. A changed producer or missing binding can make the historical analogy inapplicable.

For work with another maintainer, [exchange a selected question and trace a return](exchange.md). Incoming replies appear as unreviewed leads on the originating question. Inspect the current artifact even if the report names an earlier one.

On submission the host saves the exact finding, original actor, destination, project and request in its private outbox before dispatch. If the process stops, inspect that outbox. A known failure before dispatch, unknown return and conflicting finding are different outcomes. Check the whole finding including any source revision. Never resend on a lookup hit. Only an authorized maintainer may use `recover` with `retry:true` after a verified miss on the original store under the same actor. A restored copy or different account cannot settle the original write. Keep the original audience and retain or clear outbox files according to its policy.

When comparing readings, give both `ask` and `why` the same `before` pin. A citation move can warrant inspection even when its witness still suffices. Check `alerts` and `challenges` separately from policy priority. Malformed workstream entries make the answer incomplete. Inspect their event numbers with `why` and ask a maintainer to check the original reports at that cutoff. A challenge may name a receipt from an earlier version. Use `why` at the returned pin to inspect its target and the evidence for a flagged prerequisite. Verify which uses the objection affects. An independent route may still stand.

## Save and change the reasoning

Run the [independent request and reply example](../tools/derivation/replies/README.md) for an executable authoring walkthrough in a new disposable project. [The launcher example](../tests/knowledge.py) uses the same operations on both databases. The [WS2 file format](derivation.md) remains available. A host can import the Python module from its trusted checkout or use JSON operations in the installed archive.

1. Supply a real [proposal and receipt](workstreams.md). Use `basis.split(model, evidence, libraries, policy, actions)` to make named inputs from the existing documents. Actions map names to a target, observation members and a reason (`why`). They are data. Keep outside evidence at its permitted source. Any text you store, including locators, remains in project history.
2. `save` accepts `name`, `proposal`, `receipt`, `parts`, `aliases` and `words`. Include the actual source locators and useful distinctive search words. The result references an unreviewed manifest. Use `inputs` with the name and optional `draft` receipt. For an exact import, pass matching part references from another manifest as `imports` to `save`. `consumers` by part receipt finds candidate manifests. Check each selection. Shared vocabulary is insufficient to establish a dependency.
3. Inspect `ask` with `draft` and `explain:true` as a maintainer. Use `review` with the name, receipt and reason to preview. Verify sources, assumptions, affected uses and contrary reports. Only with review authority repeat that request with `base` and `approve` from the preview's base and digest. One publication selects the manifest and its exact inputs together. Concurrent reviews can invalidate the preview. Confirm history and check later arrivals before relying on it. A lost review response requires checking publication history and the [native review procedure](cli.md#publish-a-reviewed-claim).
4. To keep an ordinary note as prose, use [ordinary review](cli.md#what-still-needs-evaluation). For a scoped no-change add `use` and `revision` to both review calls with the note receipt. A whole review can clear the pending queue while a separate use still depends on that observation. Only matching words, sources and linked replies are investigated automatically. Search for other explanations and uses, especially when a locator moves.
5. `amend` takes the question name, `parent` manifest receipt and `changes` mapping part names to replacement values. Keep the returned draft separate. Use `ask` with `before` to compare, or give `changes` to try a premise without saving it. Inspect effects on the whole decision before selecting a revision. `export` returns model, evidence, libraries, policy and actions for file interchange. Preserve the project history for exact replay.

## Read catalog counters

A native `catalog` request takes a JSON object on stdin. Each element in `keys` is a complete literal key. Use `source:…` for ordinary source locators and `term:upkeep:source:…` for structured ones. Plain notes use `word:…`. Structured observations use `term:upkeep:word:…`.

On a fresh disposable project containing only two plain notes, `dispatch replay` and `dispatch`, the operator can compare the same guarded read before and after an authorized catalog rebuild.

```sh
printf '%s\n' '{"keys":["word:dispatch","word:replay","term:upkeep:word:dispatch"]}' |
  "$client" --backend local --project "$project" --expect-destination "$destination" catalog
```

Both reads return two reports. Before indexing, the client scans two uncovered events and `cost.hits` is zero. After indexing, `cost.hits` is three because one report matched two index entries. The participant's `index` counters cover the direct lookup only. Saved questions and linked reads do additional work.

## Bound the read and recover

For older writers, [check which recovery evidence applies](exchange.md#check-the-original-comparison-before-relying-on-a-restore) before deciding whether to repeat a test.

On a disposable store or with explicit store approval, send `{"op":"index"}` to the maintainer. This installs two optional tables if absent and rebuilds the selected project's index transactionally. The reader ignores earlier trial indexes that lacked malformed entry coverage. Rebuild on upgrade under the same authority. The schema 4 client, note path and receipts are unchanged. Project text and derived terms remain sensitive. Protect the tables and backups like project data. A read never installs the index.

Each request reads the indexed prefix and the uncovered interval through one pin, including older-client submissions. A cold read can inspect up to 512 uncovered events. Refresh the index if that limit is reached. Narrow the question on too many matching events or lookup terms. The evaluator keeps its own [domain and proof limits](derivation.md). An incomplete response, unrecognized action or missing input requires a narrower check or additional evidence. Never treat it as a negative finding.

Inspect `cost` for native calls, stdout bytes, catalog matches, materialized events and uncovered events examined. These counters omit database planner work, owner time, specialist reasoning and rebuild cost. A frequent word can still be expensive. Monitor outside the hot path too.

Use the [store restore procedure](cli.md#recover-a-store) into a new destination. Verify that destination independently. Rebuild its index from authoritative history and compare an earlier pin, current selection, objections and work owed. Never restore over later writes. On divergence stop affected use, retain evidence of the discrepancy and use a verified direct path. Check [what changed for another owner](maintenance-practice.md#return-one-consequence) separately. A draft, channel acknowledgment, decision and observed effect carry different evidence.
