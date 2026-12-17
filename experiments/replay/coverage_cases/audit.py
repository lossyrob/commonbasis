"""Replay the frozen views, costs and assessments. No upstream code execution."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from kafka.audit_behavior import replay
from kafka.source_reader import run

from .probes import probe
from .study import CASES, HERE, files, prepare, requested, view


LINES = {
    "writer": {"before": (46, 52, 54), "after": (48, 55, 57, 59)},
    "dtype": (398, 399),
    "sequence": (250, 252, 253),
    "alias": (32, 39, 79, 84, 94),
}


def arrival(data, item, offset=0):
    """First point when all selected lines arrived, excluding the note itself."""
    calls = {}
    replay(data, item, first_calls=calls)
    key = item["case"]
    path = CASES[key]["path"]
    lines = data["sources"][path].splitlines()
    numbers = LINES[key][item["stage"]] if key == "writer" else LINES[key]
    hits = [calls.get((path, i + offset, lines[i + offset - 1].strip())) for i in numbers]
    if None in hits:
        return None
    last = max(hits)
    return last, sum(q["bytes"] for q in item["trace"][:last])


METHODS = ("search", "note", "names")


def first_read(source, case, stage, author, offset=0):
    """Diagnostic only. Repeat one old range request without a reader agent."""
    path = CASES[case]["path"]
    shifted = dict(source)
    shifted[path] = "\n" * offset + source[path]
    data = view(case, shifted, "search")
    args = next(q["args"] for q in author["trace"] if q["args"][0] == "read")
    with TemporaryDirectory() as folder:
        desk = Path(folder) / "desk"
        digest = prepare(desk, data)
        run(desk, ["start"])
        run(desk, args)
        trace = list(map(json.loads, (desk / "trace.jsonl").read_bytes().splitlines()))
    item = dict(case=case, stage=stage, view_sha256=digest, trace=trace)
    return arrival(data, item, offset)


def readings():
    saved = {}
    seen = set()
    for line in (HERE / "readings.jsonl").read_bytes().splitlines():
        r = json.loads(line)
        key = r["case"], r["stage"], r["method"]
        author = r["method"] == "author"
        if key in saved or len(r["answers"]) != (1 if author else 2):
            raise ValueError("Missing or repeated answer")
        for a in r["answers"]:
            code = sha256(a["text"].encode()).hexdigest()[:6].upper()
            if code in seen or a["id"] != code:
                raise ValueError("Changed or duplicate answer")
            seen.add(code)
            if not 1 <= len(a["text"].split()) <= (120 if author else 180):
                raise ValueError("Outside word limit")
            if (len(a["scores"]) != (0 if author else 2)
                    or any(not re.fullmatch("[01]{5}", s) for s in a["scores"])):
                raise ValueError("Unexpected labels")
        saved[key] = r
    expected = {(k, s, m) for k in CASES for s in ("before", "after") for m in METHODS}
    if set(saved) != expected | {(k, "before", "author") for k in CASES}:
        raise ValueError("Unexpected cohort")
    return saved


def primary(score):
    return score[:2] == "11" and score[3:] == "00"


def summary(saved):
    totals = defaultdict(lambda: [0, 0])
    scores = defaultdict(lambda: [[0, 0], [0, 0]])
    for (_, _, method), r in saved.items():
        totals[method][0] += len(r["trace"])
        totals[method][1] += sum(step["bytes"] for step in r["trace"])
        for i, answer in enumerate(r["answers"]):
            for j, code in enumerate(answer["scores"]):
                scores[method][i][j] += primary(code)
    return dict(totals), dict(scores)


def audit(root):
    saved = readings()
    outputs = defaultdict(list)
    for case, spec in CASES.items():
        author = saved[case, "before", "author"]
        note = author["answers"][0]["text"]
        names = requested(author["trace"])
        for stage in ("before", "after"):
            source = files(root, case, stage)
            focal = spec["path"]
            other = {p: sha256(text.encode()).hexdigest() for p, text in source.items() if p != focal}
            if stage == "before":
                baseline = other
            elif baseline != other:
                raise ValueError("Another source file changed")
            result = probe(case, stage, source[focal])
            if result["target"] != (stage == "after") or not result["control"]:
                raise ValueError("Unexpected positive or negative control")
            print(case, stage, len(source), result)
            print("  first earlier read, unchanged numbering and 100 extra lines",
                  first_read(source, case, stage, author),
                  first_read(source, case, stage, author, 100))
            for m in (("author",) + METHODS if stage == "before" else METHODS):
                item = saved[case, stage, m]
                data = view(case, source, m, note if m == "note" else None,
                            names if m == "names" else None)
                hit = arrival(data, item)
                outputs[m].append(hit)
                print(" ", m, hit or "incomplete")
    totals, scores = summary(saved)
    print("Calls and bytes", totals)
    print("First and challenge, both judges", scores)
    for method in METHODS:
        hits = [h for h in outputs[method] if h]
        print(method, "complete", len(hits), "by third call", sum(n <= 3 for n, _ in hits),
              "bytes to last selected line for complete views", sum(b for _, b in hits))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
