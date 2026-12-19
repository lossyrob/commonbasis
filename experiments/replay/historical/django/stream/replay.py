"""Replay selected Django sources from a local bare repository. No network access needed."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import re
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
ANCHOR = "a76035e925ff4e6d8676c65cb135c74b993b1039"
PARENT = "136a1e89278070fd100f27d9519529be8a8a8c10"
END = "c1fa3fdd040718356e5a3b9a0fe699d73f47a940"
SOURCES = {"django/db/models/expressions.py", "django/db/models/fields/json.py",
           "docs/ref/models/expressions.txt"}


def git(repo, *args):
    return subprocess.check_output(["git", "--git-dir", str(repo), *args])


def snapshots(repo):
    commits = git(repo, "rev-list", "--reverse", "--first-parent", "--timestamp",
                  PARENT+"^.."+END).decode().splitlines()
    assert len(commits) == 326
    assert [c.split()[1] for c in commits[:2]] == [PARENT, ANCHOR]
    prior = None
    for index, line in enumerate(commits, -1):
        stamp, oid = line.split()
        when = datetime.fromtimestamp(int(stamp), timezone.utc)
        paths = set()
        if prior is not None:
            names = git(repo, "diff", "--no-renames", "--name-only", "-z", prior, oid)
            paths = set(filter(None, names.decode().split("\0")))
        yield dict(n=index, revision=oid, utc=when.isoformat(), cites=sorted(SOURCES & paths),
                   composite=any(p.startswith("tests/composite_pk/") for p in paths)), paths
        prior = oid


def tree(repo, oid, dest, previous):
    # Build just the Django package. No applications, installations or project hooks.
    current = {}
    for entry in git(repo, "ls-tree", "-r", "-z", oid, "django").split(b"\0"):
        if not entry:
            continue
        info, name = entry.decode().split("\t", 1)
        mode, kind, digest = info.split()
        if (kind != "blob" or mode not in {"100644", "100755"} or
                not name.startswith("django/") or ".." in Path(name).parts or
                not re.fullmatch("[a-f0-9]{40}", digest)):
            raise ValueError(name)
        current[name] = digest
    for name in previous.keys() - current.keys():
        (dest / name).unlink()
    changes = [(name, digest) for name, digest in current.items() if digest != previous.get(name)]
    if changes:
        result = subprocess.run(["git", "--git-dir", str(repo), "cat-file", "--batch"],
                                input=b"".join((sha + "\n").encode() for _, sha in changes),
                                stdout=subprocess.PIPE, check=True)
        offset = 0
        for name, digest in changes:
            end = result.stdout.index(b"\n", offset)
            sha, kind, size = result.stdout[offset:end].decode().split()
            assert kind == "blob" and sha == digest
            offset = end + 1
            file = dest / name
            file.parent.mkdir(exist_ok=True, parents=True)
            file.write_bytes(result.stdout[offset:offset+int(size)])
            offset += int(size) + 1
        assert offset == len(result.stdout)
    return current


def check(python, program, root):
    start = time.monotonic()
    p = subprocess.run([str(python), "-B", str(program)], cwd=root, timeout=12,
                       env={"PYTHONPATH": str(root), "PYTHONNOUSERSITE": "1", "HOME": str(root),
                            "LC_ALL": "C", "PATH": os.defpath, "TZ": "UTC"},
                       capture_output=True, text=True)
    result = {"elapsed_ms": round(1000*(time.monotonic()-start), 2), "exit": p.returncode}
    if p.returncode:
        result["error"] = p.stderr.splitlines()[-1][:150]
    else:
        result["observations"] = json.loads(p.stdout)
    return result


def run(repo, python, selection):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        previous = None
        current = {}
        for rev, paths in snapshots(repo):
            if selection and rev["n"] not in selection:
                continue
            if previous is None or selection or any(p.startswith("django/") for p in paths):
                current = tree(repo, rev["revision"], folder, current)
            for label, script in (("prior", "originbox/keep/probe.py"), ("other", "additional.py")):
                rev[label] = check(python, HERE / script, folder)
            print(json.dumps(rev, sort_keys=True), flush=True)
            previous = rev


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("bare_repo", type=Path)
    args.add_argument("python", type=Path)
    args.add_argument("--only", type=int, nargs="+")
    arg = args.parse_args()
    run(arg.bare_repo.resolve(), arg.python.absolute(), arg.only)
