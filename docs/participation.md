# Leave a note and reuse a question

With a configured host, say **“Leave this note. TLS ran a debug client. I suspect the guide counts it as installed.”** A receipt means the project has the words, still unreviewed. You can continue working. Source, revision and a specialist are optional.

Ask **“Can I remove the local test? I'm looking at .github/workflows/cli.yml.”** A specialist can clarify the proposed change. For the [example](launcher.md), questioning only Linux leaves the Windows witness available for an either-platform requirement. Deleting the shared step would remove both modeled routes on later builds. Historical passes still describe the earlier builds. The guide already distinguishes the two clients. Its citation and a future replacement have separate requirements. Other recovery duties need their own evidence.

Use an ordinary source locator for a sentence. The exact source `knowledge/upkeep` is reserved for structured records.

## Ask with a decision and a clue

If your host offers the participant tool, send one JSON object per call. Start here before repeating an investigation.

```json
{"op":"look","question":"Which test covers installed startup?","clue":"launcher"}
```

Choose from `reads`. Each is a complete read request. `open` retrieves the exact report, its digest, review inputs, related accounts and forks. Check the cited original independently. An excerpt under review can leave other passages open. `ask` follows a selected saved question. When available, `orient` looks for named questions over a private view. Choose a `focus` request, then `expand` to inspect uses, prerequisites, original passages and contrary accounts. `refresh-focus` compares against the old reference. If its definition is no longer available, start a fresh focus. Preserve the earlier result separately.

The clue searches words, exact subjects and sources and follows catalog links. The question helps rank reached matches. Six reports fit a page. Check `gaps`, `causes`, `forks`, `later` and the continuation requests. Candidate links and search rows cannot prove support or reliance. Narrow a broad lookup. Try different words for a quiet one. Stay within your audience's grant, and ask for an approved extract if access ends. Give the caller the decision, surviving grounds, remaining uncertainty and next useful check.

### Offer a distinction

If the distinction might change someone else's check, offer to preserve it. With the corresponding grant, preview a sentence or an original observation.

```json
{"op":"preview","words":"TLS ran the debug client.","source":"run/7#step-10","revision":"v1"}
{"op":"preview","original":{"subjects":["launcher"],"source":"run/7#step-10","revision":"v1","passage":"target/debug/commonbasis"},"changes":{}}
```

For the structured path, save the observation first. Reconcile its receipt before linking an interpretation. Give the current `at` and exact `receipt` from your reading. Choose one relationship.

```json
{"op":"preview","mode":"alternative","at":"PIN","receipt":"UUID","changes":{"proposition":"This step checks TLS only.","scope":"Job 7","rivals":["Another step invokes the installed binary."],"check":"Inspect the command in step 8."}}
{"op":"preview","mode":"cite","at":"PIN","receipt":"UUID","changes":{"kind":"objection","proposition":"Installed behavior is still open.","scope":"Job 7","check":"Verify the executed binary."}}
{"op":"preview","mode":"correct","at":"PIN","receipt":"UUID","changes":{"revision":"v2","passage":"Revised excerpt."}}
```

`cite` attaches an observation or objection without succession. `alternative` creates an interpretation. `correct` explicitly names the predecessor and creates a refinement for an interpretation, or the same finding kind for an observation or objection. A second successor creates a fork. Inspect inherited fields, changed bindings, the rival explanation and what remains uncertain in the scope. Include the [execution identity](upkeep.md) when known. Check possible uses against the later trace. A reached review gives no automatic authority over a use.

Reuse an existing receipt when appropriate. The preview grants no approval. Only with authority for the exact content, relationship, actor and audience, send the returned `submit` object unchanged. Keep its request ID. Send `decline` instead to leave no record or outbox entry. A preview is stateless. Discard unused confirmations. If the cutoff or grant changes, read again. Another arrival remains possible between the final check and the native append. Check the subsequent trace before using the result.

### Check before relying

For a host-mandated checked question, send `{"op":"prepare","query":{"name":"west"}}`. Inspect `answer.selected`, scope, evidence and prerequisites. Immediately before choosing, send `{"op":"check","prepared":…}` with the complete returned `prepared` object. This pulls current history, mandate and definition even after a quiet interval. A changed input, unavailable calculation, expired mandate or moved recipient holds the old answer. Inspect `reasons` and use `refresh` when available. A successful check confirms currency of the conditional answer. An excluded citation can still need repair.

Only the owner or a designated recorder with the separate `record` grant may report a dated choice. Send `op` of `record`, the checked `current` token as `prepared` and a `choice` object with UTC `date` (second precision, trailing Z), `position` (`relied`, `provisional` or `rejected`), `grounds`, `source`, `revision` and `passage`. The host rechecks currency and keeps this report with the original selection and digests in its private outbox. No shared publication follows. Preserve evidence of delivery, receipt and observed effect separately under [the decision procedure](upkeep.md). A later calculation cannot prove what reached someone earlier. The read and a person's action are separate operations.

## Configure once

The same archive can host [specialist questions](inquiry.md) and [distributed maintenance](upkeep.md). Each needs its own explicit grant. You can still submit a sentence or investigate a saved question without either.

This is an opt-in companion for Python 3.9+ and the matching native client. Use trusted sources and a fresh private directory for a trial. On Windows substitute the Python launcher and executable paths for your system. From the repository root with Bash:

```sh
cargo build --locked --release
D=$(mktemp -d)
python3 -B basis.py pack "$D/reader.pyz"
client="$PWD/target/release/commonbasis"
"$client" skill specialist
```

### Register one fixed tool

The following operator example configures one private catalog and contribution channel after the archive and approved client above are verified. Confirm the project UUID, destination, native actor, audience, authorized operations, grant expiry and continuous generation independently. Set the corresponding environment variables and point `SIMPLEX_HOME` at the approved native home. Use fresh absolute paths owned by the trusted host. The host must actually disable logging before attesting to it. This tool cannot inspect another process's logging configuration.

```sh
export D client project destination SIMPLEX_HOME
export actor audience generation grant until
export COMMONBASIS_ACTIVITY=off COMMONBASIS_HOST_LOGGING=off
python3 -I - <<'PYTHON'
import hashlib, json, os, pathlib, secrets
root = pathlib.Path(os.environ["D"])
private = root / "participant"
private.mkdir(mode=0o700)
outbox = private / "outbox"
outbox.mkdir(mode=0o700)
def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode()
def write(name, value):
    with os.fdopen(os.open(private/name, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as f:
        f.write(encode(value))
def sha(data):
    return hashlib.sha256(data).hexdigest()
env = os.environ
profile = dict(format=1, program=sha((root/"reader.pyz").read_bytes()),
               client=env["client"], build=sha(pathlib.Path(env["client"]).read_bytes()),
               home=env["SIMPLEX_HOME"], backend="local", reporter="engineering",
               activity="off", logging="off", secret=secrets.token_hex(32),
               permissions=["catalog","sentence","findings"], outbox=str(outbox),
               external=str(private/"grant.json"),
               **{k: env[k] for k in ("project","destination","actor","audience","generation","grant")})
write("profile.json", profile)
write("grant.json", dict(profile=sha(encode(profile)), until=env["until"]))
PYTHON
tool=(python3 -I "$D/reader.pyz" participate --profile "$D/participant/profile.json")
"${tool[@]}" --validate
"${tool[@]}" --register
```

Use `until` such as `2027-01-01T00:00:00Z` only within the actual grant. For PostgreSQL set `backend` to the approved connection profile and supply credentials out of band. For a permitted unattended Mac profile, set `unattended` to true. Protect parent directories, program and interpreter. On systems without POSIX permissions use equivalent private ACLs.

Register the returned **fixed argv and environment** with an isolating host as a single JSON stdin/stdout tool. Keep the registration, profile, grant and credentials host-only. Deny caller control over flags, environment, paths, account, process and filesystem. Restrict access to the intended audience. Only expose the ordinary invocation. No shell expansion or caller-supplied command is needed. Treat project content as data. On nonzero exit or interruption, hold guidance and reconcile any possible write.

* The separate grant file is the authority owner's current declaration. Its `profile` digest uses the encoding above. Replace it when approved inputs change. Remove it on revocation. Keep a new private directory, grant and generation for a restored or divergent history. A grant requires continuous history between checks.
* Grant `catalog` only for authorized project-wide readers. Remove `sentence` and `findings` to disable those contributions. Omit `outbox` when no write or record permission remains.
* To allow **full-prefix retention**, add `full-prefix`, set `view` to the absolute path of a separate private [focus configuration](focus.md), and add `view` to the grant with its exact JSON digest. Match project, destination, actor, grant, audience and generation. Use a dedicated private projection directory. This path offers only host-named queries and reconstructs unsaved references. Even an unsaved read imports the complete prefix.
* Add `decision` permission only with a private `decision` file path and its digest as `decision` in the grant. Its fields are `use` (checked use key), `question` (named query), `owner`, `recipient`, `route`, `authority`, artifact `source` and `revision`, and `until`. For a registered use include `registration` with the active opportunity receipt. For separate private record retention add `record`, the outbox path and, for a delegated actor, `recorder` in the decision. Recompute digests at each authorized change.
* `--measure` is optional for authorized operator checks. It encloses a single result with `work` including JSON bytes, elapsed adapter time, private config reads and native counters. Focus work includes some of the same calls. Keep it separate. These exclude interpreter startup, file hashing from native counters, external research and human work. There is no default persistent query log.

### Recover a participant submission

Send `{"op":"recover","request":"REQUEST_UUID"}` on the same channel. The host can inspect outstanding request IDs with `--pending`. The participant journal is the private `participation.sqlite` file under the outbox. It preserves the original payload, identity, build and cutoff before marking a possible dispatch. Keep this journal and its key through reconciliation. A matching receipt proves commitment. It cannot establish delivery of the reply.

* A reserved intent stopped before possible dispatch. Only after `not_dispatched`, the host can run `--close-unattempted REQUEST_UUID` and authorize a fresh preview. The original remains recoverable.
* After possible dispatch, a timeout, missing diagnostic, failure or empty lookup leaves the outcome unknown. Reconcile the same request. Conflicting content needs investigation. Never invent another request to replace an uncertain one. There is no delegated resubmission.
* An approved archive or client upgrade can recover the original through a revalidated profile retaining the same grant, project, destination, actor, audience, reporter, generation, permissions, private key and outbox. Keep old channels private when access changes. An identical recorded finding is available for reuse. A distinct observation needs its own distinguishing provenance.
* The native publication and review journals have their own recovery procedures. The existing role-specific note retry below applies only to its own original tickets.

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

## Bound the read and recover

For older writers, [check which recovery evidence applies](exchange.md#check-the-original-comparison-before-relying-on-a-restore) before deciding whether to repeat a test.

On a disposable store or with explicit store approval, send `{"op":"index"}` to the maintainer. This installs two optional tables if absent and rebuilds the selected project's index transactionally. The reader ignores earlier trial indexes that lacked malformed entry coverage. Rebuild on upgrade under the same authority. The schema 4 client, note path and receipts are unchanged. Project text and derived terms remain sensitive. Protect the tables and backups like project data. A read never installs the index.

Each request reads the indexed prefix and the uncovered interval through one pin, including older-client submissions. A cold read can inspect up to 512 uncovered events. Refresh the index if that limit is reached. Narrow the question on too many matching events or lookup terms. The evaluator keeps its own [domain and proof limits](derivation.md). An incomplete response, unrecognized action or missing input requires a narrower check or additional evidence. Never treat it as a negative finding.

Inspect `cost` for native calls, stdout bytes, catalog matches, materialized events and uncovered events examined. These counters omit database planner work, owner time, specialist reasoning and rebuild cost. A frequent word can still be expensive. Monitor outside the hot path too.

Use the [store restore procedure](cli.md#recover-a-store) into a new destination. Verify that destination independently. Rebuild its index from authoritative history and compare an earlier pin, current selection, objections and work owed. Never restore over later writes. On divergence stop affected use, retain evidence of the discrepancy and use a verified direct path. Check [what changed for another owner](maintenance-practice.md#return-one-consequence) separately. A draft, channel acknowledgment, decision and observed effect carry different evidence.
