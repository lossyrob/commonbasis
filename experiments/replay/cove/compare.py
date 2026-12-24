"""Run the frozen builder's preflight in a disposable office. No Git or live store."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from . import matrix


def office(stage, rows=None):
    """Materialize only the source versions that were visible at a given visit."""
    data = matrix.load("office")
    result = dict(data["initial"])
    if stage >= 1:
        result.update(data["requested"])
    if stage >= 2:
        result.update(data["accepted"])
    if rows is None:
        rows = matrix.load("inventory")["accepted" if stage == 2 else "prior"]
    result["pack.py"] = ('"""The installed sensor pack. One record per supported selection."""\n'
                         '\ndef load():\n    return ' + repr(rows) + '\n')
    return result


def combined(arm, candidate, stage, rows=None):
    files = office(stage, rows)
    files["navigator.py"] = (matrix.HERE / (arm + ".py")).read_text(encoding="utf-8")
    files["checks.json"] = json.dumps(candidate["sample"]) + "\n"
    files["footer.txt"] = candidate["footer"]
    return files


def preflight(files):
    """Only for these inspected fixtures. The program imports navigator and pack."""
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_bytes(text.encode("utf-8"))
        (root / "preflight.py").write_bytes((matrix.HERE / "preflight.py").read_bytes())
        run = subprocess.run([sys.executable, "-B", "-E", "-s", "preflight.py"],
                             cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             timeout=15)
        if run.returncode not in (0, 1) or run.stderr:
            raise RuntimeError(run.stderr)
        return dict(exit=run.returncode, output=run.stdout.decode("utf-8").splitlines())


def consolidate(files):
    """Sensitivity only. Keep the accepted ledger facts but append to the original logs."""
    data = dict(files)
    data["registry/builds.csv"] += data.pop("registry/append.csv").split("\n", 1)[1]
    data["intake/accepted"] += data.pop("intake/service-02")
    data["inventory/lockers"] += data.pop("inventory/service-02")
    return data
