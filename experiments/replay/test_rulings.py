"""Reconstruct what could reach a worker. Never infer understanding from an ID."""
from collections import Counter
import hashlib
from itertools import product
from pathlib import Path
import re
import subprocess
import sys
import unittest

import rulings
from view import load


class RulingTests(unittest.TestCase):
    def test_desk_and_register_can_vary_separately(self):
        for summary in rulings.SUMMARY:
            desk, register = rulings.pages("open", summary)
            for history in rulings.LOG:
                self.assertEqual(desk, rulings.pages(history, summary)[0])
            answered = rulings.pages("answered", summary)[1]
            self.assertEqual(1, answered.count(rulings.REPLY))
            self.assertEqual(answered.replace(rulings.REPLY, ""), register)
        for history in rulings.LOG:
            self.assertEqual(rulings.pages(history, "asked")[1], rulings.pages(history, "granted")[1])

    def test_recover_input_versions_and_reported_markers(self):
        trials = load(Path(__file__).with_name("ruling-runs.jsonl"))
        initial = product(("open", "answered", "partial"), rulings.SUMMARY, (1, 2))
        followup = product(("scheduled", "reminder"), rulings.SUMMARY, (1,))
        for rows, expected in [(trials[:12], initial), (trials[12:], followup)]:
            actual = [(r["history"], r["summary"], len(r["opened"])) for r in rows]
            self.assertEqual(Counter(actual), Counter(expected))
        for i, row in enumerate(trials, 1):
            with self.subTest(run=i):
                self.assertEqual(i, row["run"])
                self.assertIn(row["opened"], [[f"{i}a"], [f"{i}a", f"{i}b"]])
                desk, register = rulings.pages(row["history"], row["summary"])
                content = (desk + register).encode("utf-8")
                self.assertEqual(len(content), row["bytes"])
                self.assertEqual(hashlib.sha256(content).hexdigest(), row["sha256"])
                self.assertEqual(re.findall(r"\[(\w+)\]", register), row["markers"])
                self.assertNotIn("[", desk)
                self.assertTrue(row["response"].strip())

    def test_command_can_deliver_the_same_text_in_two_parts(self):
        def read(part):
            return subprocess.check_output([sys.executable, "-B", rulings.__file__, "partial", "asked", part])
        self.assertEqual(read("desk") + read("register"), read("together"))
        self.assertIn(b"unavailable", read("register"))
        self.assertNotIn(b"Complete record", read("register"))
