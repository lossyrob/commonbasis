"""Check reader inputs, keeping human scoring separate."""
from collections import Counter
import hashlib
from pathlib import Path
import subprocess
import sys
import unittest

import successor
from view import load


class SuccessorTests(unittest.TestCase):
    def test_reconstruct_opened_pages(self):
        trials = load(Path(__file__).with_name("successor-runs.jsonl"))
        self.assertEqual(Counter((r["case"], r["opened"][0]) for r in trials),
                         Counter((c, method) for c in successor.CASES for method in ("ticket", "both")))
        for row in trials:
            with self.subTest(case=row["case"], opened=row["opened"]):
                self.assertIn(row["opened"], [["ticket"], ["ticket", "records"], ["both"]])
                ticket, records = successor.pages(row["case"])
                parts = {"ticket": ticket, "records": records, "both": ticket + records}
                content = "".join(parts[key] for key in row["opened"]).encode("utf-8")
                self.assertEqual(len(content), row["bytes"])
                self.assertEqual(hashlib.sha256(content).hexdigest(), row["sha256"])
                self.assertTrue(row["action"].strip())

    def test_only_the_relevant_input_changes(self):
        ticket, records = successor.pages("A")
        self.assertIn("s8 (editor)", records)
        self.assertNotIn("s4 (editor)", records)
        for case in "BE":
            same, changed = successor.pages(case)
            self.assertEqual(ticket, same)
            self.assertEqual(records.splitlines(), changed.splitlines()[:-1])
        for case in "CDF":
            changed, same = successor.pages(case)
            self.assertNotEqual(ticket, changed)
            self.assertEqual(records, same)
        self.assertNotIn("Elm Road", successor.pages("D")[0])
        self.assertIn("Elm Road", successor.pages("F")[0])

    def test_documented_commands_keep_the_same_bytes(self):
        def read(part):
            return subprocess.check_output([sys.executable, "-B", successor.__file__, "A", part])
        self.assertEqual(read("ticket") + read("records"), read("both"))
        self.assertEqual(read("both"), "".join(successor.pages("A")).encode("utf-8"))
