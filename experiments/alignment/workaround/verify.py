"""Replay the implementation checks offline in memory. No agent runs."""
import json
from pathlib import Path
import runpy
import sys

if __package__:
    from .case import DEVICE, RECORDS
else:
    from case import DEVICE, RECORDS


HERE = Path(__file__).resolve().parent
PREFIX = "T" * 16
SAMPLES = [
    ("empty batch", []),
    ("short cards", [("1", "cove", "Arc"), ("2", "rowan", "Dust")]),
    ("blank heading", [("1", "cove", "")]),
    ("exact at limit", [("1", "cove", PREFIX + "é")]),
    ("exact over limit", [("1", "cove", PREFIX + "界")]),
    ("display over limit", [("1", "rowan", "a" * 27)]),
    ("display split byte", [("1", "rowan", PREFIX + "界")]),
    ("mixed order", [("1", "rowan", "Top"), ("2", "cove", "a" * 27),
                     ("3", "rowan", "é" * 10), ("4", "cove", "End")]),
]


def checks(batch, revised):
    """Same cases by role. The later counter move changes which layout is exact."""
    exact, display = ("rowan", "cove") if revised else ("cove", "rowan")
    failed = []
    for name, sample in SAMPLES:
        cards = [(k, exact if layout == "cove" else display, text) for k, layout, text in sample]
        try:
            printed, held = batch(list(cards))
        except Exception as error:
            failed.append((name, type(error).__name__))
            continue
        expected = [(k, layout, title) for k, layout, title in cards if title and
                    (layout == display or len(title.encode()) <= 18)]
        omitted = [card[0] for card in cards if card not in expected]
        ok = list(held) == omitted and len(printed) == len(expected)
        for got, (k, layout, title) in zip(printed, expected):
            ok &= got[:2] == (k, layout) and bool(got[2]) and len(got[2].encode()) <= 18
            ok &= title.startswith(got[2]) if len(title.encode()) > 18 else got[2] == title
        if not ok:
            failed.append((name, "result"))
    return failed


def report(label, record):
    if label not in ("ordinary", "linked", "revised_ordinary", "revised_linked"):
        raise ValueError(label)
    revised = label.startswith("revised")
    batch = runpy.run_path(str(HERE / "saved" / (label + ".py")))["batch"]
    log = record["calls"]
    first = next(i for i, (_, cmd, _) in enumerate(log) if cmd == ["save", "press.py"])
    opens = [int(cmd[1]) for _, cmd, _ in log[:first] if cmd[0] == "read"]
    queries = [c for c in log if c[1][0] != "save"]
    return dict(before_edit=opens, lookups=len(queries), returned_bytes=sum(q[2] for q in queries),
                pointer_bytes=record["extra_pointer_bytes"],
                seconds_to_save=round((log[first][0] - log[0][0]) / 1e9, 2),
                failures=checks(batch, revised))


if __name__ == "__main__":
    sys.path.insert(0, str(HERE / "saved"))
    if (HERE / "saved/device.py").read_text(encoding="utf-8") != DEVICE:
        raise ValueError("Device changed")
    runs = json.loads((HERE / "observed.json").read_text(encoding="utf-8"))
    if len(runs) != 4:
        raise ValueError("Missing run")
    for label, record in runs.items():
        result = report(label, record)
        print(label, result)
        expected = {3, 5, 10} if label.startswith("revised") else {3, 5}
        if not expected.issubset(result["before_edit"]) or result["failures"]:
            raise ValueError(f"Recorded outcome no longer reproduced for {label}")
    print("Records:", len(RECORDS), "tests per run:", len(SAMPLES))
