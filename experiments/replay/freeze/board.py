"""Count reachable exceptions on three public Kubernetes release boards.

Run without arguments on the frozen CSV. With --project, read that board's
paginated REST items (gh api --paginate --slurp) from stdin and emit CSV.
"""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).parent
BOARDS = {241: "1.36", 264: "1.37", 269: "1.38"}
COLUMNS = ("board", "item", "kind", "ref", "title_digest", "phase", "status", "pulls")
CODE = "Code and Test Freeze"
PULL = re.compile(r"https://github.com/kubernetes/([\w-]+)/pull/(\d+)")


def raw(value):
    if not isinstance(value, dict):
        return value
    return value["raw"] if "raw" in value else raw(value["name"])


def project(number, item):
    """Keep an issue number or an explicit draft marker. Never join on title alone."""
    fields = {v["name"]: raw(v.get("value")) for v in item["fields"]}
    title = fields["Title"].strip()
    kind = item["content_type"]
    if kind == "Issue":
        ref = str(item["content"]["number"])
        if item["content"]["html_url"] != "https://github.com/kubernetes/enhancements/issues/" + ref:
            raise ValueError("Unexpected source repository")
    elif kind == "DraftIssue":
        ref = ""
        prefix = re.fullmatch(r"(KEP-\d+):?\s+(.+)", title)
        suffix = re.fullmatch(r"(.+?)\s+(#\d+)", title)
        if prefix and not suffix:
            ref, title = prefix.groups()
        elif suffix and not prefix:
            title, ref = suffix.groups()
    else:
        raise ValueError(kind)
    links = fields.get("Exception Related PRs") or ""
    if PULL.sub("", links).replace(",", "").strip():
        raise ValueError("Check unrecognized PR reference")
    return [number, item["id"], kind, ref, sha256(title.encode()).hexdigest(),
            fields.get("Exception Request Type"), fields.get("Exception Status"),
            " ".join(repo + "/" + pr for repo, pr in PULL.findall(links))]


def read():
    with (HERE / "items.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def issue(row, rows):
    """Return the unique same-board enhancement candidate, or leave it open."""
    if row["kind"] == "Issue":
        return row["ref"]
    marker = re.fullmatch(r"(?:KEP-|#)(\d+)", row["ref"])
    if not marker:
        return None
    matches = [x for x in rows if x["kind"] == "Issue" and x["board"] == row["board"]
               and x["ref"] == marker[1] and x["title_digest"] == row["title_digest"]]
    return marker[1] if len(matches) == 1 else None


def approvals(rows):
    return [r for r in rows if r["phase"] == CODE and r["status"] == "Approved"]


def summary(rows):
    accepted = approvals(rows)
    return dict(items=len(rows), approved=len(accepted),
                direct=sum(x["kind"] == "Issue" for x in accepted),
                with_candidates=sum(issue(x, rows) is not None for x in accepted),
                with_code_link=sum(any(p.startswith("kubernetes/") for p in x["pulls"].split())
                                   for x in accepted))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=int, choices=BOARDS)
    args = parser.parse_args()
    if args.project:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(COLUMNS)
        for page in json.load(sys.stdin):
            for obj in page:
                writer.writerow(project(args.project, obj))
    else:
        data = read()
        for board, release in BOARDS.items():
            print(release, summary([r for r in data if r["board"] == str(board)]))
        print("All", summary(data))
