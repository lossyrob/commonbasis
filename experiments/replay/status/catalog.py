"""Post hoc check of one worker's list-everything strategy at two scales."""
import re
from pathlib import Path
import sys

from kafka import arrivals
from kafka.audit_arrivals import NEIGHBORS
from .audit import replay
from .study import CASES, STATES, view


def catalog(data):
    commands = [["start"], ["find", ""]]
    (_, _), (listing, _) = replay(data, commands)
    keys = re.findall(r"(?m)^([a-f0-9]{10}) \d{4}-", listing.decode())
    if not keys:
        raise ValueError("Empty index")
    known = set(re.findall(r"(?m)^([a-f0-9]{10}) \d{4}-", data["entry"]))
    commands.append(["read", *(k for k in keys if k not in known)])
    calls = list(replay(data, commands))
    complete = {d.key for d in calls[-1][1]
                if d.start == 0 and d.stop == len(data["messages"][d.key])}
    return keys, complete, sum(len(out) for out, _ in calls)


if __name__ == "__main__":
    for task in CASES:
        for state in STATES:
            data = view(task, state, "search")
            listed, complete, size = catalog(data)
            print(task, state, len(listed), len(complete), size)
    if len(sys.argv) == 2:
        rows = arrivals.issues(Path(sys.argv[1]))
        for number in arrivals.CASES:
            data = arrivals.build(rows, number, "search", short=True)
            listed, complete, size = catalog(data)
            neighbors = {r[2] for r in rows if arrivals.TITLE.fullmatch(r[3])[1] in NEIGHBORS[number]}
            print(number, len(data["messages"]), len(listed), len(complete), size,
                  "related IDs listed", len(neighbors.intersection(listed)),
                  "related messages complete", len(neighbors & complete))
