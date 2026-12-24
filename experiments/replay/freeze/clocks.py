"""Separate milestone state at merge from the first return to a milestone."""
from collections import Counter
from datetime import datetime, timedelta
import json
from pathlib import Path

HERE = Path(__file__).parent
FREEZE = {"1.36": "2026-03-19", "1.37": "2026-07-23", "1.38": "2026-11-17"}
FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def records():
    with (HERE / "clocks.jsonl").open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def state(changes, when, default=None):
    return next((value for t, value in reversed(changes) if t <= when), default)


def assess(record, stream="milestone"):
    clock = datetime.strptime(FREEZE[record["version"]], "%Y-%m-%d")
    start = (clock + timedelta(hours=12, days=-7)).strftime(FORMAT)
    stop = (clock + timedelta(hours=12, days=14)).strftime(FORMAT)
    events = [(t, op) for op, t in record[stream] if t < stop]
    lost = next((t for t, op in events if start <= t and op == "off"), None)
    back = next((t for t, op in events if lost and t > lost and op == "on"), None)
    merged = record["merges"]
    last = max(merged.values()) if all(merged.values()) else None
    complete = last if last and start <= last < stop else None
    result = dict(removed=lost, restored=back, complete=complete,
                  final=state(events, stop, "unknown"))
    if not complete:
        return result
    mentioned = state(record["plan_mentions"], complete)
    required = {int(k) for k in merged}
    inclusion = None if mentioned is None else required <= set(mentioned)
    later = next((t for t, links in record["plan_mentions"] if links and
                  complete < t < stop and required <= set(links)), None)
    changed = next((t for t, op in events if t > complete and op == "on"), None)
    return dict(result, at_merge=state(events, complete, "unknown"),
                mentioned=inclusion, linked_later=later, next_on=changed)


if __name__ == "__main__":
    for version in FREEZE:
        group = [assess(r) for r in records() if r["version"] == version]
        print(version, len(group), "removed", sum(bool(x["removed"]) for x in group),
              "restored", sum(bool(x["restored"]) for x in group))
        print("at final linked merge", Counter(x.get("at_merge", "incomplete") for x in group))
        print("all mentioned", Counter(x.get("mentioned") for x in group if x["complete"]))
