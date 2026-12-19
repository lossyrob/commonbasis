"""Reconstruct the staged handoff from public records saved locally.

From experiments/replay use python3 -B -m returning.scope PAGES COMPARISON
with an optional --binary pointing at a trusted CLI with project views.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from intake.window import COLUMNS, export, instant, recover
from returning.replay import client, require


CUTS = ("2025-05-26T00:00:00Z", "2025-05-27T00:00:00Z", "2025-05-27T14:00:21Z",
        "2025-05-27T14:01:00Z", "2025-05-28T13:22:53Z")


def fields(diff):
    require(diff["merge_base_commit"]["sha"] == "939d08119e80058f191da74f3e043d5b01b6ae2a"
            and diff["commits"][-1]["sha"] == "fb4140a1bd619f26ad73d344059bcb4fcd24b7cf",
            "expected the selected Saleor comparison")
    migrations = [f for f in diff["files"] if "/migrations/" in f["filename"]]
    require(len(diff["files"]) == 93 and len(migrations) == 30, "incomplete file list")
    names = Counter()
    for file in migrations:
        added = [s for s in file["patch"].splitlines() if s.startswith("+")]
        require(file["status"] == "added" and len(added) == file["additions"], "partial migration")
        for line in added:
            names.update(re.findall(r"\bmodels\.([A-Za-z]+Field)\s*\(", line))
    return names


def matches(title, names):
    return bool(set(re.findall(r"\w+", title.casefold())) & {k.casefold() for k in names})


def survey(pages, diff, root, binary=None):
    names = fields(diff)
    snapshots = []
    count = 0
    cuts = []
    results = []

    def cli(*args):
        raw = run(*args, raw=True)
        return json.loads(raw), len(raw)

    def read(*args):
        page, size = cli("--project", "may", *args)
        rows = []
        while True:
            require(page["through"] == count, "unexpected cutoff")
            if "threads" in page:
                rows.extend(t["original"] for t in page["threads"])
            else:
                rows.extend(page["receipts"])
            require(len(rows) <= count, "extra receipts in scan")
            if not page["next_cursor"]:
                break
            page, amount = cli("--project", "may", args[0] if args else "view",
                               "--cursor", page["next_cursor"])
            size += amount
        begin = int(args[2]) if args else 0
        ordered = list(range(begin + 1, count + 1))
        if not args:
            ordered.reverse()
        require([r["event"] for r in rows] == ordered, "missing or reordered receipt")
        hits = []
        for row in rows:
            item = row["finding"]
            data = (root / item["source"]).read_bytes()
            require(hashlib.sha256(data).hexdigest() == item["source_revision"], "bad source")
            title = item["note"].split("\t")[-1]
            if matches(title, names):
                hits.append(json.loads(data)["id"])
        return dict(receipts=len(rows), bytes=size, titles=hits)

    if binary:
        run = client(binary, root, "may")
        build, _ = cli("version")
        cli("project", "create", "may")
    for i, at in enumerate(CUTS):
        rows = recover(pages, 36382, 36422, instant(at))
        current = {r["id"]: r for r in rows}
        last = snapshots[-1] if snapshots else {}
        folder = root / f"cut-{i}"
        export(rows, folder, [r["component"] for r in rows])
        index = folder / "index.tsv"
        for row in rows:
            if row == last.get(row["id"]):
                continue
            count += 1
            if binary:
                message = "\t".join(" ".join(str(row[k]).split()) for k in COLUMNS)
                file = folder / f"{row['id']}.json"
                digest = hashlib.sha256(file.read_bytes()).hexdigest()
                ack, _ = cli("--project", "may", "note", message,
                             "--source", file.relative_to(root).as_posix(), "--revision", digest)
                require(ack["event"] == count and ack["client_build"] == build["build"],
                        "unexpected receipt")
        result = dict(at=at, tickets=len(rows), through=count, index_bytes=index.stat().st_size,
                      titles=[r["id"] for r in rows if matches(r["summary"], names)])
        if i >= 3:
            for since, previous in zip(cuts[:3], snapshots[:3]):
                changed = [n for n in current if current[n] != previous.get(n)]
                result[f"after_{since}"] = dict(
                    changed=changed, titles=[n for n in changed if n in result["titles"]])
                if binary:
                    result[f"after_{since}"]["inbox"] = read("inbox", "--after", str(since))
            if binary:
                result["view"] = read()
        snapshots.append(current)
        cuts.append(count)
        results.append(result)
    return dict(fields=names, build=build if binary else None, snapshots=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages", type=Path)
    parser.add_argument("comparison", type=Path)
    parser.add_argument("--binary", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        result = survey(args.pages, json.loads(args.comparison.read_bytes()), Path(tmp), args.binary)
        print(json.dumps(result, indent=2))
