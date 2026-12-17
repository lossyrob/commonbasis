"""Offline regression checks. Worker submissions remain data during discovery."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from coverage_cases import study
from coverage_cases.sol import check_work, compare, exercise
from kafka.audit_behavior import replay
from kafka.source_reader import run


class SolComparison(unittest.TestCase):
    def test_same_inputs_and_mixed_scoring(self):
        old, new = compare.prior_workers(), compare.workers()
        votes = compare.ballots(old, new)
        self.assertEqual(len(votes), 96)
        self.assertEqual(sum(a != b for a, b in votes.values()), 9)
        self.assertEqual(sum(compare.primary(a) != compare.primary(b)
                             for a, b in votes.values()), 8)
        self.assertEqual(list(compare.tally(old, new, votes)), [
            ("prior", "search", [[6, 7], [7, 8]], 69, 237076),
            ("prior", "note", [[8, 8], [8, 8]], 60, 229497),
            ("prior", "names", [[6, 7], [7, 8]], 70, 245462),
            ("sol", "search", [[4, 5], [6, 7]], 72, 179449),
            ("sol", "note", [[8, 8], [8, 8]], 51, 139239),
            ("sol", "names", [[4, 5], [6, 7]], 66, 183228),
        ])
        self.assertEqual(sum(bool(r.get("session_note")) for r in new.values()), 10)
        for row in new.values():
            self.assertEqual((row["model"], row["effort"]), ("gpt-6.2-sol", "medium"))
            self.assertLessEqual(len(row["trace"]), 10)
            self.assertLessEqual(sum(t["bytes"] for t in row["trace"]), 48000)
            for answer in row["answers"]:
                self.assertLessEqual(len(answer["text"].split()), 180)
        with self.assertRaisesRegex(ValueError, "effort"):
            compare.check_role(dict(row, effort="high"), "reader")

    def test_start_punctuation_only(self):
        data = study.view("writer", {}, "search")
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "reader"
            digest = study.prepare(root, data)
            run(root, ["start", "."])
            log = json.loads((root / "trace.jsonl").read_bytes())
        item = dict(view_sha256=digest, trace=[log])
        self.assertEqual(replay(data, item), set())
        log["args"] = ["start", "unexpected"]
        with self.assertRaisesRegex(ValueError, "initial request"):
            replay(data, item)
        log["args"] = ["start", "."]
        log["bytes"] += 1
        with self.assertRaisesRegex(ValueError, "Changed output"):
            replay(data, item)

    def test_same_locations_with_an_optional_reason(self):
        for stage in ("attached", "migrated"):
            with_note = exercise.inputs(stage, "reason")
            plain = exercise.inputs(stage, "locations")
            plain["task.txt"] += exercise.REASON
            self.assertEqual(with_note, plain)
        with self.assertRaises(ValueError):
            exercise.inputs("other", "locations")

    def test_registered_checks_tolerate_checkout_line_endings_only(self):
        lf = (exercise.HERE / "held_out.py").read_bytes().replace(b"\r\n", b"\n")
        crlf = lf.replace(b"\n", b"\r\n")
        self.assertEqual(check_work.verified_checks(lf), lf)
        self.assertEqual(check_work.verified_checks(crlf), lf)
        with self.assertRaisesRegex(ValueError, "Changed withheld"):
            check_work.verified_checks(crlf.replace(b"test_basic", b"disabled_basic"))

    def test_predeclared_interaction_checks(self):
        for stage in ("attached", "migrated"):
            data = check_work.variant(stage, exercise.TEST)
            result = check_work.run(data, "test_report", "held_out")
            expected = ["held_out.Checks.test_" + x for x in ("active", "ownership", "repeat")]
            self.assertEqual(result, dict(ran=5, errors=[], skipped=[],
                                          failed=expected if stage == "attached" else []))

    def test_recorded_outcomes_without_executing_submissions(self):
        rows = check_work.patches()
        self.assertEqual(len(rows), 8)
        for row in rows:
            self.assertEqual("listeners.py" in row["changes"], row["stage"] == "attached")
            self.assertIn("report.py", row["changes"])
            self.assertIn("test_report.py", row["changes"])
            self.assertLess(len(row["decision"].split()), 140)
            checks = row["checks"]
            count = checks["worker"]["ran"]
            self.assertGreater(count, 1)
            for name, number in [("original", 1), ("worker", count), ("withheld", 4),
                                 ("simple_migrated", count)]:
                self.assertEqual(checks[name], dict(ran=number, failed=[], errors=[], skipped=[]))
            broken = checks["simple_attached"]
            self.assertEqual(broken["ran"], count)
            self.assertEqual(len(broken["failed"]), 1)
            self.assertIn("redirect", broken["failed"][0])
            self.assertEqual(broken["skipped"], [])
            error = "test_report.Tests.test_capture_accepts_writers_with_read_only_write"
            self.assertEqual(broken["errors"], [error] if row["run"] == "i62" else [])
