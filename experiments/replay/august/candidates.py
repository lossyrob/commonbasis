"""Optional reproduction of the independent report-step checks.

Use Bash and a disposable CPython 3.12 environment with coverage 7.6.1.
Pass the unpacked, pinned maintainer-tools directory. Only the four
digest-checked synthetic candidates' report blocks run. No service calls.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap

from coverage import CoverageData, __version__


HERE = Path(__file__).resolve().parent
ACTION = ".github/actions/report-coverage/action.yml"
DIGESTS = {
    "cedar": "50911d2cc2dfa05b00e5b12dfee12946625eac991fe35758b09196ff1800cca6",
    "elm": "4a4d7d805c77c9a93669a3f91488d2d48652c14c1190bdb5971b7b7c200c48f8",
    "reed": "91dfb8bd0e6cbe14add4a596f5eeb4d87dea2b85240e51639d52974fd831d424",
    "spruce": "4a952bc8bd76c04226826c7dcfb1d7d210cd51d41a17ed53ac3dd98f8a6cbb01"
}
SAMPLE = """import sys
if sys.argv[1] in ('left','both'):
    x = 1
if sys.argv[1] in ('right','both'):
    y = 2
if sys.argv[1] == 'both':
    z = 3
    z += 1
    z += 2
    z += 3
"""


def apply(before, change):
    """Apply the recorded zero-context hunks in reverse source order."""
    if hashlib.sha256(before).hexdigest() != change["before"]:
        raise ValueError("Wrong source")
    rows = before.decode().splitlines(keepends=True)
    hunks = []
    for line in change["diff"][2:]:
        if line.startswith("@@"):
            old, size = re.match(r"@@ -(\d+)(?:,(\d+))? ", line).groups()
            start = int(old) if size == "0" else int(old) - 1
            hunks.append((start, [], []))
        elif line[0] in "+-":
            hunks[-1][1 if line.startswith("-") else 2].append(line[1:])
        else:
            raise ValueError("Expected zero context")
    for start, removed, added in reversed(hunks):
        if rows[start:start + len(removed)] != removed:
            raise ValueError("Source mismatch")
        rows[start:start + len(removed)] = added
    result = "".join(rows).encode()
    if hashlib.sha256(result).hexdigest() != change["after"]:
        raise ValueError("Patch mismatch")
    return result


def run_case(name, step, case, choices, root):
    sample = root / "sample.py"
    sample.write_text(SAMPLE, encoding="utf-8")
    temp = root / "runner"
    dest = temp / {
        "elm": "coverage-data", "cedar": "merged-coverage",
        "reed": "coverage-report-shards", "spruce": "merged-coverage-12-1",
    }[name]
    dest.mkdir(parents=True)
    summary = root / "summary.txt"
    env = dict(HOME=str(root), TMPDIR=str(temp),
               PATH=str(Path(sys.executable).parent) + ":/usr/bin:/bin",
               RUNNER_TEMP=str(temp), MERGED_COVERAGE=str(dest),
               COVERAGE_SHARDS=str(dest), GITHUB_STEP_SUMMARY=str(summary),
               EXPECTED_SHARDS="2", FAIL_UNDER="78")

    def command(*args):
        return subprocess.run(args, env=env, cwd=root, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=15)

    def lines():
        data = CoverageData(basename=str(root / ".coverage"))
        data.read()
        return set(data.lines(str(sample)) or [])

    members = []
    for i, choice in enumerate(choices):
        command(sys.executable, "-Im", "coverage", "run", "sample.py", choice).check_returncode()
        members.append(lines())
        target = dest / {
            "reed": f"shard.r{i}.1", "spruce": f"coverage-data-{i}/coverage-shard.base",
        }.get(name, f".coverage.-70-{i}")
        target.parent.mkdir(exist_ok=True)
        (root / ".coverage").rename(target)
    p = command("/bin/bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", step)
    text = summary.read_text(encoding="utf-8") if summary.exists() else ""
    row = dict(name=name, case=case, exit=p.returncode,
               exceptions=[s for s in p.stderr.splitlines() if s.startswith("SystemExit")],
               total=[s for s in text.splitlines() if s.strip().startswith("TOTAL")])
    if choices:
        if not all(members) or members[0] == members[1] or lines() != set.union(*members):
            raise ValueError("Expected the union of two distinct nonempty inputs")
        direct = command(sys.executable, "-Im", "coverage", "report", "--fail-under=78")
        row.update(union_size=len(set.union(*members)), direct_recheck=direct.returncode)
    return row


def check(base):
    if sys.version_info[:2] != (3, 12) or __version__ != "7.6.1":
        raise ValueError("This replay uses CPython 3.12 and coverage==7.6.1")
    owners = json.loads((HERE / "observations.json").read_bytes())["owners"]
    for name, digest in DIGESTS.items():
        blob = apply((base / ACTION).read_bytes(), owners[name]["patch"][ACTION])
        if hashlib.sha256(blob).hexdigest() != digest:
            raise ValueError("Unreviewed report action")
        block = blob.decode().split("      run: |\n")[1].split("\n    - name: Upload HTML")[0]
        step = textwrap.dedent(block).replace("$" + "{{inputs.fail_under}}", "78")
        for label, paths in [("low", ["left", "right"]), ("high", ["right", "both"]), ("empty", [])]:
            with tempfile.TemporaryDirectory() as tmp:
                yield run_case(name, step, label, paths, Path(tmp).resolve())


if __name__ == "__main__":
    results = list(check(Path(sys.argv[1])))
    if results != json.loads((HERE / "checks.json").read_bytes()):
        raise SystemExit("Report-step evidence differs")
    print(f"{len(results)} report checks match")
