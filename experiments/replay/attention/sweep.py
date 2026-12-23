"""Allocate a fixed number of inspections. No notification or disposition."""
import argparse
from datetime import datetime
import json
from pathlib import Path

METHODS = ("recent", "files", "area")


def moment(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def surfaces(files):
    """Project adapter. In Saleor sibling migrations need not share a path."""
    names = set()
    for path in files:
        parts = path.split("/")
        if (len(parts) == 4 and parts[0] == "saleor" and parts[2] == "migrations"
                and parts[3].endswith(".py") and parts[3][:1].isdigit()):
            names.add(parts[1])
    return names


def snapshot(cut, base, landed, proposals, unavailable):
    """Reduce dated GitHub comparisons to reproducible scheduling inputs."""
    def paths(diff, expected_base, tip, observed):
        entries = diff["files"]
        if len(entries) >= 300 or not diff["commits"] or diff["commits"][-1]["sha"] != tip:
            raise ValueError("incomplete comparison or wrong tip")
        if diff["base_commit"]["sha"] != expected_base:
            raise ValueError("wrong comparison base")
        if moment(diff["commits"][-1]["commit"]["committer"]["date"]) > moment(observed):
            raise ValueError("commit dated after observation")
        return {path for f in entries for path in (f["filename"], f.get("previous_filename")) if path}

    if landed["merge_base_commit"]["sha"] != base:
        raise ValueError("expected a forward interval on main")
    if not landed["commits"]:
        raise ValueError("expected at least one landing")
    main = landed["commits"][-1]["sha"]
    changed = paths(landed, base, main, cut)
    rows = []
    for number, when, tip, diff in proposals:
        if moment(when) > moment(cut):
            raise ValueError("future observation")
        files = paths(diff, main, tip, when)
        rows.append([number, when, tip, len(changed & files), sorted(surfaces(files))])
    return {"cut": cut, "from": base, "main": main, "landed": sorted(surfaces(changed)),
            "work": sorted(rows), "unavailable": sorted(unavailable)}


def propose(window, budget, method="area"):
    """A slot buys one proposed head inspection, with equal cost by assumption."""
    if method not in METHODS or type(budget) is not int or budget < 0:
        raise ValueError("unknown policy or invalid budget")
    cut = moment(window["cut"])
    unknown = window["unavailable"]
    seen = set(unknown)
    if len(unknown) != len(seen):
        raise ValueError("duplicate proposal")
    ranked = []
    for number, when, tip, common, areas in window["work"]:
        if number in seen or not tip or type(common) is not int or common < 0:
            raise ValueError("duplicate proposal or invalid head")
        seen.add(number)
        at = moment(when)
        if at > cut:
            raise ValueError("future head")
        overlap = sorted(set(areas).intersection(window["landed"]))
        if method == "area" and overlap:
            rank = (2, 0)
            question = "Check migration ancestry in " + ", ".join(overlap)
        elif method != "recent" and common:
            rank = (1, common)
            question = f"Check {common} shared paths"
        else:
            rank = (0, 0)
            question = "Inspect recent proposal evidence"
        ranked.append((rank, at, -number, {"pr": number, "tip": tip, "check": question}))
    ordered = [r[-1] for r in sorted(ranked, reverse=True)]
    return {"inspect": ordered[:budget], "deferred": [r["pr"] for r in ordered[budget:]],
            "unavailable": list(unknown)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, default=3)
    parser.add_argument("--method", choices=METHODS, default="area")
    parser.add_argument("--windows", type=Path, default=Path(__file__).with_name("windows.jsonl"))
    args = parser.parse_args()
    for line in args.windows.read_text(encoding="utf-8").splitlines():
        window = json.loads(line)
        print(json.dumps({"cut": window["cut"], **propose(window, args.budget, args.method)}))
