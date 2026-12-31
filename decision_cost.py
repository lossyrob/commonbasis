"""Compare a small finite set of investigations under the caller's joint scenarios."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache

from compare import fields, index, require, text


def amount(x, *, whole=False):
    require(type(x) in ((int,) if whole else (int, float)) and 0 <= x <= 10**12, "invalid amount")
    return Fraction(str(x))


def budget(item):
    remaining, reserve, required = [amount(item[k], whole=True) for k in ("remaining", "delivery", "required")]
    return int(remaining - reserve - required)


def compare(model, available):
    """Enumerate contingent sequences. Do not assume independent losses or signals."""
    fields(model, "assumptions checks scenarios")
    text(model["assumptions"])
    checks = index(model["checks"])
    require(len(checks) <= 6, "compare at most six checks")
    costs = {}
    for key, check in checks.items():
        fields(check, "time cost", ["needs"])
        require(amount(check["time"], whole=True) > 0, "give a positive duration")
        costs[key] = amount(check["cost"])
        needs = check.get("needs", [])
        require(isinstance(needs, list) and key not in needs and set(needs) <= checks.keys(),
                "unknown prerequisite")
    cases = model["scenarios"]
    require(isinstance(cases, list) and 1 <= len(cases) <= 64, "give up to 64 scenarios")
    actions = index(cases[0]["loss"]).keys()
    require(len(actions) <= 16, "split the comparison")
    weights, losses = [], []
    for case in cases:
        fields(case, "weight loss observations")
        weights.append(amount(case["weight"]))
        require(weights[-1] > 0 and index(case["loss"]).keys() == actions
                and index(case["observations"]).keys() == checks.keys(), "inconsistent scenarios")
        losses.append({a: amount(cost) for a, cost in case["loss"].items()})
        for observation in case["observations"].values():
            require(len(text(observation).encode()) <= 128, "shorten observation labels")

    @lru_cache(None)
    def solve(group, done):
        total = sum(weights[i] for i in group)
        now, action = min((sum(weights[i]*losses[i][a] for i in group)/total, a) for a in actions)
        left = available - sum(checks[k]["time"] for k in done)
        best, plan = now, dict(act=action)
        first = {}
        for key in sorted(checks.keys() - done):
            c = checks[key]
            if c["time"] > left or not set(c.get("needs", [])) <= done:
                continue
            outcomes = defaultdict(list)
            for i in group:
                outcomes[cases[i]["observations"][key]].append(i)
            price, branches = costs[key], {}
            for outcome, subset in outcomes.items():
                loss, branch, *_ = solve(tuple(subset), done | {key})
                price += loss * sum(weights[i] for i in subset) / total
                branches[outcome] = branch
            first[key] = float(price)
            if price < best:
                best, plan = price, dict(check=key, then=branches)
        return best, plan, first, dict(act=action, loss=now)

    best, plan, first, now = solve(tuple(range(len(cases))), frozenset())
    return dict(available=available, immediate=dict(now, loss=float(now["loss"])), first=first,
                plan=plan, loss=float(best), improvement=float(now["loss"] - best),
                infeasible=sorted(checks.keys() - first.keys()),
                scope="Conditional on the supplied scenarios. Include both errors, delay and overlap. "
                      "Costs add, elapsed time consumes a fixed budget. Ties favor stopping.")


def weigh(choice):
    fields(choice, "remaining delivery required now alternatives choose because reverse", ["model", "warning"])
    left = budget(choice)
    for k in ("now", "choose", "because", "reverse"):
        text(choice[k])
    alternatives = index(choice["alternatives"])
    for item in alternatives.values():
        fields(item, "time tradeoff")
        text(item["tradeoff"])
        amount(item["time"], whole=True)
    if "warning" in choice:
        text(choice["warning"])
    feasible = [k for k, v in alternatives.items() if v["time"] <= left]
    require("stop" not in alternatives and choice["choose"] in (*feasible, "stop"),
            "reserve handoff and required work first")
    result = dict(available=left, feasible=feasible,
                  displaced=sorted(alternatives.keys() - {choice["choose"]}),
                  warning=choice.get("warning"), hold=left < 0)
    if "model" in choice:
        result["comparison"] = compare(choice["model"], left)
    return result
