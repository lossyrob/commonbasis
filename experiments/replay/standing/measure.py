"""Audit the standing-reservation run. Only reads this archive."""
from collections import Counter
import json
from pathlib import Path

from .station import INITIAL, registry


ROOT = Path(__file__).resolve().parent
ARMS = ("Cobalt", "Indigo", "Quartz")
ROUTES = ("14", "23", "38", "52")
# Read independently from signed office records before the timed trial.
KEY = {
    0: ("B2", "R4", "off", "U7"),
    1: ("U7", "R4", "U7", "U7"),
    2: ("U7", "U7", "off", "R4"),
    3: ("U7", "R4", "off", "B2"),
    4: ("B2", "R4", "U7", "B2"),
}
STAGES = {1: 1, 2: 3, 3: 4}
DEADLINES = {1: 600, 2: 1920, 3: 2760}


def read(name):
    path = ROOT / (name + ".jsonl")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def due(stage):
    return dict(zip(ROUTES, KEY[stage]))


def initial():
    return {str(route): INITIAL[team] for team, route in registry(0).items()}


def score(batch, saved):
    """A wrong test can cost both one missed run and one avoidable dispatch."""
    counts = Counter()
    for route, needed in due(STAGES[batch]).items():
        actual = saved[route]
        counts["seats"] += 1
        if actual == needed:
            counts["correct"] += 1
        else:
            counts["missed"] += int(needed != "off")
            counts["missed_failing_path"] += int(needed == "U7")
            counts["unneeded"] += int(actual != "off")
    return counts


def settled(rows, batch):
    """Last time at which all routes became correct and stayed so until dispatch."""
    stage = STAGES[batch]
    start = next(r["time"] for r in rows if r["op"] == "shift" and r["stage"] == stage)
    target = due(stage)
    saved = initial()
    when = None
    for row in rows:
        if row["time"] > DEADLINES[batch]:
            break
        if row["op"] == "save":
            saved[row["route"]] = row["test"]
        if row["time"] >= start:
            if saved != target:
                when = None
            elif when is None:
                when = row["time"]
    return None if when is None else round(when - start, 1)


def main():
    events = read("activity")
    for arm in ARMS:
        rows = [r for r in events if r["arm"] == arm]
        cuts = [r for r in rows if r["op"] == "cut"]
        print(arm, sum((score(r["batch"], r["selections"]) for r in cuts), Counter()))
        print(Counter(r["op"] for r in rows))
        print("Seconds after final update", [settled(rows, i) for i in STAGES])
    for ordinary in (False, True):
        counts = Counter()
        saved = initial()
        for batch in STAGES:
            if ordinary and batch == 2:
                saved["52"] = "B2"
            counts.update(score(batch, saved))
        print("Frozen, ordinary Bay edit", ordinary, counts)


if __name__ == "__main__":
    main()
