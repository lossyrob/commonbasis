"""Validate the archive. Specify a disposable bare Git directory to recheck pairs."""
import argparse
from functools import lru_cache
import os
from pathlib import Path
import re
import subprocess

if __package__:
    from .score import windows, stamp
else:
    from score import windows, stamp


def oid(value):
    if not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError(value)
    return value


class Mirror:
    def __init__(self, path):
        self.root = path.resolve(strict=True)
        if self.run("rev-parse", "--is-bare-repository") != ["true"]:
            raise ValueError("Expected a disposable bare Git repository")

    def run(self, *args, expected=0):
        env = {"PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_CONFIG_GLOBAL": os.devnull}
        p = subprocess.run(["git", "--git-dir=" + str(self.root), *args], env=env,
                           capture_output=True, text=True, timeout=60)
        if p.returncode != expected:
            raise ValueError((args, p.stderr[:120]))
        return p.stdout.splitlines()

    @lru_cache(None)
    def files(self, a, b):
        return set(self.run("diff", "--name-only", "--no-renames", a, b))

    @lru_cache(None)
    def conflicts(self, a, b, count):
        tree, *paths = self.run("merge-tree", "--write-tree", "--name-only", "--no-messages",
                                a, b, expected=int(count > 0))
        oid(tree)
        if len(paths) != count or len(set(paths)) != count:
            raise ValueError((a, b, paths, count))
        return set(paths)


def check(name, repo=None):
    observations = 0
    for week, rows in windows(name):
        start = stamp(week["date"] + "T00:00:00Z")
        end = start + 7 * 86400
        base = oid(week["base"])
        ticks = week["landings"]
        if not len({r[0] for r in rows}) == len(rows) == week["counts"]["open"]:
            raise ValueError("row count")
        last, old = start, base
        for new, date in ticks:
            if not last <= stamp(date) <= end:
                raise ValueError(date)
            oid(new)
            if repo:
                parents, when = repo.run("show", "-s", "--format=%P %ct", new)[0].rsplit(" ", 1)
                if parents.split()[0] != old or int(when) != stamp(date):
                    raise ValueError(new)
            last, old = stamp(date), oid(new)
        for pr, head, observed, size, stop, reason, initial, events in rows:
            oid(head)
            if stamp(observed) > start or not start < stamp(stop) <= end:
                raise ValueError(pr)
            if size != sum(stamp(t) < stamp(stop) for _, t in ticks):
                raise ValueError((pr, size))
            changes = {i: (touch, count) for i, touch, count in events}
            if len(changes) != len(events) or any(i < 0 or i >= size for i in changes):
                raise ValueError(pr)
            old, current = base, initial
            if repo:
                previous = repo.conflicts(base, head, initial)
                proposal = repo.files(repo.run("merge-base", base, head)[0], head)
            for i, (new, _) in enumerate(ticks[:size]):
                overlap, count = changes.get(i, (0, current))
                if count < current or overlap < 0 or min(count, current) < 0:
                    raise ValueError((pr, i))
                if repo:
                    paths = repo.conflicts(new, head, count)
                    if not previous <= paths or overlap != len(proposal & repo.files(old, new)):
                        raise ValueError((pr, i, new))
                    previous = paths
                old, current = new, count
            observations += size + 1
    return observations


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=["kafka", "saleor"])
    parser.add_argument("--mirror", type=Path)
    args = parser.parse_args()
    print(check(args.sample, Mirror(args.mirror) if args.mirror else None), "observations")
