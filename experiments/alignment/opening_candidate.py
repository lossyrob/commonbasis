"""Crank 36. Apply one candidate only in a temporary local clone, then remove the clone."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from opening_rehearsal import (
    ALIGNMENT, BUILD, EXPECTED, ORIGINAL, PASSAGES, REPLAY, ROOT, SAVED, git, run,
)
from uncovered import CASES, apply_edits

BASE = "c29ca56ad993fe2d7f1e35c94dbc944c924ec2e6"
PATCH = ROOT / ALIGNMENT / "opening-candidate.patch"


def check(root, *args):
    result = subprocess.run([sys.executable, "-B", "loop.py", *args], cwd=root, capture_output=True)
    log = result.stderr.decode()
    if result.returncode or "skipped" in log:
        raise RuntimeError(log + result.stdout.decode())
    counts = re.findall(r"Ran (\d+) tests", log)
    assert counts == ["14", "68", "19"], counts
    return result.stdout.decode()


def trial(root):
    path = root / "README.md"
    old = path.read_bytes()
    prior = json.loads(run(root, REPLAY))
    build = run(root, BUILD)
    prior_queue = (root / "NEXT.md").read_bytes()
    expected = (root / SAVED).read_bytes()
    git(root, "apply", "--check", str(PATCH))
    git(root, "apply", str(PATCH))
    live = path.read_text(encoding="utf-8")
    assert hashlib.sha256(live.encode()).hexdigest() == EXPECTED
    assert live.partition("## Start with a failure")[2] == old.decode().partition("## Start with a failure")[2]
    assert old == git(root, "show", ORIGINAL + ":README.md") == (root / ALIGNMENT / "original.txt").read_bytes()
    assert (root / SAVED).read_bytes() == expected == run(root, REPLAY, "--historical", "--diff")
    assert json.loads(run(root, REPLAY, "--historical")) == prior
    assert run(root, BUILD) == build
    assert prior_queue.decode() in check(root)
    current = json.loads(run(root, REPLAY))
    assert current["passages"][0]["state"] == "present" and "readme_review" not in current
    assert current["passages"][1:] == prior["passages"][1:]
    assert [p["claim"] for p in current["passages"] if p["state"] == "propose"] == list(PASSAGES)
    assert prior["comparisons"] == current["comparisons"] and not current["untriaged"]
    assert not run(root, REPLAY, "--baseline", "--diff")
    draft = run(root, REPLAY, "--diff")
    subprocess.run(["git", "apply", "--check", "-"], cwd=root, input=draft, check=True)
    print("Checkpoint 101 tests. Unchanged NEXT.md. Replay bytes", len(expected), len(draft), flush=True)
    note = root / "later.ndjson"
    note.write_text(json.dumps(dict(id="later", corrects="c01")), encoding="utf-8")
    for target, extra, wanted in [("c01", note, ["opening"]),
                                   ("c02", ALIGNMENT / "correction.ndjson", list(PASSAGES))]:
        args = ("--notes", extra)
        rows = json.loads(run(root, REPLAY, *args))["passages"]
        held = [p for p in rows if p["state"] == "review"]
        assert [p["claim"] for p in held] == wanted
        assert all(target in p["challenges"].values() for p in held)
        assert run(root, REPLAY, "--diff", *args) == (draft if target == "c01" else b"")
        intake = check(root, *args)
        assert all("- " + k + " (" in intake for k in wanted)
        print("Reopened", *wanted, flush=True)
    for name, changes in CASES.items():
        if not changes:
            continue
        path.write_bytes(apply_edits(live, changes).encode())
        report = json.loads(run(root, REPLAY))
        assert report["passages"] == current["passages"]
        assert report["readme_review"] in check(root, "--refresh")
        decision = (root / "NEXT.md").read_text(encoding="utf-8").split("## If the pause")[0]
        assert "Review this intake before scheduling other work" in decision
        assert "One wave with a limit" not in decision
        print("Review before continuing", name, flush=True)
    # Reverting either to the original paragraph or to the older proposal needs review too.
    edits = json.loads((root / ALIGNMENT / "edits.json").read_bytes())
    for opening in (old.decode().split("\n\n")[2], edits["opening"]["replacement"]):
        path.write_bytes(old.decode().replace(old.decode().split("\n\n")[2], opening).encode())
        assert json.loads(run(root, REPLAY))["passages"][0]["state"] == "locate"
    path.write_bytes(live.encode())
    check(root, "--refresh")
    assert (root / "NEXT.md").read_bytes() == prior_queue
    assert prior_queue.decode() in check(root)
    print("Both reversions flagged. Restored candidate reproduces the original queue.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    with TemporaryDirectory() as folder:
        copy = Path(folder) / "candidate"
        git(ROOT, "clone", "--local", "--no-hardlinks", "--no-checkout", "-q", str(ROOT), str(copy))
        git(copy, "checkout", "-q", "--detach", BASE)
        trial(copy)
