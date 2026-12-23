"""Count scoped inspection opportunities on the archived Saleor comparisons."""
import json
from pathlib import Path

from attention.sweep import METHODS, propose

HERE = Path(__file__).parent


def forks(window, cases):
    """Check the added nodes in each overlapping app, never the whole migration DAG."""
    expected = {(tip, app) for _, _, tip, _, apps in window["work"]
                for app in set(apps) & set(window["landed"])}
    result = set()
    for case in cases:
        if case["main"] != window["main"]:
            continue
        pair = (case["tip"], case["app"])
        if pair not in expected:
            raise ValueError("unexpected or duplicate migration evidence")
        expected.remove(pair)
        left, right = case["landed"], case["proposed"]
        if not left or not right or set(left) & set(right):
            raise ValueError("expected distinct additions on both sides")
        graph = {**left, **right}
        leaves = set(graph) - {parent for deps in graph.values() for parent in deps}
        if (leaves & left.keys()) and (leaves & right.keys()):
            result.add(case["tip"])
    if expected:
        raise ValueError("missing migration evidence")
    return result


def read(name):
    return list(map(json.loads, (HERE / name).read_text(encoding="utf-8").splitlines()))


if __name__ == "__main__":
    cases = read("dependencies.jsonl")
    print("cut  unplaced  heads with competing tips  policy  reached at 1/2/3/5/all")
    for window in read("windows.jsonl"):
        wanted = forks(window, cases)
        for method in METHODS:
            rows = propose(window, len(window["work"]), method)["inspect"]
            hits = [sum(row["tip"] in wanted for row in rows[:n]) for n in (1, 2, 3, 5, len(rows))]
            print(window["cut"], len(window["unavailable"]), len(wanted), method, hits)
