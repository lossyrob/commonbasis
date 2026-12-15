"""Recreate the blinded inputs and check the known counterexample in temporary copies."""
import difflib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile


REVISION = "de3c164c46fd3d70bb014980df03afe9a650f17d"
CHECK = Path("experiments/catalog/check.py")
HANDOFF = """# Catalog handoff

## Which evidence counts?

The catalog guide's promise in “Try the experiment” depends on the scope comparison in experiments/catalog/check.py. Tests of the preview and the installer cover different contexts. Preserve the distinction between the context a result claims and the context the question asks about.

## How to reproduce the examples

The worked report in experiments/catalog/results.md comes from check.py. The order-of-arrival walkthrough comes from test_propagation.py. The latter explores a supplied pool of possible checks.
"""
INDEX = """# Source index

[experiments/catalog/check.py](experiments/catalog/check.py) → [Which evidence counts?](notes/review.md#which-evidence-counts)
"""
PROBE = """
from check import load, check
model = load()
del model['records']['older_B']['scope']['build']
model['records']['run_B']['scope']['zone'] = 'east'
cases = {c['id']: c for c in model['checks']}
for name in ('today', 'pair'):
    print(check(model, cases[name])['status'])
"""


def prepare(root):
    archive = subprocess.check_output(["git", "archive", "--format=zip", REVISION])
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        z.extractall(root / "base")
    old = (root / "base" / CHECK).read_text(encoding="utf-8")
    needle = "set(seen) | set(target)"
    if old.count(needle) != 1:
        raise ValueError("Expected one scope comparison")
    for phase, expression in (("r1", "set(seen) & set(target)"),
                              ("r2", "set(seen).union(target)")):
        prose = root / phase / "birch"
        linked = root / phase / "cedar"
        shutil.copytree(root / "base", prose)
        new = old.replace(needle, expression)
        patch = difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                     "a/" + str(CHECK), "b/" + str(CHECK))
        (prose / CHECK).write_text(new, encoding="utf-8")
        (prose / "pending.diff").write_text("".join(patch), encoding="utf-8")
        (prose / "notes").mkdir()
        (prose / "notes/review.md").write_text(HANDOFF, encoding="utf-8")
        shutil.copytree(prose, linked)
        (linked / "source-index.md").write_text(INDEX, encoding="utf-8")


def inspect(root):
    for name in ("base", "r1/birch", "r1/cedar", "r2/birch", "r2/cedar"):
        cwd = root / name / CHECK.parent

        def run(*args):
            # The archived checker uses the child's default stdout encoding.
            return subprocess.check_output([sys.executable, "-B", *args], cwd=cwd,
                                           stderr=subprocess.STDOUT, encoding="utf-8",
                                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))

        tests = run("-m", "unittest").strip().splitlines()[-1]
        same = run("check.py") == (cwd / "results.md").read_text(encoding="utf-8")
        answers = run("-c", PROBE).splitlines()
        print(name, tests, "report matches", same, "missing / extra", *answers)
        expected = "entailed" if name.startswith("r1/") else "open"
        if tests != "OK" or not same or answers != [expected, expected]:
            raise ValueError("Unexpected result in " + name)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        prepare(Path(tmp))
        inspect(Path(tmp))
