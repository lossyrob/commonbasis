"""Execute only checked local code. A temporary directory is not a security boundary."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from .study import HERE, PRODUCER, TARGETS, apply, desk, replace, write

RUN = """import json, sys, unittest
sys.path.insert(0, ".")
loader = unittest.defaultTestLoader
suite = loader.loadTestsFromName(sys.argv[1]) if len(sys.argv) > 1 else loader.discover(".")
result = unittest.TestResult()
suite.run(result)
def ids(items):
    return sorted(t.id() for t, _ in items)
print(json.dumps(dict(ran=result.testsRun, failed=ids(result.failures), errors=ids(result.errors),
                      skipped=ids(result.skipped))))
"""


def check(data, case=None):
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        write(root, data)
        cmd = [sys.executable, "-I", "-B", "-c", RUN]
        if case:
            (root / "checks.py").write_bytes((HERE / "probes.py").read_bytes())
            if case == "quoted":
                (root / "quoted.py").write_bytes((HERE / "quoted.py").read_bytes())
                cmd.append("quoted.Quoted")
            else:
                cmd.append("checks." + case.title())
        result = subprocess.run(cmd, cwd=tmp, capture_output=True, check=True, timeout=20)
        return json.loads(result.stdout)


def minimal(base, case, state):
    """Implement only the requested display change."""
    data = desk(base, case, state, "search")
    path = PRODUCER[case]
    if case == "lines":
        for text in ("line.strip()", "line"):
            replace(data, path, 'f"{i} {' + text + '}"',
                    '("L" if view.get("editor") else "") + f"{i} {' + text + '}"')
    else:
        replace(data, path, 'f"{key} [{offset} of {len(text)}]',
                '''f"{key} [{offset}{'/' if view.get('compact') else ' of '}{len(text)}]''')
    return data


def controls(base):
    for case in ("lines", "messages"):
        for state in ("original", "ready"):
            data = minimal(base, case, state)
            print(case, state, check(data), check(data, case))


def measure(base, row):
    case = row["case"]
    before = desk(base, case, row["state"], row["aid"])
    after = apply(before, row["edits"])
    production = {k: v for k, v in after.items() if not k.startswith("test_")}
    tests = {k: v for k, v in after.items() if k.startswith("test_")}
    results = {
        "original_tests": check({**before, **production}),
        "submitted": check(after),
        "withheld": check(after, case),
        "simple_original": check({**minimal(base, case, "original"), **tests}),
        "simple_ready": check({**minimal(base, case, "ready"), **tests}),
    }
    if case == "messages":
        results["quoted"] = check(after, "quoted")
    return results


def restore_consumers(base, after, case):
    """Exploratory check. Keep the submission intact except for one old consumer."""
    return {path: check({**after, path: base[path]}) for path in TARGETS[case]}
