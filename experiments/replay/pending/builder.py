"""Retrospective check of direct imports in the Notebook app's build configs."""
import functools
import json
from pathlib import Path
import re
import subprocess
import sys

START = "9836de423c8206136df41124fb1143df7cd2bc4d"
END = "0807fcd48a64d9ea712fd0db7e8dfbf40239bc66"
IMPORT = re.compile(r"""\brequire\(['"]([^'"]+)['"]\)""")


def unmatched(manifest, text):
    declared = set(manifest.get("dependencies", {})) | set(manifest.get("devDependencies", {}))
    for number, line in enumerate(text.splitlines(), 1):
        for name in IMPORT.findall(line):
            if name.startswith((".", "node:")) or name in {"fs", "path", "os"}:
                continue
            package = "/".join(name.split("/")[:2 if name.startswith("@") else 1])
            if package not in declared:
                yield number, package


def observe(directory):
    def git(*args):
        return subprocess.check_output(["git", "-C", directory, *args]).decode("utf-8")

    @functools.lru_cache(None)
    def read(oid):
        return git("cat-file", "blob", oid)

    revisions = git("rev-list", "--reverse", "--first-parent", START + ".." + END).splitlines()
    if not revisions or git("rev-parse", revisions[0] + "^").strip() != START:
        raise ValueError("Need first-parent history through " + START)
    visits = []
    previous = None
    for commit in [START] + revisions:
        files = {}
        for item in git("ls-tree", "-z", commit, "app/").strip("\0").split("\0"):
            meta, path = item.split("\t", 1)
            if path == "app/package.json" or re.fullmatch(r"app/[^/]*config[^/]*\.js", path):
                files[path] = meta.split()[-1]
        if files == previous:
            continue
        manifest = json.loads(read(files["app/package.json"]))
        hits = [[path, line, package] for path in sorted(files) if path.endswith(".js")
                for line, package in unmatched(manifest, read(files[path]))]
        visits.append({"commit": commit, "configs": len(files) - 1, "hits": hits})
        previous = files
    return {"start": START, "end": END, "revisions": len(revisions) + 1, "visits": visits}


if __name__ == "__main__":
    if observe(sys.argv[1]) != json.loads(Path(__file__).with_suffix(".json").read_bytes()):
        raise SystemExit("build observations differ")
    print("Build observations match")
