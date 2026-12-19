"""Recover a bounded, offline queue from local copies of public Django Trac tickets.

Use unmodified ticket pages, not version pages. Never execute the scripts they
contain. The views are local research inputs, not part of the published record.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
COLUMNS = ("id", "time", "component", "type", "stage", "status", "resolution",
           "severity", "version", "has_patch", "summary")


def instant(text):
    """Use UTC everywhere, including at the boundary between two edits."""
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def stamp(micros):
    return EPOCH + timedelta(microseconds=micros)


def fields(page, name):
    matches = re.findall(r"^\s*var " + name + r"=(.*);\s*$", page, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"Expected one Trac {name} history")
    return json.loads(matches[0])


def as_of(page, cutoff):
    """Roll fields back and select the last visible edit of each comment."""
    current = fields(page, "old_values")
    if instant(current["time"]) > cutoff:
        return None
    changes = fields(page, "changes")
    if [c["date"] for c in changes] != sorted(c["date"] for c in changes):
        raise ValueError("Out-of-order history")
    record = {key: current[key] for key in (*COLUMNS, "description")}
    for change in reversed(changes):
        if stamp(change["date"]) <= cutoff:
            break
        for key, delta in change["fields"].items():
            if key in record:
                if record[key] != delta["new"]:
                    raise ValueError(f"Discontinuous {key} history on {record['id']}")
                record[key] = delta["old"]

    record["comments"] = []
    for change in changes:
        if not change["permanent"] or stamp(change["date"]) > cutoff:
            continue
        edits = [v for v in change["comment_history"].values() if stamp(v["date"]) <= cutoff]
        if not edits:
            raise ValueError(f"Missing comment history on {record['id']}")
        visible = max(edits, key=lambda v: v["date"])
        if visible["comment"].strip():
            record["comments"].append({
                "number": change["cnum"],
                "posted": stamp(change["date"]).isoformat(),
                "version_at": stamp(visible["date"]).isoformat(),
                "text": visible["comment"],
            })
    return record


def recover(folder, start, end, cutoff):
    rows = []
    for number in range(start, end + 1):
        page = (folder / str(number)).read_text(encoding="utf-8")
        if fields(page, "old_values")["id"] != number:
            raise ValueError(f"Expected ticket {number}")
        row = as_of(page, cutoff)
        if row is not None:
            rows.append(row)
    return rows


def export(rows, output, components=()):
    """Index all reports. Include text for assigned and unreviewed components."""
    components = set(components) | {r["component"] for r in rows
                                    if r["stage"] == "Unreviewed" and r["status"] != "closed"}
    output.mkdir()
    with (output / "index.tsv").open("w", encoding="utf-8", newline="") as stream:
        stream.write("\t".join(COLUMNS) + "\n")
        for row in rows:
            values = (" ".join(str(row[k]).split()) for k in COLUMNS)
            stream.write("\t".join(values) + "\n")
            if row["component"] in components:
                target = output / f"{row['id']}.json"
                target.write_text(json.dumps(row, indent=2, ensure_ascii=False) + "\n",
                                  encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages", type=Path)
    parser.add_argument("directory", type=Path, help="new output directory")
    parser.add_argument("--first", type=int, required=True)
    parser.add_argument("--last", type=int, required=True)
    parser.add_argument("--at", type=instant, required=True, help="YYYY-MM-DDTHH:MM:SSZ")
    parser.add_argument("--component", action="append", default=[], help="also include these details")
    args = parser.parse_args()
    if args.last < args.first:
        parser.error("last must be at least first")
    export(recover(args.pages, args.first, args.last, args.at), args.directory, args.component)
