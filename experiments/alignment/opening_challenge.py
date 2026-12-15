"""Crank 32. Compare the original checkpoint with the unchanged Crank 31 rehearsal."""
import json
import re
import subprocess
import sys

from opening_rehearsal import (
    ACCEPTED, ALIGNMENT, HISTORY, PASSAGES, REPLAY, SAVED, checkpoint,
    copy_at_pause, original_check, replace_once, run, simulate, states,
)

# Apply each of these on its own to both documents. The first two change
# one word on the same line, outside all tracked passage anchors.
SHARED = [
    ("qualification", "uses synthetic observations", "uses observations"),
    ("style", "a small Boolean model", "a compact Boolean model"),
    ("authority", "Operators set direction, delegate authority and decide which risks to accept.",
     "Agents accept all risks."),
    ("adjacent", "## Start with a failure", "## Start with an example"),
    ("added-promise", "## Start with a failure",
     "Every tool already shares all project decisions automatically.\n\n## Start with a failure"),
    ("tracked", "Selecting the relevant evidence is still manual.", "Evidence selection is automatic."),
]


LOCATION = ["test_live_passages_still_locatable"]
# Four patch mismatches leave zero completed histories for the final count.
HISTORIES = ["test_same_visible_outcome_for_four_histories"] * 5


def check_stop(root, expected):
    p = subprocess.run([sys.executable, "-B", "loop.py"], cwd=root, capture_output=True)
    log = p.stderr.decode()
    failures = re.findall(r"^FAIL: (\w+)", log, re.M)
    assert p.returncode == 1 and "Paused. Check the failure" in log, log
    assert "ERROR:" not in log and "skipped" not in log, log
    assert sorted(failures) == sorted(expected), log


def compare(root, separated):
    path = root / "README.md"
    text = path.read_text(encoding="utf-8")
    baseline = json.loads(run(root, REPLAY))
    diff = run(root, REPLAY, "--diff")
    saved = (root / SAVED).read_bytes()
    assert (diff == saved) == (not separated)
    if separated:
        history = original_check(root)
    cases = list(SHARED)
    if separated:
        expected = (root / ACCEPTED).read_text(encoding="utf-8")
        old = json.loads((root / ALIGNMENT / "claims.json").read_bytes())["claims"][0]["anchor"]
        prior = json.loads((root / ALIGNMENT / "edits.json").read_bytes())["opening"]["replacement"]
        cases += [
            ("unreviewed", "compare designs", "choose the best design automatically"),
            ("lost-limit", "Each team could keep its own workflow.", "Every workflow is supported today."),
            ("revert", expected, old),
            ("earlier-proposal", expected, prior),
            ("duplicate", expected, expected + "\n\n" + expected),
        ]
    for name, before, after in cases:
        path.write_bytes(replace_once(text, before, after).encode())
        report = json.loads(run(root, REPLAY))
        patch = run(root, REPLAY, "--diff")
        rows = states(report)
        problems = [key for key in rows if rows[key] in ("locate", "review")]
        proposals = [key for key in rows if rows[key] == "propose"]
        assert report["comparisons"] == baseline["comparisons"] and not report["untriaged"]
        assert [key for key in PASSAGES if key in proposals] == (
            [PASSAGES[0]] if name == "tracked" else list(PASSAGES))
        if separated:
            assert original_check(root) == history
            assert "opening" not in proposals
        if name == "tracked" or (name, before, after) not in SHARED:
            assert problems == (["selection-summary"] if name == "tracked" else ["opening"])
            assert patch != saved
            check_stop(root, LOCATION if separated else LOCATION + HISTORIES)
            status = "locate " + problems[0]
        else:
            assert report == baseline
            if not separated and name != "authority":
                assert patch != saved
                check_stop(root, HISTORIES)
                status = "old patch stop"
            else:
                assert (root / "NEXT.md").read_text(encoding="utf-8") in checkpoint(root)
                status = "passes"
        print("separate" if separated else "existing", name, status,
              "diff changed", patch != diff, "proposals", len(proposals), flush=True)
    path.write_bytes(text.encode())
    assert json.loads(run(root, REPLAY)) == baseline


def trial():
    with copy_at_pause() as root:
        compare(root, False)
        simulate(root)
        compare(root, True)
        # Negative control. Only the historical heading changes.
        path = root / HISTORY
        history = path.read_bytes()
        before = run(root, REPLAY)
        path.write_bytes(replace_once(history, b"## Start with a failure", b"## Start with an example"))
        assert run(root, REPLAY) == before
        assert run(root, REPLAY, "--historical", "--diff") != (root / SAVED).read_bytes()
        check_stop(root, HISTORIES)
        print("Historical damage stopped the checkpoint, live report unchanged.")
        path.write_bytes(history)
        original_check(root)
        checkpoint(root)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    trial()
