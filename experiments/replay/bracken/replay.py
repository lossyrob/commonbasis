"""Optional execution of the archived, local simulation in a temporary directory."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
JOBS = ("rook", "grove", "spur")


def read(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def batches():
    return {
        "clean": ["clean"] * 3,
        "example": ["clean"] * 52 + ["warning"] * 6 + ["error"] * 2,
        "warning": ["warning"] * 2 + ["clean"],
        "one-error": ["error"],
        "mixed": ["clean", "error", "warning"],
        "malformed": ["unknown"],
    }


def exercise(folder, tool, jobs):
    (folder / "printleaf.py").write_bytes(tool.encode())
    for job, code in jobs.items():
        (folder / "jobs" / (job + ".py")).write_bytes(code.encode())
    rows = []
    for name, batch in batches().items():
        (folder / "batch.json").write_bytes(json.dumps(batch).encode())
        for job in JOBS:
            run = subprocess.run(
                [sys.executable, "-B", str(folder / "jobs" / (job + ".py")), "batch.json"],
                cwd=folder, capture_output=True, timeout=10, text=True,
            )
            lines = run.stdout.splitlines()
            rows.append(dict(
                job=job, batch=name, status=run.returncode,
                sent=[s for s in lines if s.startswith("SENT ")],
                summary=[s for s in lines if not s.startswith("SENT ")],
                error=run.stderr.splitlines()[-1].split(":")[0] if run.stderr else None,
            ))
    return rows


def replay():
    desk, demo = read("desk"), read("demo")
    owners = read("wednesday")["owners"]
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        (folder / "jobs").mkdir()
        jobs = {name: desk["jobs/" + name + ".py"] for name in JOBS}
        for owner in ["initial", *owners]:
            if owner != "initial":
                jobs["rook"] = owners[owner]["code"]
            for suffix, src in [("", desk), ("-demo", demo)]:
                results[owner + suffix] = exercise(folder, src["printleaf.py"], jobs)
    return results


if __name__ == "__main__":
    results = replay()
    saved = read("results")
    if results != saved:
        raise SystemExit("Check these groups: " + repr(
            [key for key in results.keys() | saved.keys() if results.get(key) != saved.get(key)]))
    print(f"{sum(map(len, results.values()))} observations reproduced")
