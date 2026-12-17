"""Replay the status comparison. Human interpretations stay in the saved rows."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from kafka import reader
from .study import AIDS, CASES, HERE, STATES, history, view


def readings():
    rows = list(map(json.loads, (HERE / "runs.jsonl").read_bytes().splitlines()))
    cells = Counter((r["task"], r["state"], r["aid"]) for r in rows)
    if cells != Counter(product(CASES, STATES, AIDS)) or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Changed cohort")
    return rows


def replay(data, commands):
    with TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "view.json").write_bytes(json.dumps(data, ensure_ascii=False).encode())
        for args in commands:
            spans = []
            result = reader.run(root, args, delivered=spans)
            if not result:
                raise ValueError("Reader budget exceeded")
            yield result, spans


def measure(row):
    case, state, aid = row["task"], row["state"], row["aid"]
    data = view(case, state, aid)
    if sha256(json.dumps(data, ensure_ascii=False).encode()).hexdigest() != row["view_sha256"]:
        raise ValueError("Changed input")
    if (row["model"], row["effort"]) != ("gpt-6.2-sol", "medium"):
        raise ValueError("Changed worker settings")
    commands = [step["args"] for step in row["trace"]]
    if len(commands) < 2 or commands[0] != ["start"]:
        raise ValueError("Missing launch or lookup")
    calls = list(replay(data, commands))
    if [len(out) for out, _ in calls] != [step["bytes"] for step in row["trace"]]:
        raise ValueError("Changed response length")
    cited = set(re.findall(r"\b[a-f0-9]{10}\b", row["answer"]))
    text = b"\n".join(out for out, _ in calls).decode()
    if (not 1 <= len(row["answer"].split()) <= 140 or not cited or
            not cited <= data["messages"].keys() or any(k not in text for k in cited)):
        raise ValueError("Answer or citation outside the record")

    # Only compare through the first difference. A later choice could depend on it.
    other = next(s for s in STATES if s != state)
    opposite = view(case, other, aid)
    divergence = None
    for i, (out, _) in enumerate(replay(opposite, commands), 1):
        if out != calls[i-1][0]:
            divergence = i
            break

    records = history(case, state)
    opening, earlier, latest = (records[i][2] for i in (0, 2, -1))
    whole = {}
    for i, (_, group) in enumerate(calls, 1):
        for d in group:
            if d.start == 0 and d.stop == len(data["messages"][d.key]):
                whole.setdefault(d.key, i)
    decision = row["decision"]
    if decision not in ("retain", "conditional retain", "remove"):
        raise ValueError("Unrecognized decision")
    if row["first"] not in ("implement", "coordinate", "inspect"):
        raise ValueError("Unrecognized action")
    expected = "retain" if state == "active" else "remove"
    status = records[-1][4].splitlines()[0]
    return dict(calls=len(calls), size=sum(len(out) for out, _ in calls),
                first=commands[1][0], divergence=divergence, earlier=whole.get(earlier),
                latest=whole.get(latest), status=status in text,
                citations={opening, earlier, latest} <= cited,
                correct=decision == expected, interrupt=state == "withdrawn" and
                row["first"] == "coordinate")


def summary(rows):
    results = {aid: Counter() for aid in AIDS}
    for row in rows:
        m = measure(row)
        results[row["aid"]].update(
            calls=m["calls"], size=m["size"], read_first=m["first"] == "read",
            same=m["divergence"] is None, earlier=bool(m["earlier"]), latest=bool(m["latest"]),
            status=m["status"], citations=m["citations"], correct=m["correct"],
            supported=m["correct"] and m["citations"] and m["status"] and bool(m["earlier"]),
            direct=m["correct"] and m["citations"] and bool(m["earlier"]) and bool(m["latest"]),
            interruptions=m["interrupt"])
    return results


if __name__ == "__main__":
    rows = readings()
    for row in rows:
        print(row["id"], row["aid"], row["first"], row["decision"], measure(row))
    for aid, totals in summary(rows).items():
        print(aid, dict(totals))
