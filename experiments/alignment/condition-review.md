# Can separate checks establish one promise?

13 December 2026 · Design exercise for the [inventory example](../../docs/design/conditions.md#inventory-example). I used the existing [reviewer at cdb217b](https://github.com/lossyrob/simplex/blob/cdb217bb9185fa4d5f1e467235085f6a444a8e1a/experiments/alignment/replay.py#L39-L45). The observations are synthetic.

## One condition, three runs

The draft promises that the example exposes an inventory conflict **while** preserving the result for A and B. I held the code and README fixed and changed the incoming observations in memory.

| Batch | Direct inventory conflict | Result for A and B | Reviewer action |
|---|---|---|---|
| Earlier snapshot only | No | Established | Review |
| Current audit and a competing claim about the approved digest | Yes | Conflict | Review |
| Supplied current and earlier audits | Yes | Established | Propose the wording |

If we retained just “inventory conflict seen” and “A and B established,” the first two runs together could look sufficient. Neither run showed what the reader was promised. The third did. A revision alone cannot distinguish them.

The existing checker handles this example correctly. Each call evaluates both parts in one report. This gives us a constraint on a future graph. When decomposing a promise, keep the relationship between the observations that support it. Some promises allow separate checks. This sentence requires one demonstration.

### Reproduce

Run from the project root at `cdb217b` or a checkout with the same trial files.

```sh
python3 -B - <<'PY'
import sys
sys.path.insert(0, "experiments/alignment")
from replay import HERE, ROOT, inventory_conflict, read_rows, run

audit, prior = read_rows(HERE / "arrivals.ndjson")
challenge = dict(audit, id="digest-dispute", source="Synthetic digest dispute", expr="not approved")
text = (ROOT / "README.md").read_text(encoding="utf-8")
for label, batch in [
    ("earlier only", [prior]),
    ("two disputes", [audit, challenge]),
    ("standard", [audit, prior]),
]:
    result, _ = run(text, batch)
    data = result["comparisons"]
    conflict = "inventory" in data["closed"]["direct_conflicts"]
    pair = data["pair"]["if_included"]
    state = next(p["state"] for p in result["passages"] if p["claim"] == "selection-summary")
    print(label, conflict, pair, inventory_conflict(data), state)
PY
```

## Proposed comparison for review

**Hypothesis.** A reviewer starting from a change to a dependency can find the downstream promise sooner if the connection is explicit. The added task of maintaining the link could outweigh that benefit.

Use a fresh example outside the inventory case. Prepare expected actions before the reviews, out of sight of both reviewers. Include a consequential revision, a harmless edit in the same source and a withdrawal. Both reviewers receive the [same question](../../docs/iterations/01-pending-work.md#what-would-count-as-learning), target, sources, pending changes, time budget and access to ordinary search. Use isolated copies without these notes or prior verdicts.

- **Prose.** Place a short handoff in the repository describing the condition, the sources and why the dependency matters.
- **Linked.** Keep the same handoff in the same place. Add a path from the changed source to that condition in a small Markdown index. Record how long it took to prepare and update the index.

Start with the change in the source. Leave the affected passage and handoff out of the prompt. Record time to first correct identification of the downstream promise, the evidence cited and the recommended action. If the reviewer misses it, record a miss at the time limit. Then reveal the revision or withdrawal and record what they reconsider and what they leave alone. A correct response may be to amend pending work, narrow a claim, or retain a previous judgment with its original scope.

Compare missed dependencies, incorrect acceptance, unnecessary holds and duplicate work. Include time to author and maintain the handoff, review time and demands on the operator. Record any shared framing or clues. If both get the same result and prose is cheaper overall, keep prose. If the link helps discovery but creates spurious work, narrow its scope. A single successful comparison justifies another trial within that scope.

**Status.** The three runs above are reproducible. The fresh comparison has not run. It tests the cost and value of finding a condition from a changed source. It cannot establish that the condition captures all of the operator's intent.
