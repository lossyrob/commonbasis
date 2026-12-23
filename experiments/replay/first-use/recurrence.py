"""Summarize checkout trials. --rerun executes historical tests in temporary copies."""
import argparse
import json
import os
from pathlib import Path
import re
from statistics import median
import subprocess
import sys
import tempfile
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LAST = "8804bad7db239c9970c07f005c8f6f884303c5ad"


def records():
    return [json.loads(line) for line in
            (HERE / "recurrence.jsonl").read_text(encoding="utf-8").splitlines()]


def summary(rows):
    controls = [r for r in rows if r["name"].startswith("main-")]
    rows = [r for r in rows if r not in controls]
    for name, group in (
        ("ordinary", [r for r in rows if not r["crlf"]]),
        ("fresh", [r for r in rows if r["crlf"] and not r["old"]]),
        ("updated", [r for r in rows if r["old"]]),
        ("main controls", controls),
    ):
        print(name, len(group), "failures", sum(r["code"] != 0 for r in group),
              "median seconds", round(median(r["setup"] + r["check"] for r in group), 2))
        for key in ("attrs", "replay", "byte_checks", "stale"):
            selected = [r for r in group if (r["stale"] if key == "stale" else r["flags"][key])]
            print("  ", key, "would run", len(selected), "caught",
                  sum(r["code"] != 0 for r in selected), "missed",
                  [r["name"] for r in group if r["code"] and r not in selected])


def failure_name(label):
    """Python 3.11+ repeats the test method inside the qualified name."""
    return re.sub(r"^(\w+) \(([\w.]+)\.\1\)", r"\1 (\2)", label, count=1)


def rerun(row, folder):
    # No inherited Git directory, hooks configuration or connection profiles.
    env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "SDKROOT", "TMPDIR")
           if k in os.environ}
    env.update(HOME=folder, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               PYTHONDONTWRITEBYTECODE="1")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=folder, env=env, text=True)

    old, end = row["old"], row["rev"]
    for revision in [end, row["base"]] + ([old] if old else []):
        if not re.fullmatch("[0-9a-f]{40}", revision):
            raise ValueError("expected a full source commit")
        git("-C", str(ROOT), "merge-base", "--is-ancestor", revision, LAST)
    start = monotonic()
    git("clone", "--local", "--quiet", "--no-checkout", str(ROOT), ".")
    git("remote", "remove", "origin")
    git("config", "core.autocrlf", "true" if row["crlf"] else "false")
    if old:
        git("checkout", "--quiet", "--detach", old)
    git("checkout", "--quiet", "--detach", end)
    if git("status", "--porcelain") or git("rev-parse", "HEAD").strip() != end:
        raise ValueError("expected a clean checkout at the pinned revision")

    base = row["base"]
    files = git("diff", "--name-only", base, end).splitlines()
    diff = git("diff", "-U0", base, end, "--", "experiments/replay/*.py")
    flags = {
        "attrs": any(f.endswith("gitattributes") for f in files),
        "replay": any(f.startswith("experiments/replay/") for f in files),
        "byte_checks": bool(re.search(
            r"^\+[^+].*(?:sha256|read_bytes|check_output|\.digest\(|\.hexdigest)", diff, re.M)),
    }
    lines = git("ls-files", "--eol", "experiments/replay/").splitlines()
    stale = sum("w/crlf" in line and "eol=lf" in line for line in lines)
    setup = monotonic() - start
    proc = subprocess.run([sys.executable, "-B", "loop.py"], cwd=folder, env=env,
                          capture_output=True, text=True, timeout=150)
    report = proc.stdout + "\n" + proc.stderr
    failures = [failure_name(line) for line in
                re.findall(r"^(?:FAIL|ERROR): (.*)$", report, re.M)]
    count = sum(map(int, re.findall(r"^Ran (\d+) tests?", report, re.M)))
    if not count or (proc.returncode and not failures):
        raise RuntimeError(report[-1200:])
    return dict(name=row["name"], rev=end, crlf=row["crlf"], old=old, base=base, flags=flags,
                stale=stale, code=proc.returncode, tests=count, failed=failures,
                setup=round(setup, 2), check=round(monotonic() - start - setup, 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rerun", action="store_true",
                        help="Run the historical Python checkpoints with macOS and Git")
    args = parser.parse_args()
    rows = records()
    if not args.rerun:
        summary(rows)
        return
    changed = []
    for expected in rows:
        with tempfile.TemporaryDirectory() as folder:
            actual = rerun(expected, folder)
        print(json.dumps(actual), flush=True)
        if any(actual[k] != expected[k] for k in expected if k not in ("setup", "check")):
            changed.append(expected["name"])
    if changed:
        raise SystemExit("Inspect differences in " + ", ".join(changed))


if __name__ == "__main__":
    main()
