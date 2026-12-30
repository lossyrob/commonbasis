# Does the cited example still hold?

A guide cites [Linux step 8](launcher.md#citing-an-installed-client) to show that the installed entry point ran. Suppose someone questions whether that invocation used the launcher. A Windows invocation can still demonstrate installed coverage on *some* platform. Before repeating the Linux citation, verify the dispatch or replace that citation. The two-platform requirement also needs work.

The host checks all declared uses at the requested pin. An investigator can ask for a filtered list, including a list that turns out empty, without selecting which uses or challenges the calculation sees. The conclusion is conditional on the host's evidence and definitions. A checked route confers no approval or release authority.

## Try the example

Use a disposable, authorized project and the [packed reader](participation.md#configure-once). The host needs a [private view configuration](inquiry.md) and the read role. No contribution, native write or published question is required. The following example starts from the repository root with a trusted Python 3.9+ checkout. Use the host's existing private view configuration as the first file. Give a new private file as the second. Keep these files out of the repository.

```sh
python3 -B - "$D/view.json" "$D/example.json" <<'PY'
import json, sys
from test_support import launcher
with open(sys.argv[1], encoding="utf-8") as f:
    config = json.load(f)
config["queries"] = {
    "guide": {
        "sql": "SELECT event, kind FROM knowledge WHERE kind=:kind ORDER BY event",
        "params": {"kind": "observation"},
        "key": ["event"],
        "scope": launcher()
    }
}
with open(sys.argv[2], "x", encoding="utf-8") as f:
    json.dump(config, f)
PY
printf '%s\n' '{"op":"query","name":"guide","save":true}' |
  "${reader[@]}" read "${store[@]}" --view-config "$D/example.json" > "$D/answer.json"
python3 -B - "$D/answer.json" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as f:
    answer = json.load(f)
print(answer["at"], answer["gaps"])
for name, check in answer["support"]["uses"].items():
    print(name, check["goal"]["impact"], check["route"]["impact"])
    for key, citation in check["citations"].items():
        print("  citation", key, citation["impact"])
PY
```

On an empty project the query returns no observations. The host supplied the [historical evidence](../tools/investigation/p13.json), [rules](../tools/derivation/launcher.json), [current citation](../tools/derivation/current.json) and a [hypothetical challenge](../tools/derivation/objection.json). The project and evidence cutoffs are separate. Look under `support.uses` for these results.

| Use | Goal | Combined obligations |
| --- | --- | --- |
| `either` | survives via Windows | survives |
| `guide` | survives via Windows | lost_last for the specific Linux citation |
| `windows` | survives | survives |
| `both` | lost_last | lost_last |
| `joint` | unknown | unknown, no baseline qualifying installed TLS run |
| `handoff` | unknown | unknown, the [proposal](../tools/derivation/proposal.json) requires `guide` and the example has no independent handoff report |

Inspect `guide.goal.withheld.proofs`. The remaining witness is step 8 of job 162363137023. Step 10 of the Linux job used a debug executable. Try `launcher("shared")` in a new configuration to challenge the inference both platforms use. Both witnesses then lose support. Use `launcher(None)` to remove the hypothetical. These exercises make no claim that a bypass occurred.

## Read a support result

Each use has a zero-argument `goal`, one calculation for each required citation, and a combined `route` requiring the goal, citations and prerequisite routes. Follow `requires` to the other uses. Follow `use.source` and `revision` to the artifact and `next` to the proposed check.

- `stated` uses the declared evidence with any existing disputes already in those records. `withheld` also applies the supplied and newly recovered objections. A contested positive becomes conditional and cannot supply a proof. A contested exclusion may reopen an alternative. Follow `because` to the supporting and opposing source IDs, explicit unknowns, gaps and unresolved imports.
- `survives` means at least one sufficient route remains. `lost_last` requires prior support, a closed inventory and no possible remaining route under this challenge. `unknown` includes missing rules, unsupported baselines, uncertain alternatives and unresolved coverage. `possible` records whether a route could still be available under the modeled premises. It does not settle real-world truth.
- Read `gaps` first. Unresolved candidate coverage makes all impacts in this reading unknown. The calculation trees remain available for diagnosis. `coverage` describes only the declared evidence. Compare its date to the host's full project pin in `through`. Follow `leads`, `selections` and `challenges` back to their events. For example, send `{"op":"inspect-event","at":"FULL_PIN","event":7}` with the actual pin and event through the same authorized host. Verify the passage and revision before relying on the result.

## Declare a question independently of its SQL

The trusted host supplies `queries.NAME.scope` alongside `sql`. A specialist with the separate author grant can also name that scope with `"proof":"NAME"` in a new query. The request cannot replace the scope. The two [example constructors](../test_support.py) return complete JSON-compatible declarations.

| Field | Meaning |
| --- | --- |
| `format`, `target` | Version 1 and the exact evidence target. |
| `evidence`, `libraries` | The [relations format](derivation.md#define-a-relationship). Include all candidate observations, source locators, signed claims, conditions and unknowns. Put the optional closure declaration in `evidence.complete[TARGET]` with exact `members` and `why`. Leave it open when uncertain. |
| `population` | Every use keyed by stable ID. Supply `source`, `revision`, `next`, `cites` and `requires`. The last two are lists of observations and prerequisite use IDs. An optional `receipt` watches that account for native replies. |
| `checks` | Bind a use ID to `goal` and optional `citations` mapping each cited observation to its one-argument rule. An absent binding leaves that obligation unknown. A citation by itself never supplies the rule. |
| `executions` | Map each observation to the exact evidence execution with text fields `issuer`, `project`, `run` and `attempt`. Use explicit null only for evidence unrelated to an execution. Missing identity leaves a gap. Multiple reports share one observation. Distinct opportunities within a single execution need distinct selectors in `parts`, e.g. job, step and exercise. |
| `origins` | Optional map from source ID to `{"receipt":"UUID","part":"unique excerpt"}` or `{"claim":"ID","review":7}`. Omit `part` to watch a whole receipt. Claim selections include earlier revisions. A changed current revision requires a new reading. |
| `conditions` | Map a shared condition to a list of affected premises, e.g. `{"isolation":[{"source":"control","atom":"isolated"}]}`. The host declares which claims depend on that control. The objection must also identify a relevant execution or link to a mapped source receipt. |
| `objections` | Optional map from a recovered receipt UUID to the same kind of premise list. Use `observation` in place of `source` for a specific opportunity. This mapping is a human judgment about applicability. Inspect the original before changing it. |
| `challenges`, `accounted` | Optional explicit [what-if challenges](../tools/derivation/shared.json) with reasons, and receipt-keyed explanations for otherwise unclassified accounts. An explanation cannot dismiss a pending native challenge or a structured objection. |
| `outside` | Optional host judgments about unreadable declarations. For each excluded receipt UUID give `{"finding":"DIGEST","reason":"Why unrelated to this question"}`. Compute the digest with `investigate.digest(event["finding"])` on the exact original event. |

Two corrections of one observation leave a gap when this question reaches the observation or either correction. The reader follows the predecessor in both directions and preserves all alternatives. An unrelated fork leaves this proof alone.

An unreadable declaration might hide an applicable challenge. It blocks all checked questions by default, including after rebuild. Inspect its original event and sources. Prefer repairing the decoder. Only when the host has independent grounds for excluding that specific finding may it add an entry in `outside` to this question. The result retains the event, gap and reason. The judgment changes the definition and must be checked on reuse. A wrong digest fails the read. A missing receipt or one reached by the proof still leaves a gap. Neither a SELECT nor a contribution can authorize an exclusion.

The checker follows exact execution IDs in structured records, exact execution digests as whitespace-separated tokens or whole source or revision values in ordinary notes, named controls, incoming references and native replies. It uses the [native excerpt and selection rules](../src/store/review.rs) for claim origins. A partial review leaves the remainder open. A whole review on a different claim cannot discharge this one. A structured disagreement stays visible even after review. Missing links, unnamed uses, ambiguous prose and outside evidence need separate investigation. Verify the completeness declaration against primary sources.

## Exercise independent support

In the example configuration substitute `recovery("shared")` from `test_support` for `launcher()`. The [fixture](../test_support.py) represents two regional recovery attempts and a shared startup control. In a separate controlled exercise, the structured objection in `test_support.OBJECTION` identifies the first attempt under a different name. Even the observation-only SQL above cannot hide it from the calculation. For a read-only hypothetical use `scope["challenges"] = [dict(source="control", atom="isolated", reason="Check isolation from startup")]` on that declaration before saving it.

| Second drill's dependence | `retire` goal | First citation in `waiver` |
| --- | --- | --- |
| `shared` | lost_last | lost_last |
| `independent` | survives | lost_last |
| `unspecified` | unknown | lost_last |

Presence and seed recovery still have evidence for their own uses. East remains open. The example holds the two citations fixed. Inspect the alternative's wiring evidence before calling it independent. The owner decides whether work can change.

Run `python3 -B -m unittest test_support` for disposable, in-memory checks. The checker limits a scope to 1,000,000 encoded bytes, 256 uses and 10,000 projected rows read, counting repeats. The `candidates` count adds those `projection_rows` to `evaluated`, the attempted bindings of `some` and the fixed citation evaluations in both readings. The [evaluator limits](derivation.md) and the host's result limits also apply. An interrupted or oversized read gives no partial answer. Split a large question only where its alternatives and dependencies can still be accounted for together.
