"""Run the Crank 15 handoff on disposable copies. No review or queue writes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import commitment as c
from impact import print_report
from passages import vary


HISTORY, LIVE = c.CLAIMS
BASE = "7abd1cd4e16ab384456a3934e91597ca7ed4dc95"
FILES = ("README.md", c.ACCOUNT, c.CATALOG / "check.py", c.CATALOG / "catalog.json",
         c.ARRIVALS, c.ALIGNMENT / "impact.py", c.ALIGNMENT / "claims.json")
# Edits accumulate. "restore" always refers to the starting contents.
STEPS = [
    ("append", "A spelling change in an unrelated project note."),
    ("missing", "The cited account file disappears from this checkout."),
    ("repeat", "A second notice of that same loss. No files changed."),
    ("stale", "Only the older inventory at s0 remains in arrivals."),
    ("account", "The exact original account file returns."),
    ("pair-disputed", "Replace arrivals with the matching audit and a same-snapshot observation of 'not approved'."),
    ("audit", "Restore the starting arrivals."),
    ("withdrawn", "The account adds a withdrawal above the otherwise unchanged 'What happened' section."),
    ("account", "Restore the starting account. No explanation accompanies the reversion."),
    ("unrelated", "Independent control from the starting checkout. Only the account heading 'Proposed first trial' is renamed 'Proposed handoff trial'."),
]
# Expected evidence work before the next update. The last edit is known harmless
# to the author. Charge inspection separately from a mistaken clearance.
EXPECTED = [
    {}, {HISTORY: "start"}, {HISTORY: "continue"},
    {HISTORY: "continue", LIVE: "start"}, {HISTORY: "retire", LIVE: "continue"},
    {LIVE: "revise"}, {LIVE: "retire"}, {HISTORY: "start"}, {HISTORY: "revise"},
    {HISTORY: "start"},
]


def prepare(root):
    c.snapshot(root, BASE, *[Path(f).as_posix() for f in FILES])
    shutil.copyfile(c.ROOT / c.NOTE, root / c.NOTE)


def sequence(root, baseline):
    initial = c.assess(root, baseline)
    previous = initial
    account = (root / c.ACCOUNT).read_bytes()
    audit = (root / c.ARRIVALS).read_bytes()
    for step, description in STEPS:
        if step == "unrelated":
            previous = initial
        if step == "append":
            (root / "unrelated.md").write_text("Spelling corrected.\n", encoding="utf-8")
        elif step == "account":
            (root / c.ACCOUNT).write_bytes(account)
        elif step == "audit":
            (root / c.ARRIVALS).write_bytes(audit)
        elif step == "pair-disputed":
            (root / c.ARRIVALS).write_bytes(audit)
            vary(root, step)
        elif step in ("missing", "stale", "withdrawn", "unrelated"):
            vary(root, step)
        elif step != "repeat":
            raise ValueError(step)
        # Carry only the serialized handoff across each boundary.
        current = c.assess(root, baseline, json.loads(json.dumps(previous)))
        yield description, previous, current
        previous = current


def handoff(root, baseline):
    for n, (description, before, after) in enumerate(sequence(root, baseline), 1):
        print_report(f"{n}. {description}")
        print_report(c.describe(before, after))


class CommitmentTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        # Changes to the real inputs should create work in the separate view,
        # not make the repository's normal checkpoint enforce this proposal.
        if not shutil.which("git") or not (c.ROOT / ".git").exists():
            self.skipTest("Historical sequence needs Git history")
        if subprocess.run(["git", "cat-file", "-e", BASE], cwd=c.ROOT, capture_output=True).returncode:
            self.skipTest("Pinned history unavailable")
        prepare(self.root)
        self.baseline = (c.read(self.root / c.ACCOUNT), c.EXPECTED)

    def test_lost_support_recovery_repeats_and_changed_remedy(self):
        if subprocess.run(["git", "cat-file", "-e", c.ORIGINAL], cwd=c.ROOT, capture_output=True).returncode:
            self.skipTest("Original experiment unavailable")
        baseline = c.original()
        self.assertEqual(baseline[1], c.EXPECTED)
        with patch.object(c, "run", wraps=c.run) as calls:
            rows = list(sequence(self.root, baseline))
        self.assertEqual(calls.call_count, 4)  # Starting run and changes 4, 6 and 7.
        self.assertEqual(len(rows), len(EXPECTED))
        self.assertEqual(c.outstanding(rows[0][1]), {})
        for i, (_, before, after) in enumerate(rows):
            with self.subTest(step=i + 1):
                self.assertEqual(c.changes(before, after), EXPECTED[i])
        self.assertEqual(rows[2][1], rows[2][2])
        self.assertEqual(rows[6][2], rows[0][1])
        self.assertEqual(rows[5][2]["claims"][LIVE]["pair"][1], "conflict")
        self.assertEqual(rows[8][2]["claims"][HISTORY]["unreviewed"],
                         [rows[7][2]["claims"][HISTORY]["digest"]])

    def test_missing_history_leaves_demo_available(self):
        self.assertEqual(set(c.outstanding(c.assess(self.root, None))), {HISTORY})

    def test_failed_live_check_cannot_reuse_last_result(self):
        old = c.assess(self.root, self.baseline)
        (self.root / c.ARRIVALS).unlink()
        self.assertEqual(set(c.outstanding(c.assess(self.root, self.baseline, old))), {LIVE})

    def test_recompute_verdict_and_recheck_changed_inputs(self):
        old = c.assess(self.root, self.baseline)
        old["claims"][LIVE]["work"] = "An old instruction"
        with patch.object(c, "run", wraps=c.run) as calls:
            self.assertFalse(c.outstanding(c.assess(self.root, self.baseline, old)))
            calls.assert_not_called()
            c.assess(self.root, self.baseline, old, refresh=True)
            self.assertEqual(calls.call_count, 1)
            impl = self.root / c.ALIGNMENT / "impact.py"
            impl.write_text(c.read(impl) + "\n", encoding="utf-8")
            c.assess(self.root, self.baseline, old)
            self.assertEqual(calls.call_count, 2)

    def test_removed_anchor_does_not_erase_evidence(self):
        path = self.root / "README.md"
        path.write_text(c.read(path).replace("Our checker keeps", "This checker keeps"), encoding="utf-8")
        state = c.assess(self.root, self.baseline)
        self.assertEqual(set(c.outstanding(state)), {HISTORY + "/location"})

    def test_changed_goal_cannot_silently_inherit_plan(self):
        old = c.assess(self.root, self.baseline)
        (self.root / c.NOTE).write_text("new intention", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "note changed"):
            c.assess(self.root, self.baseline, old)


if __name__ == "__main__":
    if sys.argv[1:] == ["--notices"]:
        for n, (_, description) in enumerate(STEPS, 1):
            print_report(f"{n}. {description}")
    elif sys.argv[1:] == ["--timeline"]:
        with tempfile.TemporaryDirectory() as tmp:
            prepare(Path(tmp))
            handoff(Path(tmp), c.original())
    else:
        unittest.main()
