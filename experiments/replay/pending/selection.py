"""Compare changed files of the dated UI proposals, keeping uncertain joins separate."""
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).parent
MAIN = "062a2e41d3d2170ee144deff7b8e0fd252de96e2"


def report(changes, drafts):
    matches = []
    for a, b in combinations(sorted(changes), 2):
        shared = changes[a] & changes[b]
        if shared:
            matches.append([a, b, sorted(shared)])
    substitutes = {}
    for arm, draft in drafts.items():
        paths = {line.split(" b/")[-1] for line in draft["patch"].splitlines()
                 if line.startswith("diff --git ")}
        substitutes[arm] = sorted(n for n, files in changes.items() if n != 8042 and files & paths)
    count = len(changes)
    return dict(pairs=count * (count - 1) // 2, overlap=matches, replacing_8042=substitutes)


def observe(repo, records):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args]).decode().strip()

    narrow, wide = {}, {}
    for r in records:
        rev, n = r["revision"], r["number"]
        base = git("merge-base", MAIN, rev)
        if base != r["fork"]:
            raise ValueError("check ancestry for " + str(n))
        files = set(git("diff", "--name-only", "--no-renames", base, rev).splitlines())
        wide[n] = files
        if r["in_pr_commits"]:
            narrow[n] = files
    drafts = json.loads((HERE / "drafts.json").read_bytes())["drafts"]
    return dict(narrow=report(narrow, drafts), wide=report(wide, drafts))


if __name__ == "__main__":
    stored = json.loads((HERE / "selection.json").read_bytes())
    if observe(sys.argv[1], stored["sample"]) != stored["results"]:
        raise SystemExit("selection differs")
    print("Selection matches")
