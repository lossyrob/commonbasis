"""Reproduce the supplied bytes from the two frozen inputs, without new agents."""
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from reader import answer


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "7abd1cd4e16ab384456a3934e91597ca7ed4dc95"
HANDOFF = "0544abf06320285e517bfb4bc52ac695e8c679da"
FINGERPRINT = "1d1e3bf3a2a136f277a2450b0de2616d40cccd3d5fd0bb7b28ae58f470ddbda1"


def extract(rev, root, *paths):
    data = subprocess.check_output(
        ["git", "-c", "core.autocrlf=false", "archive", "--format=zip", rev, *paths],
        cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(root)


def prepare(folder):
    """Only the notices change between runs. Isolate the generator from readers."""
    tool, sources = folder / "generator", folder / "source"
    extract(HANDOFF, tool, "experiments")
    extract(BASE, sources)
    note = Path("experiments/alignment/selection.md")
    (sources / note).write_bytes((tool / note).read_bytes())
    files = {p.relative_to(sources).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sources.rglob("*") if p.is_file()}
    if hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest() != FINGERPRINT:
        raise ValueError("Common source tree differs from the one supplied")
    # The archived planner also needs the original Git objects for its two probes.
    git_dir = subprocess.check_output(["git", "rev-parse", "--absolute-git-dir"],
                                      cwd=ROOT, text=True).strip()
    env = dict(os.environ, GIT_DIR=git_dir, GIT_CONFIG_COUNT="1",
               GIT_CONFIG_KEY_0="core.autocrlf", GIT_CONFIG_VALUE_0="false")
    for mode, option in (("ordinary", "--notices"), ("plan", "--timeline")):
        data = subprocess.check_output(
            [sys.executable, "-B", str(tool / "experiments/alignment/test_commitment.py"), option],
            cwd=ROOT, env=env)
        (sources / "notices.txt").write_bytes(data)
        yield mode, sources


def recount(root, calls):
    if not calls or calls[0]["args"] != ["start"]:
        raise ValueError("No opening handoff")
    totals = Counter()
    for i, call in enumerate(calls, 1):
        data = answer(root, call["args"])
        if not call["ok"] or len(data) != call["size"]:
            raise ValueError(f"Unreproduced call {i}: {call}")
        totals[call["args"][0]] += len(data)
    return dict(calls=len(calls), **totals, total=sum(totals.values()))


if __name__ == "__main__":
    log = json.loads((HERE / "reads.json").read_bytes())
    with tempfile.TemporaryDirectory() as tmp:
        for mode, sources in prepare(Path(tmp)):
            print(mode, recount(sources, log[mode]))
