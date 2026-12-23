"""Recompute the observation windows and check archived decisions offline."""
from datetime import datetime
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def read(filename):
    return json.loads((ROOT / filename).read_text(encoding="utf-8"))


def epoch(stamp):
    return int(datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp())


def gaps(history, omit=None):
    start = epoch(history[0]["edit"])
    windows = [(epoch(r["main"])-start, epoch(r["edit"])-start) for r in history]
    assert windows[0][1] == 0
    assert all(windows[i][0] < windows[i][1] < windows[i+1][0]
               for i in range(len(windows)-1))
    if omit is not None:
        when, _ = windows[omit]
        until = windows[omit+1][0] if omit + 1 < len(windows) else 7201
        windows[omit] = (when, until)
    return windows[1:]


def pending(t, windows):
    return next((i for i, (start, end) in enumerate(windows, 1) if start <= t < end), None)


def sweep(history, omit=None):
    """Scan every integer timer phase. A later base starts a different check."""
    windows = gaps(history, omit)
    found = persistent = quiet = 0
    for phase in range(1, 1801):
        ticks = range(phase, 7201, 1800)
        hits = [(t, pending(t, windows)) for t in ticks if pending(t, windows)]
        quiet += int(not hits)
        found += len(hits)
        persistent += sum(t + 120 <= 7200 and pending(t + 120, windows) == candidate
                          for t, candidate in hits)
    return found, persistent, quiet


def review_scope():
    data = read("scope.json")
    history = data["history"]
    assert [r["change"] for r in history] == [120, 122, 123, 124, 126, 125]
    assert [sum(r["tests"]) for r in history] == [391, 395, 401, 401, 403, 408]
    windows = gaps(history)
    assert [end - start for start, end in windows] == [175, 293, 178, 268, 288]
    reads = data["reads"]
    counts = {}
    for kind in ("complete", "id-only", "half-hour", "after-read"):
        rows = [r for r in reads if r["reader"] == kind]
        last = 4
        for row in rows:
            events = sum(int(t <= row["t"]) for pair in windows for t in pair)
            assert row["wall"] >= row["t"]/2
            assert row["through"] == 4 + events * 2 == last + row["events"]
            last = row["through"]
            assert row["match"] == (pending(row["t"], windows) is None)
        assert rows[-1]["reason"] == "4-audit" and rows[-1]["t"] == 7200
        before = rows[:-1]
        counts[kind] = (len(before), sum(r["calls"] for r in before),
                        sum(r["size"] for r in before), sum(not r["match"] for r in before))
    assert len(reads) == 37
    assert sweep(history) == (1202, 602, 1102)
    print("Timers (mismatches, same mismatch 120 s later, quiet phases)", sweep(history))
    print("Without the last edit", sweep(history, 5))
    print("Reads, commands, stdout bytes, mismatches", counts)
    print("Combined checkpoint wall seconds", [r["wall"] for r in history])
    return counts


def delivery():
    archive = read("delivery.json")
    calls = archive["project_calls"]
    assert all(row[2] == 0 for row in calls)
    assert (len(calls), sum(row[3] for row in calls)) == (28, 83733)
    assert sum(row[3] for row in calls[:20]) == 53928
    assert archive["last_outboxes"] == {"ordinary": {}, "project": {}}
    trees = archive["comparison"]["combined"]
    assert len({r["migrations"] for r in trees.values()}) == 1
    tree = trees["c8d4cb2844"]["tree"]
    assert tree in archive["test_ruling"]
    for name in ["owner", "ordinary", "project"]:
        events = [r for r in archive["events"] if r.get("w") == name]
        actions = [r for r in events if r["kind"] == "capture"]
        arrivals = [r for r in events if r["kind"] == "arrive"]
        routed = [r for r in events if r["kind"] == "delivered"]
        assert [r["n"] for r in actions] == [0, 1, 2, 3]
        assert actions[0]["at"] < arrivals[0]["at"] < actions[1]["at"]
        assert actions[1]["at"] < arrivals[1]["at"] < actions[2]["at"]
        assert all(r["saved"] <= r["at"] for r in actions + routed)
        assert not actions[0]["roster"]["units"]
        for action, unit in zip(actions[1:], ["nr-18", "ht-24", "ht-24"]):
            entry, = action["roster"]["units"]
            assert entry["id"] == unit and entry["installed"] == "d38c5f7025"
            assert entry["mode"] == "in-place" and entry["checks"]
        expected = ([("delivery", 1), ("orders", 1), ("delivery", 2)]
                    if name != "owner" else [])
        assert sorted((r["k"], r["n"]) for r in routed) == sorted(expected)
        for r in routed:
            assert arrivals[r["n"] - 1]["at"] < r["saved"] <= r["at"]
            assert r["at"] < actions[r["n"]]["saved"]
        final = actions[3]["roster"]
        assert tree in final["git"] and tree in final["units"][0]["checks"][0]
        assert final["dispatch"] == "book" and final["open"]
        print(name, [r["roster"]["dispatch"] for r in actions],
              [round(actions[n]["saved"] - arrivals[n-1]["at"], 2) for n in (1, 2)])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    review_scope()
    delivery()
