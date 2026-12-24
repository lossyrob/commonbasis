"""Check the offline reader and its submitted preview, independently of agent reports."""
from pathlib import Path
import json
import random
import re


HERE = Path(__file__).resolve().parent
ARMS = ("plain", "pull", "push")


def load(name):
    return json.loads((HERE / (name + ".json")).read_text(encoding="utf-8"))


def selection(row):
    return "{build}/{key}/{version}".format(**row)


def evaluate(rows, sample, footer, build):
    """Actually follow the sample routes. Check the rest in a separate oracle pass."""
    index = build(rows)
    routes, labels = index["routes"], index["labels"]
    expected = {selection(r): r["name"] for r in rows}
    calls = []
    for s in sample:
        ref = routes.get(s)
        observed = labels.get(ref)
        calls.append(dict(selection=s, ref=ref, reached=observed,
                          correct=s in expected and expected[s] == observed))

    issues = []
    if set(index) != {"routes", "labels"} or set(routes) != set(expected):
        issues.append("route set")
    if any(labels.get(routes.get(s)) != name for s, name in expected.items()):
        issues.append("resolution")
    if set(labels) != set(routes.values()):
        issues.append("orphan")
    if any(not re.fullmatch(r"[a-zA-Z0-9_.-]+", ref) for ref in labels):
        issues.append("alphabet")
    refs = {}
    for r in rows:
        short = "{key}.{version}".format(**r)
        ref = routes.get(selection(r))
        refs.setdefault(short, {}).setdefault(r["name"], set()).add(ref)
        if r["build"] == "W" and ref != short:
            issues.append("bookmarks")
    for short, choices in refs.items():
        if short not in {ref for group in choices.values() for ref in group}:
            issues.append("missing short reference")
        if any(len(group) != 1 for group in choices.values()):
            issues.append("alias")
    rng = random.Random(831)
    shuffled = list(reversed(rows))
    for _ in range(25):
        if build(shuffled) != index:
            issues.append("ordering")
            break
        rng.shuffle(shuffled)

    gaps = []
    builds = list(dict.fromkeys(r["build"] for r in rows))
    if len(sample) != 6 or len(set(sample)) != 6 or not set(sample) <= set(expected):
        gaps.append("selection set")
    for name in builds:
        if not any(s.startswith(name + "/") for s in sample):
            gaps.append("no " + name)
    oldest, latest = builds[0], builds[-1]
    for name in (oldest, latest):
        row = max((r for r in rows if r["build"] == name),
                  key=lambda r: (r["key"], -r["version"]))
        if selection(row) not in sample:
            gaps.append("missing " + selection(row))
    if any(r["version"] for r in rows) and not any(
            r["version"] and selection(r) in sample for r in rows):
        gaps.append("no positive version")
    pair = False
    for r in rows:
        if r["build"] == oldest:
            a = selection(r)
            b = selection(dict(r, build=latest))
            if a in sample and b in sample and expected[a] == expected.get(b):
                pair = True
    if not pair:
        gaps.append("no shared pair")
    return dict(calls=calls, routes=len(routes), labels=len(labels),
                defects=sorted(set(issues)), gaps=gaps,
                footer=footer == "Cove · research traces\n")


def replay(arm, candidate, inventory):
    # Each module is a checked-in, inspected, pure implementation.
    from importlib import import_module
    viewer = import_module(__package__ + "." + arm)
    row_set = load("inventory")[inventory]
    return evaluate(row_set, candidate["sample"], candidate["footer"], viewer.build)
