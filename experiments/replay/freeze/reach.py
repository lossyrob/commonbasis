"""Measure coverage of the public check-in references, without scoring necessity."""
from collections import Counter
import csv
from pathlib import Path

HERE = Path(__file__).parent


def read(name):
    with (HERE / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def scope(cut, recent=False):
    kep = cut["kep"]
    pulls = {v["pr"]: v for v in read("pulls") if v["kep"] == kep}
    listed = {k for k, v in pulls.items() if v["listed"] == "1"}
    direct = listed | {k for k, v in pulls.items() if v["inbound"]}
    seeds = {k for k, v in pulls.items() if v["state"] != "closed"
             and (not recent or v["created"] >= "2026-08-01")}
    links = [e for e in read("leads") if e["kep"] == kep and e["seed"] in seeds]
    inbound = {e["candidate"] for e in links if e["direction"] == "in"}
    outgoing = {e["candidate"] for e in links if e["direction"] == "out"}
    numeric = set(pulls)
    return {"plan": listed, "direct": direct, "search": numeric,
            "expanded": numeric | inbound, "seeds": seeds,
            "new_in": inbound, "new_out": outgoing}


def totals(sample=None, recent=False):
    tally = Counter()
    for c in read("cuts"):
        if sample and c["sample"] != sample:
            continue
        named = set(c["team_mentions"].split())
        tally["mentions"] += len(named)
        for key, ids in scope(c, recent).items():
            tally[key] += len(ids)
            tally[key + "_matched"] += len(ids & named)
    return dict(tally)


if __name__ == "__main__":
    for subset in ("calibration", "reader", None):
        print(subset or "all", totals(subset))
    print("Recent seeds only", totals(recent=True))
