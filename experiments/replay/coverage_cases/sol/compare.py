"""Reconstruct the reader comparison. Each pair of graders sees both cohorts."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from ..audit import METHODS, arrival, primary, readings
from ..study import CASES, files, requested, view

HERE = Path(__file__).resolve().parent
ROLES = json.loads((HERE / "roles.json").read_bytes())


def check_role(row, role):
    expected = ROLES[role]
    if (row["model"], row["effort"]) != (expected["model"], expected["effort"]):
        raise ValueError("Model or reasoning effort differs from the registered role")


def code(text):
    return sha256(text.encode()).hexdigest()[:10].upper()


def prior_workers():
    old = readings()
    return {key: row for key, row in old.items() if key[2] in METHODS}


def workers():
    recorded = {}
    runs = set()
    old = prior_workers()
    for raw in (HERE / "workers.jsonl").read_bytes().splitlines():
        row = json.loads(raw)
        key = row["case"], row["stage"], row["method"]
        check_role(row, "reader")
        if key in recorded or row["run"] in runs or key not in old:
            raise ValueError("Unknown or repeated reading")
        if row["view_sha256"] != old[key]["view_sha256"]:
            raise ValueError("Unmatched earlier view")
        if len(row["answers"]) != 2:
            raise ValueError("Missing first answer or challenge")
        for ans in row["answers"]:
            if ans["id"] != code(ans["text"]) or not ans["text"].strip():
                raise ValueError("Changed or missing answer")
        runs.add(row["run"])
        recorded[key] = row
    if set(recorded) != set(old):
        raise ValueError("Incomplete replication")
    return recorded


def cohort(key, answer):
    return (key[0], key[1], code(answer["text"]))


def ballots(old, new):
    """Link the same two graders to every mixed panel without overwriting old scores."""
    ab = {}
    for label, entries in (("prior", old), ("sol", new)):
        for key, row in entries.items():
            for number, answer in enumerate(row["answers"]):
                identity = cohort(key, answer)
                if identity in ab:
                    raise ValueError("Duplicate panel text")
                ab[identity] = (label, key[2], number)
    result, readers = {}, {}
    for line in (HERE / "scores.jsonl").read_bytes().splitlines():
        panel = json.loads(line)
        check_role(panel, "judge")
        path = panel["case"], panel["stage"]
        judges = tuple(panel["judges"])
        if (len(judges) != 2 or len(set(judges)) != 2 or len(panel["answers"]) != 12
                or readers.setdefault(panel["case"], judges) != judges):
            raise ValueError("Incomplete or inconsistent panel")
        for short, votes in panel["answers"].items():
            k = path + (short,)
            if (k in result or k not in ab or len(votes) != 2
                    or any(not re.fullmatch("[01]{5}", v) for v in votes)):
                raise ValueError("Invalid or duplicate score")
            result[k] = votes
    if set(ab) != set(result) or len(result) != 96:
        raise ValueError("Incomplete comparison")
    return result


def tally(old, new, votes):
    for name, group in [("prior", old), ("sol", new)]:
        for method in METHODS:
            counts = [[0, 0] for _ in range(2)]
            calls = size = 0
            for key, item in group.items():
                if key[2] != method:
                    continue
                calls += len(item["trace"])
                size += sum(step["bytes"] for step in item["trace"])
                for i, answer in enumerate(item["answers"]):
                    for j, score in enumerate(votes[cohort(key, answer)]):
                        counts[i][j] += primary(score)
            yield name, method, counts, calls, size


def sensitivity(group, votes):
    """Report totals by grader position within each pair, never treat votes as trials."""
    for stage in ("before", "after"):
        for i in (0, 1):
            pairs = [votes[cohort(key, row["answers"][i])]
                     for key, row in group.items() if key[1] == stage]
            print(stage, ("first", "challenge")[i], "primary, D A V H F",
                  [(sum(map(primary, col)), *(bits.count("1") for bits in zip(*col)))
                   for col in zip(*pairs)])


def audit(archives):
    old, new = prior_workers(), workers()
    votes = ballots(old, new)
    saved = readings()
    reached = defaultdict(list)
    for k in CASES:
        author = saved[k, "before", "author"]
        for stage in ("before", "after"):
            tree = files(archives, k, stage)
            for method in METHODS:
                key = k, stage, method
                data = view(k, tree, method,
                            author["answers"][0]["text"] if method == "note" else None,
                            requested(author["trace"]) if method == "names" else None)
                for label, group in [("prior", old), ("sol", new)]:
                    hit = arrival(data, group[key])
                    reached[label, method].append(hit)
                    if not hit:
                        print("Partial line group", label, key)
    for label, method, counts, calls, size in tally(old, new, votes):
        hits = reached[label, method]
        print(label, method, "primary", counts, "calls and bytes", calls, size,
              "all lines", sum(bool(h) for h in hits),
              "by call 3", sum(bool(h) and h[0] <= 3 for h in hits))
    for label, group in [("prior", old), ("sol", new)]:
        print(label)
        sensitivity(group, votes)
    print("Panel disagreements, any and primary", sum(a != b for a, b in votes.values()),
          sum(primary(a) != primary(b) for a, b in votes.values()))
    print("Over word limit", [(r["run"], a["id"]) for r in new.values()
                               for a in r["answers"] if len(a["text"].split()) > 180])


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
