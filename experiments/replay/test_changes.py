"""Replay updates without importing later versions or turning silence into a decision."""
import hashlib
import json
import subprocess
import sys
import unittest

from arrivals import CUTS, HISTORY, QUESTION, readings
from changes import changes
from view import GUIDE, load


def at(minute):
    return f"2026-01-12T09:{minute:02}:00Z"


class Changes(unittest.TestCase):
    def test_documented_commands(self):
        command = [sys.executable, "-B", str(GUIDE.with_name("changes.py"))]
        issue = json.loads(subprocess.check_output(command + [
            "reconstruct", "2026-12-15T14:21:32Z", "2026-12-15T14:21:45Z",
            "--history", str(HISTORY)]))
        self.assertEqual([r["id"] for r in issue["added"]], ["pr-20-1", "reference-20"])
        guide = json.loads(subprocess.check_output(command + ["historical", at(45), at(51)]))
        self.assertEqual(guide["absent_assertions"], ["a2", "a3", "a4"])
        notes = json.loads(subprocess.check_output(command + [
            "annotated", at(22), at(22), "--notes-start", at(26), "--notes-end", at(45)]))
        self.assertEqual([r["id"] for r in notes["added"]], ["a4"])
        backwards = subprocess.run(command + ["historical", at(51), at(45)], capture_output=True)
        self.assertEqual((backwards.returncode, backwards.stdout), (2, b""))

    def test_receipts_match_every_delivery(self):
        log = load(HISTORY.with_name("arrival-runs.jsonl"))
        samples = [(name, i, page) for name in ("full", "changes", "question")
                   for i, (page, _) in enumerate(readings(name), 1)]
        self.assertEqual(len(log), len(samples))
        for receipt, (name, stage, page) in zip(log, samples):
            self.assertEqual((receipt["method"], receipt["stage"]), (name, stage))
            self.assertEqual(receipt["bytes"], len(page.encode()))
            self.assertEqual(receipt["sha256"], hashlib.sha256(page.encode()).hexdigest())
            self.assertTrue(receipt["answer"].strip())

    def test_rebuild_each_cut_from_previous_and_changes(self):
        original = list(readings("full"))
        for method in ("changes", "question"):
            known = {}
            pages = list(readings(method))
            self.assertEqual(len(pages), len(CUTS))
            for i, (first, full) in enumerate(pages):
                self.assertEqual(full, original[i][0])
                diff = json.loads(first)
                if i == 0:
                    self.assertEqual(first, full)
                    known = {r["id"]: r for r in diff["records"]}
                    continue
                self.assertEqual(diff.get("question"), QUESTION if method == "question" else None)
                for edit in diff["replaced"]:
                    new = edit["current"]
                    self.assertEqual(known.pop(edit["previous"])["ref"], new["ref"])
                    known[new["id"]] = new
                for row in diff["added"]:
                    self.assertNotIn(row["id"], known)
                    known[row["id"]] = row
                self.assertEqual(known, {r["id"]: r for r in json.loads(full)["records"]})

    def test_new_pr_without_a_mention_in_the_issue(self):
        rows = load(HISTORY)
        start, end = ("2026-12-15T14:21:" + t + "Z" for t in ("32", "45"))
        diff = changes(rows, "reconstruct", start, end)
        self.assertEqual([r["id"] for r in diff["added"]], ["pr-20-1", "reference-20"])
        self.assertFalse(diff["replaced"])
        early = [r for r in rows if r["available_at"] <= end]
        self.assertEqual(diff, changes(early[::-1], "reconstruct", start, end))
        self.assertEqual(changes(rows, "historical", start, end)["added"], [])

    def test_lost_basis_and_unrecoverable_replacement(self):
        rows = load(GUIDE)
        diff = changes(rows, "historical", at(45), at(51))
        self.assertEqual(diff["absent_assertions"], ["a2", "a3", "a4"])
        self.assertEqual(diff["replaced"][0]["previous"], "s4")
        self.assertEqual(diff["replaced"][0]["current"]["id"], "s8")
        latest = next(r for r in rows if r["id"] == "s8")
        del latest["text"]
        latest["gap"] = "Edit unavailable"
        diff = changes(rows, "historical", at(45), at(51))
        self.assertEqual(diff["replaced"][0]["current"]["gap"], "Edit unavailable")
        self.assertNotIn("text", diff["replaced"][0]["current"])

    def test_only_the_interpretation_clock_moves(self):
        rows = load(GUIDE)
        result = changes(rows, "annotated", at(22), at(22), notes_start=at(26), notes_end=at(45))
        self.assertEqual([r["id"] for r in result["added"]], ["a4"])
        self.assertNotIn("s5", json.dumps(result))
        self.assertEqual(result["notes_end"], at(45))
        self.assertFalse(result["replaced"])
        for mode, start, end, args in [
                ("historical", 22, 21, {}), ("annotated", 22, 22, {}),
                ("annotated", 22, 22, dict(notes_start=at(26), notes_end=at(25))),
                ("historical", 22, 22, dict(notes_end=at(25)))]:
            with self.assertRaises(ValueError):
                changes(rows, mode, at(start), at(end), **args)
