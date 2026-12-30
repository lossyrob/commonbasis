# Leave a note and reuse a question

With a configured host, say **“Leave this note. TLS ran a debug client. I suspect the guide counts it as installed.”** A receipt means the project has the words, still unreviewed. You can continue working. Source, revision and a specialist are optional.

Ask **“Can I remove the local test? I'm looking at .github/workflows/cli.yml.”** A specialist can clarify the proposed change. For the [example](launcher.md), questioning only Linux leaves the Windows witness available for an either-platform requirement. Deleting the shared step would remove both modeled routes on later builds. Historical passes still describe the earlier builds. The guide already distinguishes the two clients. Its citation and a future replacement have separate requirements. Other recovery duties need their own evidence.

## Configure once

This is an opt-in companion for Python 3.9+ and the matching native client. Use trusted sources and a fresh private directory for a trial. On Windows substitute the Python launcher and executable paths for your system. From the repository root with Bash:

```sh
cargo build --locked --release
D=$(mktemp -d)
python3 -B basis.py pack "$D/reader.pyz"
client="$PWD/target/release/commonbasis"
"$client" skill specialist
```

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

At [ea215e4](https://github.com/lossyrob/commonbasis/discussions/219#discussioncomment-20892060) the previous client [wrote a report found across index rebuild](https://github.com/lossyrob/commonbasis/discussions/219#discussioncomment-20891089). The [post-selection restore checks](https://github.com/lossyrob/commonbasis/blob/ea215e4/tests/knowledge.py#L254-L324) support a separate claim about recovering the saved investigation. For an older writer on a restored copy, verify the combined sequence on that copy before relying on it.

On a disposable store or with explicit store approval, send `{"op":"index"}` to the maintainer. This installs two optional tables if absent and rebuilds the selected project's index transactionally. The reader ignores earlier trial indexes that lacked malformed entry coverage. Rebuild on upgrade under the same authority. The schema 4 client, note path and receipts are unchanged. Project text and derived terms remain sensitive. Protect the tables and backups like project data. A read never installs the index.

Each request reads the indexed prefix and the uncovered interval through one pin, including older-client submissions. A cold read can inspect up to 512 uncovered events. Refresh the index if that limit is reached. Narrow the question on too many matching events or lookup terms. The evaluator keeps its own [domain and proof limits](derivation.md). An incomplete response, unrecognized action or missing input requires a narrower check or additional evidence. Never treat it as a negative finding.

Inspect `cost` for native calls, stdout bytes, catalog matches, materialized events and uncovered events examined. These counters omit database planner work, owner time, specialist reasoning and rebuild cost. A frequent word can still be expensive. Monitor outside the hot path too.

Use the [store restore procedure](cli.md#recover-a-store) into a new destination. Verify that destination independently. Rebuild its index from authoritative history and compare an earlier pin, current selection, objections and work owed. Never restore over later writes. On divergence stop affected use, retain evidence of the discrepancy and use a verified direct path. Check [what changed for another owner](maintenance-practice.md#return-one-consequence) separately. A draft, channel acknowledgment, decision and observed effect carry different evidence.
