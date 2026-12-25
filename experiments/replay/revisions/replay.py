"""Which dependency comparisons were still current when a PR merged?"""

from collections import Counter
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
POLICIES = ("first", "version", "archive", "inputs", "recipe", "every", "last")


def read(name):
    return [json.loads(line) for line in (ROOT / (name + ".jsonl")).read_bytes().splitlines()]


def numeric(value):
    components = [int(x) for x in value.split(".")]
    while components and components[-1] == 0:
        components.pop()
    return tuple(components)


def scope(record, capped):
    # A shared explicit upper limit is the separate exploratory comparison.
    return {key: (numeric(a), numeric(b), limit)
            for key, (a, b, limit) in record.get("terms", {}).items()
            if limit is None or capped}


def different(pairs):
    return {key: row for key, row in pairs.items() if row[0] != row[1]}


def choose(states, policy):
    if policy == "first":
        return states[:1]
    if policy == "last":
        return states[-1:]
    if policy == "every":
        return states
    fields = {"version": ("version",), "archive": ("version", "source"),
              "inputs": ("version", "source", "run"), "recipe": ("blob",)}[policy]
    chosen = [states[0]]
    for old, new in zip(states, states[1:]):
        # We do not parse split outputs. Fall back to the full file there.
        match = fields
        if policy == "inputs" and ("run" not in old or "run" not in new):
            match = ("blob",)
        if any(old.get(f) != new.get(f) for f in match):
            chosen.append(new)
    return chosen


def summarize(capped=False):
    facts = {row["blob"]: row for row in read("recipes")}
    counts = Counter()
    cases = {"head differs": [], "landed": []}
    results = {key: Counter() for key in POLICIES}
    for pr in read("pulls"):
        name = f'{pr["feed"]}#{pr["pr"]}'
        states = [facts[blob] for _, blob, _ in pr["commits"]]
        landing = facts[pr["landing"][1]]
        if landing != states[-1]:
            cases["head differs"].append(name)
        eligible = scope(landing, capped)
        actual = different(eligible)
        counts["pulls"] += 1
        counts["PRs with reviews"] += bool(pr["reviews"])
        counts["review submissions"] += len(pr["reviews"])
        counts["reviews after merge"] += sum(submitted > pr["merged"]
                                               for _, _, submitted, _ in pr["reviews"])
        positions = sum(date <= pr["opened"] for _, _, date in pr["commits"])
        counts["multiple commits dated by opening"] += positions > 1
        counts["no commits dated by opening"] += positions == 0
        counts["commits"] += len(states)
        counts["pairs at merge"] += len(eligible)
        counts["comparable commits"] += sum(bool(scope(x, capped)) for x in states)
        counts["pairs on commits"] += sum(len(scope(x, capped)) for x in states)
        counts["comparable throughout"] += int(bool(eligible) and all(scope(x, capped) for x in states))
        counts["at merge " + ("compared" if eligible else landing.get("omitted", "no pair"))] += 1
        if actual:
            cases["landed"].append(name)
        for policy in POLICIES:
            chosen = choose(states, policy)
            row = results[policy]
            row["checks"] += len(chosen)
            row["compared"] += sum(bool(scope(x, capped)) for x in chosen)
            # The newest selection replaces the previous result, including unknowns.
            previous = scope(chosen[-1], capped)
            old = different(previous)
            if not eligible:
                row["unscored"] += 1
            elif not previous:
                row["no comparison"] += 1
                cases.setdefault(policy + " unknown", []).append(name)
            else:
                row["different set"] += previous.keys() != eligible.keys()
                row["same comparisons"] += previous == eligible
                for label, keys in (("missed", actual.keys() - old.keys()),
                                    ("obsolete", old.keys() - actual.keys())):
                    row[label] += bool(keys)
                    if keys:
                        cases.setdefault(policy + " " + label, []).append(name)
                row["current discrepancy"] += bool(actual) and actual == old
    return dict(counts=counts, cases=cases, policies=results)


if __name__ == "__main__":
    for extended in (False, True):
        print("Including equal caps" if extended else "Simple minimum only")
        print(json.dumps(summarize(extended), indent=2, sort_keys=True))
