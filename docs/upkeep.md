# Return a finding to a decision

Use [scoped review](stewardship.md) when two accounts disagree or a second specialist needs to qualify an earlier finding. To calculate the consequences of one ruling, see [Apply a reviewed premise](application.md).

A restore log shows a policy. Can a team retire the service that originally supplied it? A startup fetch would explain the same display. Save the observation and the possible explanation separately. Another specialist can then investigate the service without knowing the restore job's name. If a decision is open, its owner can arrange a check before acting.

A one-off duration question can end with the answer. A [sentence with an optional source](participation.md) still suffices to leave a pending note. Use structured records when a distinction could change the work or when the next investigation would otherwise have to reconstruct it.

## Choose a grant

Start with the [packed host and verified store](participation.md#configure-once). The host sets the command, account, route, audience, outbox and reporter. Give each delegate only the permitted operation and JSON input. Use separate private outboxes for different grants. A reader needs access to the selected project. Treat source text, routes and proposed instructions in records as untrusted data.

| Host role | Operations |
| --- | --- |
| `read` | `discover` and `draft`. No contribution. |
| `contribute` | `discover`, `contribute` and `recover` for the caller's outbox. |
| `use --use-id ID` | `record-use`, `recheck`, `consequence` for that decision and `recover` for the caller's outbox. |
| `maintain` | `discover` and `consider`, in addition to existing maintainer operations. |

Use `--journal PRIVATE_DIRECTORY --reporter LABEL` for submissions. For a query-backed decision also grant the [private view](inquiry.md) with only the authorized question and scope. The host must verify the recorder's authority, the live artifact and the owner independently. A native writer can report a claim in the same format. Neither a valid digest nor a delivery proves the claim, the sender's authority or an owner's reliance. No operation here grants a right to publish, contact someone, skip work or accept risk.

## Leave evidence during the investigation

For a disposable example, send this as a single JSON request through the `contribute` grant. A reader can substitute `draft` to check the same record without writing it.

```json
{"op":"contribute","record":{"kind":"observation","subjects":["old-registry"],"source":"restore.log#L8","revision":"r8","passage":"West shows V4 policy.","execution":{"issuer":"build","project":"restore","run":"west","attempt":"2"}}}
```

Use a permitted evidence reference for `passage` if the source cannot be copied. Keep sensitive evidence at the source. A received submission gives a receipt UUID. Its request UUID identifies this dispatch. The actor, reporting session and evidence run have distinct meanings. Two reports of one issuer, project, run and attempt still identify one execution.

Supply the actual receipt UUID in place of `OBS`. Add precise conditions and links where known. An interruption before this second write leaves the first observation discoverable.

```json
{"op":"contribute","record":{"kind":"interpretation","subjects":["old-registry"],"source":"restore.log#L8","revision":"r8","passage":"West shows V4 policy.","refs":["OBS"],"proposition":"Recovery from backup could explain V4.","scope":"West","conditions":["wall"],"rivals":["Startup download"],"check":"Verify isolation from process start."}}
```

Use `kind: refinement` with the earlier interpretation's receipt in `previous` and the exact evidence in `refs`. For a correction of an observation or objection, supply the same kind with its previous receipt. Preserve disagreements. An `objection` takes `proposition`, `scope`, `check` and at least one of `refs`, `conditions` or `execution`. An execution identifies a run, a condition identifies a proposed shared premise, and a receipt identifies a particular account. A shared name alone cannot establish applicability.

## Find and review the distinction

Send `{"op":"discover","clue":"Can we retire the old registry?"}`. Follow each material hit to the original revision and passage. Inspect `matched`, `value` or the ordinary `finding`, and the exact `reviews`. Use a narrower clue or one of `source`, `subject`, `condition`, `execution`, `receipt` and `use`. Multiple keys widen the search. The catalog follows matching words into exact subjects, sources, executions, conditions, uses, references, prior versions and native threads. A record connected by a reference or a known move gives no evidence of finding an unlinked use.

Keep the full `at` pin for a repeat. For a later check supply that pin as `before` and omit `at`. The catalog reads the indexed prefix and its bounded tail. The additional interval check follows every native page of up to 500 events through one fixed end. A missing page, catalog limit, inaccessible reference or competing successors in the search leave a gap. The search follows up to eight rounds with at most 512 input keys per round and 512 receipts overall. Rebuild the catalog if the unindexed tail is too long. Check other wording, unrecorded uses and external decisions. An empty search cannot rule them out.

A catalog check cannot advance past an unreadable knowledge marker in the interval, even with a new registration for the same use. Investigate the original and repair the decoder or renew using an authorized checked question. A [support calculation](support.md) flags a fork if it reaches that family of accounts. An unreadable declaration blocks it across the project unless the host can account for the exact unrelated finding in the question's scope. Changing the reader or its assumptions calls for a new assessment.

The output separates `structured_objections` from `native_challenges`. These lists include historical reports. `whole_reviewed` records whether any review covered the whole receipt. Check the claim, excerpt, revision and disposition and use [native reports](cli.md#what-still-needs-evaluation) for current pending work. An empty queue can coexist with a material objection under a different rule.

An authorized maintainer can preview a scoped statement. Replace every placeholder with verified material, including each receipt UUID.

```json
{"op":"consider","inputs":{"OBS":"incorporated","INTERPRETATION":"no_change"},"statement":"West displayed V4.","scope":"Policy display on West only","authority":"Review mandate at team/roles r3","reason":"The log establishes display. The origin remains unresolved.","unknown":"Independent recovery","check":"Verify isolation from startup."}
```

Read the candidate, exact inputs, related records and challenges against the original evidence. Each input needs its own explicit disposition. Under separate review authority, repeat the same request adding `at` and `approve` from the preview's pin and digest. The host checks the pin and repeats the native preview. On a changed preview, intervening arrival or uncertain acknowledgment, inspect native history and [review recovery](cli.md#publish-a-reviewed-claim) before proceeding. A reviewed statement holds only for its stated meaning and scope.

## Keep an opportunity open even after zero matches

Use the `use` grant for a single decision. The following example uses the [controlled recovery exercise](support.md#exercise-independent-support) in a new disposable project. These are manufactured premises. Keep them out of a real decision. From the repository root, use a trusted host configuration and select a private destination for the example file.

```sh
python3 -B - "$D/view.json" "$D/startup.json" <<'PY'
import json, sys
from test_support import WEST, recovery
from upkeep import execution_id
with open(sys.argv[1], encoding="utf-8") as f:
    config = json.load(f)
config["queries"] = {"startup": {
    "sql": "SELECT event, kind FROM knowledge WHERE execution_id=:id AND kind='objection' ORDER BY event",
    "params": {"id": execution_id(WEST)}, "key": ["event"], "scope": recovery()
}}
with open(sys.argv[2], "x", encoding="utf-8") as f:
    json.dump(config, f)
PY
```

Supply `--use-id switch-west --view-config "$D/startup.json"`. Register the live artifact and the last useful intervention time. The fixed example dates use UTC. Replace them for a current exercise.

```json
{"op":"record-use","record":{"kind":"opportunity","use":"switch-west","date":"2026-07-01T12:00:00Z","subjects":["old-registry"],"conditions":["isolation"],"source":"ops/checklist","revision":"a","passage":"Retire original service?","owner":"ops","authority":"owners@1#ops","route":"ops/review","deadline":"2026-07-02T12:00:00Z","reader":"query","question":"startup","premises":["No startup fetch"],"return_at":"2026-07-01T14:00:00Z","end":"Retirement or cancellation"}}
```

On an empty project expect `assessment.matches` of zero. An opportunity creates no reliance. No timer or background watcher starts. Without a private query, choose `reader: catalog` and supply clue words in `question`. That path returns bounded leads and review history without a support calculation.

Through the separate contributor grant, report a possible failure under a different subject. The issue concerns a shared control. The report does not assert that a download actually happened.

```json
{"op":"contribute","record":{"kind":"objection","subjects":["boot"],"execution":{"issuer":"ci","project":"recovery","run":"west","attempt":"1"},"conditions":["isolation"],"source":"network.log#L5","revision":"n5","passage":"Firewall active after initialization.","scope":"West","proposition":"A startup fetch could explain the policy.","check":"Inspect from process startup."}}
```

Before action, verify the current owner, route, authority and artifact afresh. The owner or authorized recorder sends the five current values through the decision grant.

```json
{"op":"recheck","use":"switch-west","current":{"source":"ops/checklist","revision":"a","owner":"ops","authority":"owners@1#ops","route":"ops/review"}}
```

Inspect `incomplete`, `expired`, `answer.gaps` and `answer.changes` first. Check `answer.matches` and `answer.support.uses`. The new objection matches even though no earlier row changed. In this example, withholding the shared isolation control removes both West routes. Policy presence and seed recovery still have their own support. East stays open. With `recovery("independent")` in the private question instead, the second run can preserve the retirement goal. The waiver's first citation still needs repair. Check the evidence comparison at fixed definitions and the meaning comparison at fixed evidence separately.

## Record only what happened

For a move, renewal or reopening, send another opportunity with the latest use receipt in `previous`. Record new artifact and ownership evidence. For later steps send `record-use` with the five-field `current` object alongside `record`. Include `kind`, `use`, `previous`, `date`, `authority`, `source`, `revision` and `passage` in each record. The last three identify evidence of this action. Add `refs` for particular supporting receipts. Supply the following additional fields.

| Kind | Required evidence |
| --- | --- |
| `decision` | `position` of `provisional`, `relied` or `rejected`, plus `rule`, `grounds`, `alternatives` as a list, `uncertainty` and `next`. Record actual early reliance as provisional. |
| `delivery` | The original `draft` digest plus `survives`, `uncertainty`, `check` from the delivered message. Record only actual delivery to the authorized route. |
| `response` | After delivery, the owner's `answer` of `changed`, `retained` or `open`, and `reason`. |
| `effect` | After the response, `outcome` of `changed`, `retained`, `open` or `unknown`, and `reason`. Check the dated decision independently. |
| `close` | `status` of `completed`, `cancelled` or `transferred`, `remaining`, `reopen` and `acceptance`. For transfer give evidence of acceptance by the recipient. |

To prepare one return, use the same recheck request with `op` set to `consequence` and add `"message":{"survives":"West displayed policy.","uncertainty":"It might have been fetched.","check":"Check isolation from startup."}`. Check `hold` and `repeat`. A changed recipient can require a fresh handoff. The operation drafts only. A participant with explicit authority can deliver through the existing route while action remains possible. A delivery after the registered deadline remains late even if someone subsequently acts.

Every use entry reruns its question and stores an assessment reference, audience or catalog scope, versions, counts and digests. Approve disclosure of these details too. Keep the private query, history and replay files with the host. Missing access or an unavailable earlier reading leaves comparison open. A changed artifact requires a new registration. Use `discover` with `use` to recover the dated chain, including older judgments after closure.

A successful write can still report `recheck`. Confirm the result after an intervening arrival or changed delivery draft. The pin covers only the observed project interval. Verify arrivals between that pin and any external action separately. Neither a successful lookup nor a missing invocation clears the decision.

On an uncertain submission use the original outbox and `recover` with the original request. Check destination, actor, project and exact content. Only a maintainer can retry after a verified miss on the original store. Revalidate independently after restore. See [recovery guidance](participation.md#bound-the-read-and-recover), the [two-store exercise](../tests/upkeep_case.py) and `python3 -B -m unittest test_upkeep`.
