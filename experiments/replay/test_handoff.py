"""Reconstruct dated tracker inputs. Keep benchmarks and later outcomes separate."""
import json
from pathlib import Path
import unittest

from independent import ids
from view import load, select


HANDOFF = Path(__file__).with_name("handoff.jsonl")


class Handoff(unittest.TestCase):
    def setUp(self):
        self.rows = load(HANDOFF)

    def read(self, time):
        at = "2026-12-15T14:" + time + "Z"
        projected = select(self.rows, "reconstruct", at)
        self.assertEqual(ids(self.rows, "reconstruct", at), sorted(r["id"] for r in projected))
        return {r["id"]: r for r in projected}

    def test_no_claim_to_historical_capture(self):
        self.assertEqual(len(self.rows), 13)
        self.assertEqual(select(self.rows, "historical", "2026-12-15T15:00:00Z"), [])

    def test_early_handoff(self):
        self.assertEqual(set(self.read("21:32")), {"issue-1"})
        self.assertEqual(set(self.read("21:33")), {"issue-1", "pr-20-1"})
        early = self.read("21:45")
        self.assertEqual(set(early), {"issue-1", "pr-20-1", "reference-20"})
        self.assertIn("No parallel implementation is pending", early["issue-1"]["text"])
        self.assertIn("First implementation for #19", early["pr-20-1"]["text"])
        self.assertNotIn("7738111451", json.dumps(early))

    def test_merge_precedes_status_edit(self):
        self.assertNotIn("merge-20", self.read("23:49"))
        for time in ("23:50", "24:00", "24:11"):
            records = self.read(time)
            self.assertIn("merge-20", records)
            self.assertIn("in review", records["status-1"]["text"])
            self.assertNotIn("status-2", records)
            self.assertNotIn("#21", json.dumps(records))
        later = self.read("24:12")
        self.assertNotIn("status-1", later)
        self.assertIn("merged", later["status-2"]["text"])
        self.assertIn("issue-1", later)

    def test_issue_comment_and_second_pr_advance_independently(self):
        before = self.read("27:57")
        self.assertIn("issue-2", before)
        self.assertNotIn("issue-1", before)
        self.assertNotIn("pr-21-1", before)
        early = self.read("27:59")
        self.assertTrue({"pr-21-1", "reference-21", "status-2"} <= early.keys())
        self.assertNotIn("Independent review found", json.dumps(self.read("30:54")))
        revised = self.read("30:55")
        self.assertIn("Independent review found", revised["pr-21-2"]["text"])
        self.assertNotIn("pr-21-1", revised)
        self.assertNotIn("merge-21", revised)
        merged = self.read("31:38")
        self.assertIn("merge-21", merged)
        self.assertIn("ready for review", merged["status-3"]["text"])
        self.assertNotIn("843edfe", json.dumps(merged))
        self.assertIn("843edfe", self.read("32:10")["status-4"]["text"])
