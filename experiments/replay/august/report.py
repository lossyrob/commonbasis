"""Exercise the reporting commands against locally produced coverage shards.

Python 3.12 and coverage==7.6.1. Uses a fresh workspace per case. Neither
Jupyter code nor a CI action is executed. No network or service client.
"""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile


PROGRAM = """import sys
if sys.argv[1] == 'one':
    a = 1
elif sys.argv[1] == 'two':
    a = 2
else:
    b = 2
    c = 3
    d = 4
    e = 5
"""


def invoke(root, *args):
    return subprocess.run(
        [sys.executable, *args], cwd=root,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        env={"HOME": os.fspath(root), "PATH": os.environ["PATH"]},
        encoding="utf-8", timeout=15, check=False,
    )


def run(flag, branches):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "sample.py").write_text(PROGRAM, encoding="utf8")
        for i, branch in enumerate(branches):
            invoke(root, "-Im", "coverage", "run", "sample.py", branch).check_returncode()
            (root / ".coverage").rename(root / f".coverage.-830-{51+i}")
        # Run a local reproduction of the four commands as one bash step.
        # Python isolated mode keeps the source tree off the import path.
        script = """
set -eux
python FLAGS coverage combine || true
python FLAGS coverage html --skip-covered --skip-empty
python FLAGS coverage report | sed 's/^/    /' >> "$GITHUB_STEP_SUMMARY"
python FLAGS coverage report --fail-under=78
""".replace("FLAGS", flag).replace("python ", shlex.quote(sys.executable) + " ")
        summary = root / "summary.txt"
        p = subprocess.run(
            ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script],
            cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, encoding="utf-8", timeout=20,
            env={"HOME": str(root), "PATH": os.environ["PATH"],
                 "GITHUB_STEP_SUMMARY": str(summary)},
        )
        text = summary.read_text(encoding="utf-8") if summary.is_file() else ""
        return {
            "flag": flag,
            "branches": branches,
            "shell_exit": p.returncode,
            "summary_total": next((line.split()[-1] for line in text.splitlines()
                                   if line.strip().startswith("TOTAL")), None),
            "no_data": "No data to report" in p.stdout + p.stderr + text,
            "final_command_reached": "report --fail-under=" in p.stderr,
            "exceptions": [x for x in p.stderr.splitlines()
                           if x.startswith("SystemExit:")],
        }


if __name__ == "__main__":
    import coverage
    assert sys.version_info[:2] == (3, 12)
    assert coverage.__version__ == "7.6.1"
    print(json.dumps([run(flag, n) for flag in ("-Iim", "-Im")
                      for n in ([], ["one"], ["one", "two"], ["one", "three"])], indent=2))
