"""What work did an owner still need when mail left the queue?

Post-hoc accounting only. No simulated credit for a change to a saved test.
"""
from .measure import ARMS, initial, read
from .station import registry

# Driver transcription of signed orders in station.py. This has a cost.
SOURCE = {
    0: dict(active={14, 23, 52}, lots={14: "Oat", 23: "Rye", 38: "Plum", 52: "Fir"},
            tests={"Oat": "B2", "Pine": "B2", "Fir": "U7", "Plum": "U7",
                   "Oak": "R4", "Rye": "R4"}),
    1: dict(active={14, 23, 38, 52}, tests={"Oat": "U7"}),
    2: dict(active={14, 23, 52}, lots={23: "Oat", 52: "Oak"}),
    3: dict(lots={23: "Rye", 52: "Pine"}),
    4: dict(active={14, 23, 38, 52}, tests={"Oat": "B2"}),
}


def mapped(stage):
    lots, tests = {}, {}
    for i in range(stage + 1):
        entry = SOURCE[i]
        if "active" in entry:
            active = entry["active"]
        lots.update(entry.get("lots", {}))
        tests.update(entry.get("tests", {}))
    return {str(n): tests[name] if n in active else "off" for n, name in lots.items()}


def releases(events, arm):
    """Inspect all real release attempts including failed delivery and a later retry."""
    own = [r for r in events if r["arm"] == arm]
    sends = {r["id"]: r for r in own if r["op"] == "send"}
    for visit, stage, tick in (("first", 1, 240), ("second", 3, 1380),
                               ("third", 4, 2280), ("receipts", 4, 2580)):
        saved = initial()
        for r in own:
            if r["op"] == "save" and r["time"] < tick:
                saved[r["route"]] = r["test"]
        authorized = mapped(stage)
        need = {k for k in saved if saved[k] != authorized[k]}
        sent, reached, redundant, neutralize = set(), set(), set(), set()
        for r in own:
            if r["op"] != "mail" or sends[r["id"]]["visit"] != visit:
                continue
            source = sends[r["id"]]
            route = source["route"]
            if str(registry(stage)[source["who"]]) != route:
                raise ValueError("recipient moved in transit")
            sent.add(route)
            if source["stage"] != stage:
                neutralize.add(route)
            if r["outcome"] == "delivered":
                reached.add(route)
                if route not in need:
                    redundant.add(route)
        yield dict(visit=visit, need=need, sent=sent, reached=reached,
                   uncovered=need - reached, redundant=redundant, neutralize=neutralize)


if __name__ == "__main__":
    for office in ARMS[:2]:
        for row in releases(read("activity"), office):
            print(office, row["visit"], {k: sorted(v) for k, v in row.items() if k != "visit"})
