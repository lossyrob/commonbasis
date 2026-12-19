"""Replay the 19 December research integration in disposable local clones.

Run with Python 3.9+ and Git from a full Simplex clone. This executes the
checkpoint at the pinned revision. Review that code before running.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

FINAL = "d2e96c9e59f829e7f1a880e8d462717c5ba932ac"
# Starting workspaces were independent. Only #85 changes its own head to fix the problem.
STARTS = {
    "fresh": FINAL,
    "83": "b60957ab95391f148c9c0ea83f9715b213805ece",
    "85-before": "b5498dd2f5ec740493a10caad3227af15f06a2ad",
    "85-after": "47d4ab10a42183d8a17103110927edfd34d5a07e",
    "86": "9aad24117f48484f82839d276461da0a36eefed8",
    "87": "3baa8bb2d75edacd4c3d4bba68e736476db72e32",
    "88": "c48bbcb9dd9e89c818b53aa4933295c122ebb966",
    "89": "f5707fab72fb8190bd3c6f58d180e31a7dfaef46",
    "88-lf": "c48bbcb9dd9e89c818b53aa4933295c122ebb966",
}


def trial(repo, name, start):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()

    git("init", "-q")
    git("config", "core.autocrlf", "false" if name == "88-lf" else "true")
    git("fetch", "-q", "--no-tags", "--no-recurse-submodules", str(Path.cwd()), FINAL)
    git("checkout", "-q", "--detach", start)
    if start != FINAL:
        git("merge", "-q", "--ff-only", FINAL)
    if git("rev-parse", "HEAD") != FINAL or git("status", "--porcelain"):
        raise RuntimeError("Not at the clean target revision")
    lines = git("ls-files", "--eol", "experiments/replay/").splitlines()
    stale = [line for line in lines if "w/crlf" in line and "eol=lf" in line]
    result = subprocess.run([sys.executable, "-B", "loop.py"], cwd=repo,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    failures = re.findall(r"^(?:FAIL|ERROR): (.*)$", result.stdout, re.M)
    counts = list(map(int, re.findall(r"^Ran (\d+) tests?", result.stdout, re.M)))
    if (result.returncode and not failures) or not counts:
        raise RuntimeError(result.stdout[-1500:])
    return dict(start=name, crlf_under_lf=len(stale), checkpoint=result.returncode,
                tests_run=sum(counts), failures=failures)


if __name__ == "__main__":
    # In particular, a caller's GIT_DIR or GIT_WORK_TREE must never redirect
    # the disposable init, checkout or fast-forward into their own project.
    for key in list(os.environ):
        if key.startswith("GIT_"):
            del os.environ[key]
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    for label, rev in STARTS.items():
        with tempfile.TemporaryDirectory() as folder:
            print(json.dumps(trial(folder, label, rev)), flush=True)
