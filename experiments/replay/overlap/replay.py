"""Offline reconstruction from dated incoming references and recorded PR state."""
from collections import defaultdict
from datetime import datetime
from itertools import combinations
import json
from pathlib import Path
import re

ROOT = Path(__file__).parent


def read(name):
    return [json.loads(s) for s in (ROOT / (name + ".jsonl")).read_bytes().splitlines()]


def open_at(p, t):
    """A prior close matters even if someone later reopened the proposal."""
    active = p["open"] < t
    for stamp, event, _ in p["history"]:
        if stamp >= t:
            break
        active = event == "reopen"
    return active and (not p["merge"] or p["merge"] > t)


def elapsed(t, start):
    def utc(x):
        return datetime.fromisoformat(x.replace("Z", "+00:00"))
    return int((utc(t) - utc(start)).total_seconds())


def candidates(require_prior_link=True):
    issues = read("issues")
    prs = {p["pr"]: p for p in read("proposals")}
    neighbors = set()
    overlaps = defaultdict(list)
    for issue in issues:
        seen = {}
        for pr, stamp in issue["refs"]:
            seen[pr] = min(seen.get(pr, stamp), stamp)
        for i, j in combinations(sorted(seen), 2):
            neighbors.add((i, j))
            for first, second in ((i, j), (j, i)):
                t = prs[first]["merge"]
                if t and open_at(prs[second], t) and (not require_prior_link or max(seen[i], seen[j]) < t):
                    overlaps[first, second].append(issue["issue"])
    return len(neighbors), dict(overlaps)


def draft_at(row, stamp):
    state = row["draft"]
    for t, kind in reversed(row["events"]):
        if t > stamp:
            state = kind == "ReadyForReviewEvent"
    return state


def outcomes():
    prs = {p["pr"]: p for p in read("proposals")}
    activity = {a["pr"]: a for a in read("activity")}
    drafts = {row["pr"]: row for row in read("drafts")}
    _, hits = candidates()
    for (first, second), issues in sorted(hits.items()):
        t, other = prs[first]["merge"], prs[second]
        rec = activity[second]
        later = sorted([s for s, *_ in rec["statements"] + rec["commits"] if s > t])
        url = "https://github.com/jupyter/notebook/pull/" + str(first)
        yield dict(first=first, other=second, issues=issues, draft=draft_at(drafts[second], t),
                   linked_close=any(s >= t and k == "close" and via == url
                                    for s, k, via in other["history"]),
                   close_seconds=elapsed(other["closed"], t) if other["closed"] else None,
                   first_activity_seconds=elapsed(later[0], t) if later else None,
                   later_commits=sum(s > t for s, _ in rec["commits"]))


def routing(nested=False):
    """Reproduce only the recorded expressions on one-line sample paths."""
    groups = defaultdict(dict)
    for item in read("routes"):
        groups[item["revision"]][item["source"]] = re.compile(item["pattern"])
    for sha, patterns in groups.items():
        routes = ["notebooks", "edit", "consoles", "terminals"]
        for route in routes:
            if nested:
                suffix = {"notebooks": ".ipynb", "edit": ".txt"}.get(route, "")
                paths = [f"/{route}/{inside}/item{suffix}" for inside in routes]
            else:
                paths = ["/" + route + "/item", "/tree/example/" + route + "/item"]
            for path in paths:
                matches = [k for k, p in patterns.items() if p.search(path)]
                yield sha, path, matches


if __name__ == "__main__":
    print("Unique pairs", candidates()[0])
    for row in outcomes():
        print(json.dumps(row))
    for nested in [False, True]:
        for sha, path, matches in routing(nested):
            print(sha[:8], path, matches)
