"""Offline checks for the saved cross-issue handoffs. No scoring by the reader."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from .arrivals import CASES, HERE, TITLE, build, issues, leads
from .reader import run

NEIGHBORS = {"6783": {"5697"}, "6838": {"6906"}, "6884": {"6955", "6956"}}
HELD_BACK = {"6783": "6b3bbe70bd", "6838": "ac27682323", "6884": "bbf4761f4f"}


def receipts():
    saved = {}
    for line in (HERE / "arrivals.jsonl").read_text(encoding="utf8").splitlines():
        r = json.loads(line)
        key = r["proposal"], r["stage"], r["short"]
        if key in saved or sha256(r["answer"].encode()).hexdigest()[:5].upper() != r["id"]:
            raise ValueError("Duplicate or misidentified reading")
        saved[key] = r
    expected = {(n, stage, short) for n in CASES for short in (True, False)
                for stage in ("search", "titles", "note", "draft")
                if not short or stage in ("search", "titles")}
    expected.update(("6783", "calls", short) for short in (True, False))
    if set(saved) != expected:
        raise ValueError("Unexpected cohort")
    return saved


def replay(view, item):
    raw = json.dumps(view, ensure_ascii=False).encode()
    if sha256(raw).hexdigest() != item["view_sha256"]:
        raise ValueError("Changed view for " + item["id"])
    if not item["trace"] or item["trace"][0]["args"] != ["start"]:
        raise ValueError("Unexpected first request")
    output = []
    with TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "view.json").write_bytes(raw)
        for step in item["trace"]:
            result = run(root, step["args"])
            if not result or len(result) != step["bytes"]:
                raise ValueError("Request failed or length changed")
            output.append(result.decode())
    cited = set(re.findall(r"\b[0-9a-f]{10}\b", item["answer"]))
    if not cited or not cited <= view["messages"].keys() or any(
            not any(key in part for part in output) for key in cited):
        raise ValueError("Missing citation ID")
    # Count a direct read only where the reader returned the message header.
    opened = {}
    for i, part in enumerate(output, 1):
        for key in re.findall(r"(?m)^([0-9a-f]{10}) \[\d+ of \d+\]\n", part):
            opened.setdefault(key, i)
    return opened, sorted(cited - opened.keys())


def timeline(rows):
    """Change only the current notice at each cut. Preserve all older mail."""
    keys = [r[2] for r in rows]
    early, late = (keys.index(k) for k in CASES["6783"])
    for j in range(early + 1, late + 1):
        current = rows[j]
        if TITLE.fullmatch(current[3])[1] != "5697":
            continue
        incoming = rows[early+1:j+1]
        sparse = (*current[:4], current[4].split("\n>", 1)[0])

        def reason(window, history=False):
            candidates = leads(rows[early], window, calls=True, history=history)
            return next((why[2] for latest, why in candidates if latest[2] == current[2]), None)

        reduced = incoming[:-1] + [sparse]
        yield current[2], reason(incoming), reason(reduced), reason(reduced, True)


def audit(root):
    rows = issues(root)
    saved = receipts()
    totals = Counter()
    keys = [r[2] for r in rows]
    for n, (_, cutoff) in CASES.items():
        if keys[keys.index(cutoff) + 1] != HELD_BACK[n]:
            raise ValueError("Changed boundary")
    for (n, stage, short), r in saved.items():
        note = saved[n, "draft", False]["answer"]
        view = build(rows, n, stage, note, short=short)
        opened, indirect = replay(view, r)
        costs = sum(q["bytes"] for q in r["trace"])
        totals[stage, short] += costs
        target = {row[2] for row in rows if TITLE.fullmatch(row[3])[1] in NEIGHBORS[n]}
        first = min((opened[k] for k in opened.keys() & target), default=None)
        suggested = set(re.findall(r"(?m)^([0-9a-f]{10}) \d{4}-", view["entry"]))
        print(n, stage, "short" if short else "full", r["id"], r["agreed"], costs,
              "neighbor read", first, "cited indirectly", indirect,
              "suggestions opened", sorted(suggested & opened.keys()))
    print("Reader bytes", dict(totals))
    for row in timeline(rows):
        print("Latest, original match, sparse match, historical match", *row)


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
