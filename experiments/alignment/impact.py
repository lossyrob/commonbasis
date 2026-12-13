"""Try new observations against the catalog cases without changing the cases.

Run from this directory or by path. The original catalog treats each case as
an independent scenario. Only new observations travel across those boundaries.
"""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "catalog"))
from check import check, formula, load, names


def _connected(seed, symbols):
    """Find observations connected through shared propositions, in either order."""
    found = set()
    while True:
        adjacent = {key for key, terms in symbols.items() if terms & seed} - found
        if not adjacent:
            return found
        found.update(adjacent)
        for key in adjacent:
            seed.update(symbols[key])


def review(model, arrivals):
    """Return conditional results. No observation gains standing from this call."""
    records = model["records"].copy()
    terms = {}
    for entry in arrivals:
        key = entry["id"]
        record = {k: v for k, v in entry.items() if k != "id"}
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Missing observation id")
        if key in records:
            if records[key] != record:
                raise ValueError(f"Conflicting contents for {key}")
            continue
        if record.get("kind") != "observation" or not record.get("source", "").strip():
            raise ValueError(f"{key} needs an observation with a source")
        if not isinstance(record.get("scope"), dict) or not record["scope"]:
            raise ValueError(f"{key} needs a scope")
        terms[key] = names(formula(record["expr"], model["atoms"]))
        records[key] = record

    comparisons = {}
    for case in model["checks"]:
        if case["mode"] != "evidence":
            continue
        before = check(model, case)
        target = model["scopes"][case["at"]]
        reachable = names(formula(model["goals"][case["goal"]], model["atoms"]))
        existing = {k: names(formula(records[k]["expr"], model["atoms"]))
                    for k in before["used"]}
        scoped = {k: t for k, t in terms.items() if records[k]["scope"] == target}
        linked = _connected(reachable, {**existing, **scoped})
        candidates = sorted(linked & scoped.keys())
        trial = dict(case, use=case["use"] + candidates)
        after = check(dict(model, records=records), trial) if candidates else before
        # Keep the trigger legible. A batch can conflict even when no single
        # new observation contradicts a premise on its own.
        clashes = {}
        if after["status"] == "conflict":
            for key in candidates:
                for premise in before["used"]:
                    pair = dict(case, use=[premise, key], ask=[])
                    if check(dict(model, records=records), pair)["status"] == "conflict":
                        clashes.setdefault(premise, []).append(key)
        comparisons[case["id"]] = {
            "before": before["status"], "if_included": after["status"],
            "premises": before["used"], "candidates": candidates,
            "direct_conflicts": clashes,
            "scope_mismatch": sorted(k for k, t in terms.items()
                                     if k not in scoped and t & reachable),
            "questions_before": before["questions"], "questions_after": after["questions"],
        }
    return comparisons


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "arrivals.ndjson"
    print(json.dumps(review(load(), read_rows(source)), indent=2, ensure_ascii=False))
