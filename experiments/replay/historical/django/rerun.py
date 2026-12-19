"""Reconstruct the archived changes in temporary trees. Read README first.

For an opt-in historical execution only. Offline repository checks do not
import this module or run any of the historical or contributed code.
"""
import csv
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from judge import apply, grade
from keep import archive
from measure import command


def read(filename):
    return json.loads(Path(filename).read_text(encoding="utf-8"))


def signature(lines):
    """Check counts, failure identity and outcome, not timing or traceback paths."""
    rows = [re.sub(r" in [0-9.]+s$", "", s) for s in lines if s.startswith(
        ("Ran ", "FAIL:", "FAILED (", "ERROR:", "OK", "python=None", "coalesce value")
    )]
    if not any(s.startswith("Ran ") for s in rows):
        raise RuntimeError("No test count")
    return rows


def compare(worker, stage, expected, lines):
    actual = signature(lines)
    if actual != signature(expected):
        raise RuntimeError((worker, stage, expected, actual))


def check_addition(output, job, delivery, pins):
    worker = job["id"]
    row = read(Path("kept") / worker / "record.json")
    if row["origin"] != delivery["id"] or row["id"] != worker:
        raise ValueError("Wrong submission")
    stages = ("delivery", "parent", "change", "narrow", "repair")
    refs = (None, pins["before"], pins["change"], pins["change"], pins["repair"])
    with TemporaryDirectory(dir=".") as scratch:
        full = Path(scratch)
        archive(full, pins["before"])
        apply(full, delivery["files"])
        apply(full, row["files"])
        for stage, ref in zip(stages, refs):
            with TemporaryDirectory(dir=".") as temp:
                tree = Path(temp) if ref else full
                if ref:
                    archive(tree, ref)
                    for name in row["files"]:
                        if not name.startswith("tests/"):
                            raise ValueError("Expected test-only change")
                        (tree / name).write_bytes((full / name).read_bytes())
                if stage == "narrow":
                    file = "django/db/models/expressions.py"
                    diff = subprocess.check_output([
                        "git", "--git-dir=evidence.git", "diff",
                        pins["reported"], pins["repair"], "--", file,
                    ])
                    old = (tree / file).read_bytes()
                    subprocess.run(["git", "apply", "-"], input=diff, cwd=tree, check=True)
                    if old == (tree / file).read_bytes():
                        raise RuntimeError("Production change not applied")
                log = output / (worker + "-" + stage + ".log")
                command(tree, row["labels"], log)
                compare(worker, stage, row[stage], log.read_text().splitlines())


def main():
    output = Path("replay-output")
    output.mkdir()
    pins = read("pins.json")
    with Path("carry.tsv").open() as stream:
        pairs = list(csv.DictReader(stream, delimiter="\t"))
    for name in sorted({pair["from"] for pair in pairs}):
        original = read(Path("graded") / name / "result.json")
        actual = dict(original)
        grade(actual, output / name)
        for stage in ("delivery", "historical"):
            compare(name, stage, original[stage], actual[stage])
        for job in (pair for pair in pairs if pair["from"] == name):
            check_addition(output, job, original, pins)
    print("Checked delivery and historical suites and all maintenance observations.")


if __name__ == "__main__":
    main()
