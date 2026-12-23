"""Time to recover a change, before any operator or agent interprets it."""
from bisect import bisect_left
from math import ceil
import json
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parent
READERS = ("fast", "slow", "signal", "hybrid")


def rows():
    return [json.loads(line) for line in
            (ROOT / "observed.jsonl").read_text(encoding="utf-8").splitlines()]


def summary(delays):
    known = sorted(d for d in delays if d is not None)
    return {
        "by30": sum(d <= 30 for d in known),
        "by60": sum(d <= 60 for d in known),
        "missing": len(delays) - len(known),
        "median": median(known) if known else None,
        "p95": known[ceil(len(known) * .95) - 1] if known else None,
        "worst": known[-1] if known else None,
    }


def actual(trace, reader):
    writes = [r["done"] for r in trace if r["kind"] == "write"]
    seen = []
    calls = size = checks = empty = 0
    for row in trace:
        if row["kind"] == "finish":
            break
        if row.get("reader") != reader:
            continue
        if row["before"] != len(seen) or not row["before"] <= row["i"] <= len(writes):
            raise ValueError("Reader position changed outside a recorded check")
        checks += 1
        calls += len(row["costs"])
        size += sum(row["costs"])
        empty += int(row["before"] == row["i"])
        seen.extend([row["done"]] * (row["i"] - row["before"]))
    else:
        raise ValueError("No stopping observation")
    if len(seen) != row["positions"][reader]:
        raise ValueError("Last recorded position does not match replay")
    delays = [read - write for read, write in zip(seen, writes)]
    if any(d < 0 for d in delays):
        raise ValueError("Read before publication")
    delays.extend([None] * (len(writes) - len(seen)))
    # Does this state become visible before another publication replaces it?
    current = sum(read < following for read, following in zip(seen, writes[1:]))
    return dict(summary(delays), checks=checks, empty=empty, calls=calls, size=size,
                before_next=current)


def model(due, dropped, poll=None):
    """Zero-cost alternative on original due times, one-based drops."""
    wakes = [t for i, t in enumerate(due, 1) if i not in dropped]
    if poll is not None:
        wakes.extend(range(poll, int(due[-1] + 300) + 1, poll))
    wakes.sort()
    delays = []
    for stamp in due:
        j = bisect_left(wakes, stamp)
        delays.append(wakes[j] - stamp if j < len(wakes) else None)
    return summary(delays)


def offsets(trace, poll=None):
    due = [r["due"] for r in trace if r["kind"] == "write"]
    return [model(due, set(range(i, len(due) + 1, 8)), poll) for i in range(1, 9)]


def blocks(trace, poll=None):
    """Move a single outage across all possible runs of 11 publications."""
    due = [r["due"] for r in trace if r["kind"] == "write"]
    return [model(due, set(range(i, i + 11)), poll)
            for i in range(1, len(due) + 1 - 10)]


def scattered(trace, poll=None):
    """Fixed 11-of-88 losses. Sort by seeded pseudorandom priorities."""
    from random import Random
    due = [r["due"] for r in trace if r["kind"] == "write"]
    rng = Random(18031)
    trials = []
    for _ in range(256):
        priorities = [(rng.random(), i) for i in range(1, len(due) + 1)]
        trials.append(model(due, {i for _, i in sorted(priorities)[:11]}, poll))
    return trials


if __name__ == "__main__":
    data = rows()
    for label in READERS:
        print(label, actual(data, label))
    for backstop in (None, 300):
        for family in (offsets, blocks, scattered):
            alternatives = family(data, backstop)
            print(family.__name__, "backstop", backstop, "samples", len(alternatives))
            for field in ("by60", "worst", "missing"):
                values = [r[field] for r in alternatives]
                print(field, min(values), median(values), max(values))
