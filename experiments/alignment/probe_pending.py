"""Iteration 1 exploration. Replay fixed examples in temporary trees from Git."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile


BASE = "de3c164c46fd3d70bb014980df03afe9a650f17d"
PENDING = "a505977f8656c3770e2b1e6534703eb4d2e7d4db"
CATALOG = Path("experiments/catalog")
MODEL = CATALOG / "catalog.json"
TRIAL = Path("experiments/alignment")


def snapshot(revision, dest):
    scope = ["README.md", "experiments"]
    if revision == PENDING:
        scope.append("docs/design/reconsideration.md")
    # Keep the saved patch and its target in the same original LF form.
    # A CRLF blank context line can make git apply reject the entire patch.
    data = subprocess.check_output(
        ["git", "-c", "core.autocrlf=false", "archive", "--format=zip", revision, *scope],
        cwd=Path(__file__).resolve().parents[2],
    )
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(dest)


def python(root, *args):
    # The archived replay predates UTF-8 output for pipes.
    return subprocess.check_output([sys.executable, "-B", *args], cwd=root,
                                   env=dict(os.environ, PYTHONIOENCODING="utf-8"))


def suite(root, path):
    result = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(path)],
        cwd=root, capture_output=True, encoding="utf-8",
        env=dict(os.environ, PYTHONIOENCODING="utf-8"),
    )
    # Only the deliberately incompatible projection should fail.
    expected = root.name == "together" and path == TRIAL
    summary = result.stderr.strip().splitlines()[-1]
    if expected:
        if result.returncode != 1 or summary != "FAILED (failures=6)":
            raise RuntimeError("Expected the six known failures. " + result.stderr)
    elif result.returncode or summary != "OK":
        raise RuntimeError(result.stderr)
    return summary


def new_samples():
    # New synthetic inputs for the proposed workload. Preserve the
    # original observations in the pending snapshot under their original IDs.
    for snapshot_id in ("s1", "s0"):
        yield json.dumps({
            "id": "packaged-audit-" + snapshot_id,
            "kind": "observation",
            "source": "Hypothetical packaged inventory at " + snapshot_id,
            "scope": {"build": "r7", "environment": "preview",
                      "workload": "packaged", "snapshot": snapshot_id},
            "expr": "extra",
        })


def inspect(root, patch):
    print(root.name, "catalog", suite(root, CATALOG))
    # Apply the *saved* draft, even when we would advise withholding it.
    subprocess.run(["git", "apply", "-"], input=patch, cwd=root, check=True)
    if not (root / TRIAL).exists():
        print("  draft applied, linked directory absent")
        return
    print("  draft applied, alignment", suite(root, TRIAL))
    report = json.loads(python(root, TRIAL / "replay.py"))
    results = report["comparisons"]
    print("  inventory", results["closed"]["if_included"],
          "pair", results["pair"]["if_included"],
          "excluded", results["closed"]["scope_mismatch"])
    print("  review", [r["claim"] for r in report["passages"] if r["state"] == "review"],
          "diff bytes", len(python(root, TRIAL / "replay.py", "--diff")))
    # One manually chosen consumer outside the README claim list.
    note = (root / "docs/design/reconsideration.md").read_text(encoding="utf-8")
    arrivals = (root / TRIAL / "arrivals.ndjson").read_text(encoding="utf-8")
    ids = {json.loads(line)["id"] for line in arrivals.splitlines()}
    cited = ("enrollment-audit", "earlier-enrollment")
    print("  sample IDs cited by the note but absent from its link",
          [key for key in cited if key in note and key not in ids])


def explore(tmp):
    base, pending = tmp / "base", tmp / "pending"
    snapshot(BASE, base)
    snapshot(PENDING, pending)
    original = (base / MODEL).read_text(encoding="utf-8")
    if original != (pending / MODEL).read_text(encoding="utf-8"):
        raise ValueError("Expected the two trees to share the catalog input")
    patch = (pending / TRIAL / "proposed.patch").read_bytes()
    revised = original.replace('"workload":"bundle"', '"workload":"packaged"')
    control = original.replace("The installer is admitted on A", "The installer has admission on A")
    if original in (revised, control):
        raise ValueError("A planned edit did not apply")

    # Each projection starts clean. Omitting the pending branch after withdrawal
    # leaves the same target files as before the proposal was considered.
    for name, source, catalog in [
        ("main", base, original),
        ("catalog-change-only", base, revised),
        ("trial-only", pending, original),
        ("together", pending, revised),
        ("amended-trial", pending, revised),
        ("unrelated-edit", pending, control),
        ("trial-withdrawn", base, revised),
    ]:
        root = tmp / name
        shutil.copytree(source, root)
        (root / MODEL).write_text(catalog, encoding="utf-8")
        if name == "amended-trial":
            (root / TRIAL / "arrivals.ndjson").write_text(
                "\n".join(new_samples()) + "\n", encoding="utf-8"
            )
        inspect(root, patch)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        explore(Path(directory))
