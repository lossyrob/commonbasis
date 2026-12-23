"""Replay competing schedules over pinned public Git observations. No network."""
from collections import Counter
from datetime import datetime
import json
from pathlib import Path


def stamp(utc):
    return int(datetime.fromisoformat(utc.replace("Z", "+00:00")).timestamp())


def windows(name):
    path = Path(__file__).with_name(name + ".jsonl")
    week = None
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if isinstance(row, dict):
            if week:
                yield week, proposals
            week, proposals = row, []
        else:
            proposals.append(row)
    yield week, proposals


def replay(week, proposals, mode, limit=3):
    """Only paid checks change known status. Score using the full observation."""
    totals = Counter(setup=len(proposals))
    known = {}
    actual = {}
    pending = {}
    unseen = {}
    changes = {}
    rank = {}
    for pr, head, seen, length, stop, reason, initial, events in proposals:
        actual[pr] = known[pr] = initial
        rank[pr] = (-stamp(seen), pr)
        changes[pr] = {i: (overlap, conflicts) for i, overlap, conflicts in events}
    for i, (commit, when) in enumerate(week['landings']):
        active = [r[0] for r in proposals if i < r[3]]
        totals['pairs'] += len(active)
        overlap = {}
        for pr in active:
            touch, value = changes[pr].get(i, (0, actual[pr]))
            if value < actual[pr]:
                raise ValueError("The observation model requires monotone conflict sets")
            if value > actual[pr]:
                first = actual[pr] == 0
                totals['first' if first else 'further'] += 1
                unseen.setdefault(pr, []).append((i, when, first))
            actual[pr] = value
            if touch:
                overlap[pr] = touch

        if mode == 'recent':
            scheduled = sorted(active, key=rank.get)[:limit]
        else:
            if mode != 'queue':
                pending.clear()
            for pr in list(pending):
                if pr not in active:
                    del pending[pr]
            for pr, touch in overlap.items():
                if mode != 'clean' or not known[pr]:
                    pending.setdefault(pr, (i, -touch, rank[pr]))
            scheduled = sorted(pending, key=pending.get)
            if mode != 'overlap':
                scheduled = scheduled[:limit]
        totals['checks'] += len(scheduled)
        for pr in scheduled:
            pending.pop(pr, None)
            known[pr] = actual[pr]
            for landed, start, first in unseen.pop(pr, []):
                delay = stamp(when) - stamp(start)
                totals['delay_' + str(delay)] += 1
                totals['same' if i == landed else 'later'] += 1
                if first:
                    totals['immediate_first' if i == landed else 'late_first'] += 1
    return totals


def summarize(name, mode, limit=3):
    return sum((replay(w, p, mode, limit) for w, p in windows(name)), Counter())


if __name__ == '__main__':
    for name in ('saleor', 'kafka'):
        for mode in ('recent', 'clean', 'capped', 'queue', 'overlap'):
            print(name, mode, dict(summarize(name, mode)))
