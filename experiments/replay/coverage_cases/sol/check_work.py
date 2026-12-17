"""Recheck reviewed local implementations. Requires explicit invocation to run saved code."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from .compare import check_role
from .exercise import HERE, REPORT, digest, inputs

SIMPLE = REPORT + """
    def redirect(self, writer):
        old, self.writer = self.writer, writer
        return old
"""
FILES = {"listeners.py", "report.py", "test_report.py"}
REGISTERED = "d73c5a6248226c638b856a8027a1677acd6c8ce96ce72996514e3f6074fe65a4"


def verified_checks(raw):
    """Check and stage the registered LF bytes regardless of checkout line endings."""
    data = raw.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != REGISTERED:
        raise ValueError("Changed withheld checks")
    return data


def patches():
    rows = [json.loads(s) for s in (HERE / "work.jsonl").read_bytes().splitlines()]
    design = Counter((row["stage"], row["method"]) for row in rows)
    if len(set(r["run"] for r in rows)) != 8 or len(design) != 4 or set(design.values()) != {2}:
        raise ValueError("Incomplete exercise")
    for row in rows:
        check_role(row, "implementer")
        data = inputs(row["stage"], row["method"])
        if row["input"] != digest(data) or not set(row["changes"]) <= FILES:
            raise ValueError("Changed exercise or invalid file")
        if row["output"] != digest(row["changes"]) or not row["decision"].strip():
            raise ValueError("Changed implementation or missing explanation")
    return rows


RUNNER = """import json, sys, unittest
sys.path.insert(0, ".")
suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[1:])
result = unittest.TestResult()
suite.run(result)
def ids(items):
    return sorted(t.id() for t, _ in items)
print(json.dumps(dict(ran=result.testsRun, failed=ids(result.failures),
                      errors=ids(result.errors), skipped=ids(result.skipped))))
"""


def run(data, *suites):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in FILES:
            (root / name).write_bytes(data[name].encode())
        (root / "held_out.py").write_bytes(verified_checks((HERE / "held_out.py").read_bytes()))
        proc = subprocess.run([sys.executable, "-I", "-B", "-c", RUNNER, *suites],
                              cwd=root, capture_output=True, check=True, timeout=10)
        return json.loads(proc.stdout)


def variant(stage, tests):
    data = inputs(stage, "locations")
    data.update({"report.py": SIMPLE, "test_report.py": tests})
    return data


def measure(row):
    base = inputs(row["stage"], row["method"])
    changed = dict(base, **row["changes"])
    original = dict(changed, **{"test_report.py": base["test_report.py"]})
    return {"original": run(original, "test_report"),
            "worker": run(changed, "test_report"),
            "withheld": run(changed, "held_out"),
            "simple_attached": run(variant("attached", changed["test_report.py"]), "test_report"),
            "simple_migrated": run(variant("migrated", changed["test_report.py"]), "test_report")}


def main():
    rows = patches()
    if sys.argv[1:] != ["--execute-reviewed"]:
        print("Validated saved inputs and outputs. Use --execute-reviewed to run the local patches.")
        return
    for row in rows:
        result = measure(row)
        if result != row["checks"]:
            raise ValueError("Result drift for " + row["run"])
        print(row["run"], result)


if __name__ == "__main__":
    main()
