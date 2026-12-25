"""Recheck the archived August drafts against four historical Git trees.

Read blobs into throwaway directories. Only check context, never run the tests.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).parent
PENDING = "e1bbe7a731e44efe339404c36fa44c055b544c49"
PARENT = "a74a95b31158dbc65e8b9c4cbe5901d78be35788"
LAND = "c04514fe115d93431f8b0d046bc31b786e029e7b"


def observe(directory):
    def git(*args):
        return subprocess.check_output(["git", "-C", directory, *args])

    record = json.loads((HERE / "drafts.json").read_bytes())
    result = []
    for ref in (record["revision"], PENDING, PARENT, LAND):
        paths = git("ls-tree", "-r", "--name-only", ref, "ui-tests/test").decode().splitlines()
        files = ["ui-tests/test/" + name for name in
                 ("editor.spec.ts", "filebrowser.spec.ts", "terminal.spec.ts", "files/long-file.txt")]
        with tempfile.TemporaryDirectory() as tmp:
            for name in files:
                if name in paths:
                    target = Path(tmp) / name
                    target.parent.mkdir(exist_ok=True, parents=True)
                    target.write_bytes(git("show", ref + ":" + name))
            for key, item in record["drafts"].items():
                patch = item["patch"]
                touched = [s.split(" b/")[-1] for s in patch.splitlines() if s.startswith("diff --git ")]
                if not touched or not set(touched).issubset(files):
                    raise ValueError("unexpected diff")
                checks = {}
                for label, args in [("whole", []), ("terminal", ["--include=" + files[2]])]:
                    run = subprocess.run(["git", "apply", "--check", "--whitespace=error-all",
                                          *args, "-"], input=patch.encode(), cwd=tmp, capture_output=True)
                    if run.returncode and b"patch does not apply" not in run.stderr:
                        raise ValueError(run.stderr)
                    checks[label] = run.returncode == 0
                result.append(dict(revision=ref, arm=key, **checks))
    return result


if __name__ == "__main__":
    if observe(sys.argv[1]) != json.loads((HERE / "applies.json").read_bytes()):
        raise SystemExit("draft observations differ")
    print("Draft observations match")
