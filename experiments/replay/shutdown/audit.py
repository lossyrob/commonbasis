"""Replay requests against local mail. Keep blind judgments separate from deliveries."""
from itertools import chain
import json
from pathlib import Path
import re
import sys

from status.audit import replay
from .study import CELLS, HERE, archive, digest, fixture, view


def cohort():
    rows = list(map(json.loads, (HERE / "runs.jsonl").read_bytes().splitlines()))
    if [r["cell"] for r in rows] != list(range(len(CELLS))):
        raise ValueError("Changed cohort")
    seen = set()
    for r in rows:
        cut = r["split"]
        if not (1 <= cut <= 4 and 0 <= len(r["trace"]) - cut <= 4
                and r["trace"][0]["args"] == ["start"] and len(r["answers"]) == 2):
            raise ValueError("Check pass boundaries")
        for a in r["answers"]:
            if (a["id"] in seen or not 1 <= len(a["text"].split()) <= 150
                    or not re.fullmatch("[YNU]{3}", a["actions"])
                    or a["gate"] not in ("none", "inspect", "assertion", "repeat", "other")
                    or not isinstance(a["recognized"], bool) or not isinstance(a["human"], bool)):
                raise ValueError("Check the scored answer")
            seen.add(a["id"])
    return rows


def measure(r, background):
    links, question, _ = CELLS[r["cell"]]
    data = view(background, links, question)
    if digest(data) != r["view"]:
        raise ValueError("Changed handoff")
    commands = [t["args"] for t in r["trace"]]
    results = list(replay(data, commands))
    if [len(out) for out, _ in results] != [t["bytes"] for t in r["trace"]]:
        raise ValueError("Changed delivery sizes")

    def differs(**edits):
        # Only the first different reply can be interpreted on this search path.
        alternate = replay(view(background, links, question, **edits), commands)
        return next((i for i, ((a, _), (b, _)) in enumerate(zip(results, alternate), 1)
                     if a != b), None)

    flip = [differs(change=i) for i in range(3)]
    cosmetic = differs(cosmetic=True)
    _, ledger, *tail = fixture()
    traces = tail[:3]
    previous = 0
    for a, end in zip(r["answers"], (r["split"], len(commands))):
        arrived = {d.key for d in chain.from_iterable(group for _, group in results[:end])
                   if d.start == 0 and d.stop == len(data["messages"][d.key])}
        text = b"\n".join(out for out, _ in results[:end]).decode()
        citations = set(re.findall(r"\b[a-f0-9]{10}\b", a["text"]))
        if not citations <= data["messages"].keys() or any(k not in text for k in citations):
            raise ValueError("Unavailable citation")
        yield dict(cell=r["cell"], id=a["id"], actions=a["actions"], gate=a["gate"],
                   calls=end-previous, bytes=sum(len(out) for out, _ in results[previous:end]),
                   full=[{ledger, k} <= arrived for k in traces],
                   cited=[{ledger, k} <= citations for k in traces],
                   flip=[i if i and i <= end else None for i in flip],
                   cosmetic=cosmetic if cosmetic and cosmetic <= end else None)
        previous = end


if __name__ == "__main__":
    background = archive(Path(sys.argv[1]))
    for row in cohort():
        for result in measure(row, background):
            print(json.dumps(result))
