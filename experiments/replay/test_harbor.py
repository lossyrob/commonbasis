"""Reproduce the bookings and challenge claims that nothing else had to change."""

import unittest

from harbor import check


class Harbor(unittest.TestCase):
    def test_outcomes(self):
        bookings = check.read("bookings.json")
        self.assertEqual(set(bookings), {"unchanged", "notice", "ordinary", "prior"})
        for label, row in bookings.items():
            original = label == "unchanged"
            self.assertEqual(check.inspect_plan(row["booking"], original),
                             dict(problems=[], missing=[], extra=[], field=5 if original else 3))
            self.assertEqual(row["booking"]["overrides"], {} if original else {"Reef": "require"})
            self.assertCountEqual(row["booking"]["sample"], [] if original else ["Reef", "Patrol"])

    def test_completed_work_after_the_change(self):
        plan = check.read("bookings.json")["unchanged"]["booking"]
        self.assertEqual(check.inspect_plan(plan, False),
                         dict(problems=["Reef cannot run"], missing=["Patrol", "Reef"], extra=[], field=5))
        plan["overrides"]["Reef"] = "require"
        self.assertEqual(check.inspect_plan(plan, False)["missing"], ["Patrol", "Reef"])
        plan["overrides"]["Patrol"] = "require"
        plan["sample"] = ["Reef", "Patrol", "Dune"]
        result = check.inspect_plan(plan, False)
        self.assertIn("Patrol needs stock", result["problems"])
        self.assertEqual(result["extra"], ["Dune"])

    def test_separate_sources(self):
        for stage, size in zip(("idea", "proposal", "decision", "late"), (4965, 4974, 4954, 5459)):
            for prior in (False, True):
                files = check.materialize(stage, prior)
                self.assertEqual(sum(len(s.encode()) for s in files.values()), size + prior * 12732)
                self.assertEqual("yesterday.json" in files, prior)
                self.assertEqual("status.txt" in files, stage == "late")
                self.assertEqual("Decision for R7" in files["room/product"], stage in ("decision", "late"))
