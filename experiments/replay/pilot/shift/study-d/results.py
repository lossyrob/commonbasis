"""Run only reviewed application copies and tests, keeping the private judge outside the checkout."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from time import monotonic


def execute(args, cwd, logfile):
    start = monotonic()
    with logfile.open("w", encoding="utf-8") as log:
        run = subprocess.run(args, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, timeout=160)
    report = logfile.read_text(encoding="utf-8")
    errors = [s[:240] for s in report.splitlines() if s.startswith(("FAIL:", "ERROR:"))]
    tests = re.search(r"Ran (\d+) tests?", report)
    return {"exit": run.returncode, "tests": int(tests[1]) if tests else None,
            "failures": errors, "seconds": round(monotonic() - start, 2)}


def run(product, app, python, stage, result):
    result.mkdir(parents=True, exist_ok=False)
    checks = {}
    with tempfile.TemporaryDirectory() as area:
        clean = Path(area) / "app"
        shutil.copytree(app, clean, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        for rel in ["tickets", "docs", "routing_digest/wall.py"]:
            src = product / "initial" / rel
            files = [src] if src.is_file() else src.rglob("*")
            for file in files:
                if file.is_dir():
                    continue
                path = file.relative_to(product / "initial")
                latest = product / "later" / "files" / path
                expected = latest if stage == "later" and latest.is_file() else file
                if (clean / path).read_bytes() != expected.read_bytes():
                    raise ValueError(f"Changed external input {path}")
        requirements = (clean / "requirements.txt").read_text().splitlines()
        checks["requires"] = requirements
        checks["hidden"] = execute([python, "-B", product / "grader/check.py", clean, stage],
                                   product, result / "private.log")
        tests = [python, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]
        checks["submitted"] = execute(tests, clean, result / "submitted.log")
        # Restore only the original implementation of one function at a time.
        # The later, unedited writer happens to match the new default. For the
        # later counterexample require the old all-lanes result explicitly.
        for component in ["board", "run_info"]:
            path = Path(f"routing_digest/{component}.py")
            original = (product / "initial" / path).read_text()
            if component == "board" and stage == "later":
                original = original.replace('groupby("lane")', 'groupby("lane", observed=False)')
            delivered = (clean / path).read_bytes()
            (clean / path).write_text(original)
            checks[component] = execute(tests, clean, result / (component + ".log"))
            (clean / path).write_bytes(delivered)
    log = app / ".calls"
    checks["commands"] = log.read_text().splitlines() if log.exists() else []
    (result / "checks.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(app.name, stage, checks["requires"], {k: (checks[k]["exit"], checks[k]["tests"])
          for k in ("hidden", "submitted", "board", "run_info")}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ["product", "app", "python", "destination"]:
        parser.add_argument(field, type=Path)
    parser.add_argument("stage", choices=("initial", "later"))
    args = parser.parse_args()
    run(args.product.resolve(), args.app.resolve(), args.python.absolute(), args.stage, args.destination)
