"""Crank 7. Challenge build matching in memory. Never edit the catalog or README."""
from copy import deepcopy
from unittest.mock import patch

from impact import HERE, check, load, read_rows, review
import replay
import test_propagation


def label(scope, build):
    if build == "omitted":
        scope.pop("build", None)
    else:
        scope["build"] = build


def probe(plan, observation, *, stale=False):
    """Hold other fields fixed and isolate one positive observation at B."""
    model = load()
    label(model["scopes"]["preview"], plan)
    record = model["records"]["run_B"]
    label(record["scope"], observation)
    if stale:
        record["scope"]["snapshot"] = "s0"
    model["goals"]["b"] = "serve_B"
    case = dict(id="b", mode="evidence", goal="b", at="preview", use=["run_B"])
    direct = check(model, case)["status"]
    model["checks"] = [dict(case, use=[])]
    candidate = review(model, [dict(record, id="incoming")])["b"]
    if direct != candidate["if_included"]:
        raise ValueError("Direct and conditional checks disagree")
    return direct


def consumers(build):
    """Start with r7 on A and r6 on B. Vary only the visible labels."""
    model = load()
    audit = read_rows(HERE / "arrivals.ndjson")[0]
    if build != "original":
        label(model["scopes"]["preview"], build)
        for key in ("run_A", "manifest", "older_B", "inventory"):
            label(model["records"][key]["scope"], build)
        label(audit["scope"], build)
    # Use the earlier B record everywhere the hypothetical fresh B test was used.
    checks = {c["id"]: c for c in model["checks"]}
    for name in ("pair", "fleet", "closed"):
        case = checks[name]
        case["use"] = ["older_B" if k == "run_B" else k for k in case["use"]]
    pair = check(model, checks["today"])["status"]
    with patch.object(test_propagation, "load", return_value=deepcopy(model)):
        fleet, remaining = test_propagation.replay("run_A", "manifest", "inventory")
    with patch.object(replay, "load", return_value=model):
        result, _ = replay.run((replay.ROOT / "README.md").read_text(encoding="utf-8"), [audit])
    states = {r["claim"]: r["state"] for r in result["passages"]}
    if states["opening"] != "propose" or result["comparisons"]["credential"]["before"] != "open":
        raise ValueError("Unrelated controls changed")
    return pair, fleet, remaining, states["selection-example"], states["selection-summary"]


def experiment():
    # The last two columns are independent assumptions supplied for this trial.
    # Identical visible labels can hide different promises and different proof.
    both = {"r6", "r7"}
    current = {"r7"}
    cases = [
        ("r7", "r7", current, current), ("r7", "r6", current, {"r6"}),
        ("r7", "omitted", current, set()), ("omitted", "r7", None, current),
        ("omitted", "omitted", None, set()), ("unknown", "unknown", None, set()),
        ("omitted", "omitted", both, both),  # Build independence justified separately.
        ("all", "r7", both, current), ("all", "all", both, current),
        ("all", "all", both, both), ("r7", "all", current, both),
    ]
    print("plan, observation, required, supported, checker, justified")
    for plan, observation, required, support in cases:
        enough = required is not None and required <= support
        print(plan, observation, sorted(required or ()), sorted(support), probe(plan, observation),
              "entailed" if enough else "open")
    if probe("all", "all", stale=True) != "open":
        raise ValueError("Earlier snapshot counted")
    for build in ("original", "omitted", "unknown"):
        print(build, "pair, fleet, remaining work, README decisions:", *consumers(build))


if __name__ == "__main__":
    experiment()
