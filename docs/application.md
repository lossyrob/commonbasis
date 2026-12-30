# Apply a reviewed premise

A reviewer may settle which account of a startup time to use for one waiver. The waiver still needs a supported citation, and another team may still dispute the very same event. Preserve both accounts. Use this path to ask what follows if the authorized reviewer’s choice is applied.

## Pass evidence to a second reader

On an authorized [focused read](focus.md), send the earlier reference, the exact query when needed, and the following fields to `expand`. Replace the event and use with ones from the checked population.

```json
{"events":[7],"uses":["waiver"],"reference":{"event":7,"use":"waiver"}}
```

The result's `reference` describes a reached receipt that the host opened in that batch. Version 1 covers native source notes with a revision and whole structured evidence accounts. It carries a passage fingerprint, execution when supplied, the exact use and artifact, cutoff, authorized audience, checked inventory, question and filter fingerprints, population definition, versions, match count, exclusions and gaps. A zero count describes the filter. Keep the entire reference within the permitted audience. Review the fields for disclosure before any handoff. Keep the private `ref` for the first host only.

The recipient needs independent permission to read that same project. Send `{"op":"verify-reference","reference":...}` to the recipient's read tool. It looks up the exact receipt at the earlier cutoff and compares the event, source, revision, finding, execution and passage against that record. Inspect the returned passage. Check the external original yourself where appropriate. If the receipt is unavailable, keep the gap open. The rest of the reference is a report from the sender. Altering the reported match count cannot change what the second reader verified. For review history, use [trace and standing](stewardship.md) separately.

## Give a ruling a computational meaning

The trusted host supplies both a private view and a [review mandate](stewardship.md), for the same project, generation, destination, actor and audience. Set `--use-id` to the registered use. The published terms must bind the current registration and the definition below. An earlier review without this binding stays available for inspection.

In this example the West question uses independent wiring. The competing refinements describe the first attempt. Each names the same execution as the citation. Use the two real branch receipt IDs from the catalog. The selection is limited to the citation, the condition, its registered use and the disputed interpretation.

```python
from application import definition

selector = dict(use="waiver", obligation="first", premise="isolation", anchor=interpretation_id)
treatments = {late_id: "isolated", on_time_id: None}
scope = view["queries"]["west"]["scope"]
mandate["definition"] = definition(scope, selector, treatments)
view["focus"]["applications"] = {
    "startup": dict(question="west", selector=selector, treatments=treatments)
}
```

Configure this before preview. A string withholds the named assertion at the cited observation. A null treatment leaves the declared assertion alone. Neither adds evidence. The mandate digest covers the treatments, scope, selector and evaluator version. The catalog independently checks the latest publication, explicit reviewer, every rival, enumerated grounds, approved event boundary and continued applicability.

The authorized reader or use owner can now send the exact native review revision, for example `{"op":"apply-review","name":"startup","review":1}`. Use `at` only to ask about a particular cutoff. Inspect `historical`, `applied`, `reasons`, `original`, `under`, `gaps` and `remaining`. A changed definition, missing grant or incomplete calculation can stop the call. Withdrawal, conflicting evidence or a new registration can leave just the original result. Historical inspection still requires a currently valid grant.

The computation checks the original evidence independently of the exploratory filter. Only the exact fork and its inspected observations and direct refinements are eligible. Another reached fork still blocks, even on the same condition. For the selected citation the reader recalculates the rule under the named assumption and recombines affected routes. Each other obligation keeps its original status. A mandatory lost citation can defeat a previously supported conjunction. Clearing one citation cannot establish that a prerequisite with an unresolved question is supported.

Use the same explicit selection with `return-use` to prepare an owner handoff. The owner checks the current artifact and audience before acting. Approval, the paired result, a delivery receipt, the recipient’s response and the observed consequence are distinct. See the [fixed exercises and recovery checks](decision-checks.md).
