"""Screen one revision for single-line expect calls with no matcher.

Read tracked TypeScript tests as text. This small screen does not parse strings,
multiline statements or arbitrary nesting. The output is an advisory lead.
"""
import re
from pathlib import Path
import subprocess
import sys

BARE = re.compile(r"^[ \t]*expect\((?:[^()\n]|\([^()\n]*\))*\);[ \t]*$", re.M)


def screen(text):
    return [(text.count("\n", 0, m.start()) + 1, m.group().strip())
            for m in BARE.finditer(text)]


def scan(root, revision):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args])
    tree = git("rev-parse", "--verify", revision + "^{commit}").decode().strip()
    paths = git("ls-tree", "-r", "--name-only", "-z", tree, "ui-tests/test")
    files = [p.decode() for p in paths.split(b"\0") if p.endswith(b".ts")]
    size = 0
    hits = []
    for path in files:
        data = git("show", f"{tree}:{path}")
        size += len(data)
        for line, text in screen(data.decode("utf-8").replace("\r\n", "\n")):
            hits.append([path, line, text])
    return dict(revision=tree, files=len(files), bytes=size, hits=hits)


def notice(before, after):
    lines = ["Local advisory check of ui-tests/test/**/*.ts",
             "Single-line expect calls that may be missing a matcher. Limited text pattern.",
             f"Base {before['revision'][:8]}. Candidate {after['revision'][:8]}."]
    old = {(f, s) for f, _, s in before["hits"]}
    for path, line, text in after["hits"]:
        where = "also seen in base" if (path, text) in old else "candidate only"
        lines.append(f"{path}:{line} ({where}) {text}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    directory, base, head = sys.argv[1:]
    print(notice(scan(Path(directory), base), scan(Path(directory), head)), end="")
