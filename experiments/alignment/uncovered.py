"""Crank 33. Show what remains after a single simulated opening decision."""
import argparse
from difflib import SequenceMatcher, unified_diff
import json
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path

from opening_challenge import HISTORIES, LOCATION, SHARED, check_stop
from opening_rehearsal import (
    PASSAGES, REPLAY, checkpoint, copy_at_pause, original_check,
    preview, replace_once, run, simulate, states,
)

# Case names and expected findings are never supplied to the text comparison.
EDITS = {k: (old, new) for k, old, new in SHARED if k != "tracked"}
CASES = {"clean": (), **{key: (key,) for key in EDITS}, "mixed": ("style", "qualification")}


def apply_edits(base, names):
    for name in names:
        base = replace_once(base, *EDITS[name])
    return base


def review_text(expected, current):
    """Both alternatives start with the exact expected result of the scoped edit."""
    if current == expected:
        return "", ""
    change = unified_diff(expected.splitlines(True), current.splitlines(True),
                          "a/README.md", "b/README.md", n=3)
    return "".join(change), current


def cost(expected, current):
    """Count what is displayed and how much source text was already in the reference."""
    change, whole = review_text(expected, current)
    old, new = expected.splitlines(True), whole.splitlines(True)
    matches = SequenceMatcher(None, old, new, autojunk=False).get_matching_blocks()
    same = sum(len("".join(new[j:j+n]).encode()) for _, j, n in matches)
    prior = sum(len(line[1:].encode()) for line in change.splitlines(True)[2:]
                if line.startswith((" ", "-")))
    return len(change.encode()), prior, len(whole.encode()), same


def check_delivery(expected, current, change):
    """Can the text actually displayed reconstruct every byte, including deletions?"""
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "README.md"
        path.write_bytes(expected.encode())
        if change:
            subprocess.run(["git", "apply", "--no-index", "-"], input=change.encode(),
                           cwd=tmp, check=True)
        assert path.read_bytes() == current.encode()


def check_catalog(root, prior, history):
    assert original_check(root) == history
    report = json.loads(run(root, REPLAY))
    assert report == prior
    assert [k for k, v in states(report).items() if v == "propose"] == list(PASSAGES)
    assert states(report)["opening"] == "present"
    assert (root / "NEXT.md").read_text(encoding="utf-8") in checkpoint(root)


def trial():
    with copy_at_pause() as old, copy_at_pause() as root:
        old_path, path = old / "README.md", root / "README.md"
        # Derive the expected document from the older input before seeing any other edits.
        expected = preview(old_path.read_text(encoding="utf-8"))
        simulate(root)
        assert path.read_bytes() == expected.encode()
        history = original_check(root)
        baseline = json.loads(run(root, REPLAY))
        total = [0] * 4
        print("case, displayed diff, prior lines, displayed full, identical lines, hunks")
        for name, changes in CASES.items():
            current = apply_edits(expected, changes)
            for target in (old_path, path):
                target.write_bytes(current.encode())
            # Existing live checks see an unfamiliar opening even for the clean control.
            old_report = json.loads(run(old, REPLAY))
            assert states(old_report) == dict(states(baseline), opening="locate")
            assert old_report["passages"][1:] == baseline["passages"][1:]
            check_stop(old, LOCATION + HISTORIES)
            check_catalog(root, baseline, history)
            diff, whole = review_text(expected, current)
            assert bool(diff) == bool(whole) == bool(changes)
            check_delivery(expected, current, diff)
            assert not changes or whole == current
            numbers = cost(expected, current)
            total = [x + y for x, y in zip(total, numbers)]
            print(name, *numbers, diff.count("\n@@ "), flush=True)
            if changes:
                assert diff.count("\n@@ ") == 1
        print("total", *total)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", choices=CASES)
    parser.add_argument("--full", action="store_true", help="show the whole changed document")
    args = parser.parse_args()
    if args.show:
        with copy_at_pause() as root:
            simulate(root)
            base = (root / "README.md").read_text(encoding="utf-8")
            result = review_text(base, apply_edits(base, CASES[args.show]))
            print(result[int(args.full)], end="")
    elif args.full:
        parser.error("--full needs --show")
    else:
        trial()
