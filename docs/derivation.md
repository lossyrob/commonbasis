# What still needs checking?

A guide cites Linux step 8. Suppose someone questions that invocation's launcher. Can the team still demonstrate installed-client coverage? Does the guide need work? Would changing the goal to both platforms matter?

[Follow the current citation](launcher.md#citing-an-installed-client) or start at the `guide` check in [the example proposal](../tools/derivation/proposal.json). Try to answer from the [primary sources](comparison.md#reconstruct-the-question) first. Look for uses outside the declared dependencies too.

[Save and rerun an investigation](participation.md) to select the same inputs from the Basis. Try [two requests with identical words](../tools/derivation/replies/README.md) for a different application.

## Run one pinned reading

Use a trusted checkout, Python 3.9+ and an absolute path to a verified [native client](cli.md). On Windows substitute `python` or `py -3` and use your shell's environment and argument syntax. Text and JSON use UTF-8, including redirected output. Only the optional fixture **creates a new local project and writes a proposal**. Run the following from the checkout with Bash. The first command needs a local build, for example from `cargo build --locked`.

```sh
D=$(mktemp -d)
export SIMPLEX_HOME="$D/home"
python3 -B tests/derivation.py --home "$SIMPLEX_HOME" --client "$PWD/target/debug/commonbasis" > "$D/args"
# Read each returned argument literally. Keep the same destination, receipt and pin.
args=()
while IFS= read -r arg; do args+=("$arg"); done < <(python3 -c 'import json,sys; print(*json.load(open(sys.argv[1])),sep="\n")' "$D/args")
T=tools/derivation
read_guide() {
  python3 -B reason.py "$T/guide.json" tools/investigation/p13.json \
    --library "$T/launcher.json" "${args[@]}" "$@"
}
read_guide --json > "$D/earlier.json"
read_guide --change "$T/current.json" --change "$T/objection.json" \
  --before "$D/earlier.json" --policy "$T/material.json" --check guide
```

Use the same changes with `--source docs/launcher.md#citing-an-installed-client` instead of `--check guide`. Try the specific observation `52483285344/1/162363137091/8/verify`, the origin `98b62d9-local` or the relation `installed-v2` as a source. The reverse index includes attempts that **excluded** a candidate and downstream prerequisites. A hit means inspect the explanation. A miss covers only this model. Try `--change "$T/shared.json"` **in place of** the objection. Omit the policy to restore conservative attention. Drop all changes and compare fresh JSON with the first reading to check reversal.

On an authorized existing project, skip the fixture. Get the exact proposal and receipt from [workstream](workstreams.md). Use your own reviewed inputs and replace the generated arguments with these values.

```sh
python3 -B reason.py model.json evidence.json --library relations.json \
  --client ABSOLUTE_PATH --backend PROFILE --project PROJECT_UUID \
  --expect-destination FINGERPRINT --at FULL_PIN --proposal EVENT --receipt UUID --json
```

This opt-in checkout reader uses only `workstream --event` and `reconcile` at the same pin, with [activity](activity.md) off for those client calls. Use it only where this is allowed. Client warnings stop the reading. Use `--unattended-keychain` only for a configured Mac client. The workstream can return connected proposals, native challenges, evidence and reviewed records. The temporary projection contains project text. Use a trusted private temp directory and protect **all** inputs and outputs. Files cannot choose commands or load code. Do not rely on untrusted models, clients or snapshots.

## What to expect

| Input at target B | Either | Guide citation | Both | Windows |
| --- | --- | --- | --- | --- |
| Original | Linux or Windows | Linux | Supported | Supported |
| Question B8 installation | Windows remains | Verify B8 | Verify Linux | Supported |
| Question common step 8 inference | Check at least one | Verify B8 | Check both | Verify Windows |

There is no joint installed TLS example in the declared domain. Inspect `joint.goal.because` under `checks` for the separate reasons. Step 8 lacks TLS, Linux step 10 lacks installation and Windows step 10 was skipped. A complete domain warrants only that bounded exclusion. There could be another example elsewhere.

- **From the work** use `binding`, `workstream.entries`, `workstream.checks` and `checks[ID]`. Compare the reported assessments and objections with `goal`, the separate `citation`, required checks and `route`. Read `inputs` for source descriptions, definitions, reasons, policies' premises and target. A proof names the observation and literal. Each leaf lists supporting and opposing source IDs. Inspect exclusions, open scope and gaps even when a positive route survives.
- **From the outcome** check `reconciliation.consumers[ID].unproven` against `checks[ID].owed`. Each check doubles as a consumer of its prerequisite closure. The [native comparison](outcomes.md) receives one generated projection of the exact proposal. Its `observed` results mean sufficient *direct support under this model*. The owner's reported results remain separately in `workstream`. Read native `reconsider`, reviewed dependencies and objections before relying on either. Conditions can be supported without the team having performed or accepted the check.
- **To return** verify the original sources, the current use and owner. Compare `--before` with the earlier protected JSON from this exact project, destination and proposal. Its digest checks consistency, not authenticity. `changes` distinguishes proof turnover from work now owed or spared. Retain both files. Adapt the suggested `draft` action into a [workstream contribution](workstreams.md#contribute-one-change) only with authorization, the new evidence, revision, rationale, pin and a fresh request. Check whether this revises an earlier assessment. The reader sends nothing.

## Define a relationship

Use the [launcher library](../tools/derivation/launcher.json), [bindings](../tools/derivation/guide.json) and [existing evidence](../tools/investigation/p13.json) as small examples. See [an unrelated application](../tools/derivation/routes/README.md) for an authored join used in two models.

1. Give each observation an immutable key and a target in `inventory`. The observation can have many reports. Preserve its `records` entry with signed `claims` grouped by source ID, e.g. `{"job-1":["passed","!linux"]}`. Use exact revision locators and inference limits in `sources`. Keep `scope` and UTC `through`, optional source-keyed `arrivals` (when known), plain text `notes`, observation-keyed `gaps`, and separate `unknown` or `objections` maps on records. A second report on one invocation does not make another invocation. Source IDs identify accounts, not independent proof. A later interpretation is retrospective. No time ordering is inferred from file order.
2. Map the `target` and `checks` in a format 1 model. A check has a use `source`, `revision`, zero-slot `goal` and `next`. Optionally bind a specific observation `cite` and its one-slot `citation` rule. Unbound checks need an observed native report without a current review prompt. A mapped check's direct conditions and all v1 prerequisites must hold together. Borrowed and reviewed prompts stay visible. To permit absence claims, supply `complete` in the model or evidence with the exact members of each closed target and a reason. An omitted target is open.
3. Supply one or more `--library` files. Use versioned keys, `author`, `why`, named `slots` and a `test`. Libraries declare atom meanings and must agree. Rule names are unique across imports. Preserve prior files when changing meaning. Each version digest includes the definitions it imports and the atom meanings it uses. Recheck whether earlier assertions apply if the meaning changes. For retained proof premises, `changes.reattributed` names changes to the supporting sources, their locators, arrival information or project mappings.
4. Repeat `--change FILE` in order to replace whole `target`, `challenges`, `origins` or `report_scopes` values or update fields of existing check bindings. Any overwritten challenge lists remain in `replaced_challenges`. To apply multiple objections together, put them in one list. Challenge one `atom` with a reason and exactly one of `observation`, `source` or `"unknown":true` for uncertain applicability. To limit access, remove withheld assertions from a **separate** evidence copy, keep the known opportunities and record gaps. Removing positive evidence does not assert the opposite.
5. To import a workstream history premise, map a source key in `origins` to `{"atom":"installed","receipt":"UUID"}` for a connected assessment or `{"atom":"installed","claim":"ID","review":7}` for a returned reviewed revision. A superseded, ambiguous, challenged or non-observed assessment or changed or challenged review questions that source's specified predicate. Inspect the actual note and scope. The mapping is the investigator's judgment.

| Test | Interpretation |
| --- | --- |
| `["some","x",TEST]` | Bind x to each target member. A gap cannot establish a missing predicate. |
| `["has","x","installed"]`, `["has","x","!tls"]` | Require explicit positive or negative support. |
| `["use","installed-v2","x"]` | Apply that exact named definition with positional arguments. |
| `["all",A,B]`, `["any",A,B]` | Combine required conditions or keep alternative proofs. |
| `["is","x","ID"]`, `["distinct","x","y"]` | Select a named opportunity or require distinct identities. |
| `["same","x","y","job"]`, `["before","x","y","step"]` | Compare explicit evidence `attributes` keyed by observation and field. Use nonblank strings, or decimal positions of up to 20 digits for ordering. Missing values cannot join. |

These are finite evidence operations. The author establishes identity, ordering, completeness, independence and the meaning of each source. A disputed positive is conditional. An objection to a negative leaves that exclusion open. Opposite signs conflict. An untranslated import cannot supply support. Inspect the whole tree for simultaneous reasons. An independent proof can suffice despite doubt elsewhere. This does not decide arbitrary logical equivalence or validate the author's model.

## Replace investigation policy

The default directs attention conservatively, including native multiple reports and doubts anywhere in the attempted derivation. [The second author's material policy](../tools/derivation/material.json) uses ordered `any` signals with optional `unless` vetoes, an attention label and a reason. The first match wins. See [available signals](../geometry.py). For multiple reports, explicitly give each receipt a scope label in `report_scopes`. Matching words alone never imply agreement. A `keep` recommendation cannot waive a native prompt or an obligation. Remove `--policy` to restore the default.

Use small trusted files (1 MB per model, change, library or evidence file). Split above 256 opportunities or definitions, 100 challenges, the 30,000-unit validation, derivation and proof budget or 16 MB of saved output. Native comparison limits also apply. A malformed, interrupted or over-budget reading gives no usable partial answer. Return to the original pinned commands and verified files. Recompute affected uses from source before resuming. No store migration, policy installation or rollback of project history is needed.
