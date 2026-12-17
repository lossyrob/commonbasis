"""Only evaluate the frozen data and patch handling here. Never run worker code."""
from copy import deepcopy
import json
import unittest

from indirect import history, report, study


class IndirectStudy(unittest.TestCase):
    def test_historical_counts(self):
        audits = json.loads((study.HERE / "mail.json").read_bytes())
        for row in audits.values():
            self.assertEqual(row["delivered"], row["recognized"])
            self.assertEqual(row["missed"] + row["extra"] + row["absent_ids"], 0)
            self.assertEqual(row["requested"] - row["delivered"], row["undelivered_on_clipped_calls"])
            self.assertEqual(row["requested_ids"] - row["delivered_ids"], row["never_opened"])
        fields = ("readers", "calls", "requested", "delivered", "never_opened", "affected_readers")
        self.assertEqual([sum(row[k] for row in audits.values()) for k in fields],
                         [44, 294, 371, 345, 12, 4])

    def test_header_positions_include_only_delivered_reads(self):
        messages = {"a": "é\nb [0 of 1]\n", "b": "z"}
        header = f"call\na [0 of {len(messages['a'])}]\n".encode()
        first = header + messages["a"].encode()
        both = first + b"\n\nb [0 of 1]\nz\n"
        self.assertEqual(history.positions(["read", "a"], messages, first), ["a"])
        self.assertEqual(history.positions(["find", "a"], messages, first), [])
        self.assertEqual(history.positions(["read", "a", "b"], messages, both), ["a", "b"])
        partial = both[:-3] + b"\n[truncated]"
        self.assertEqual(history.positions(["read", "a", "b"], messages, partial), ["a"])

    def test_change_and_reconstruction(self):
        base = {"kafka/reader.py": "first\nlast\n", "task.txt": "task\n"}
        changed = dict(base)
        changed.update({"kafka/reader.py": "head\nfirst\né", "test_extra.py": "one\n"})
        edits = study.changes(base, changed)
        self.assertEqual(study.apply(base, edits), changed)
        self.assertEqual(base["kafka/reader.py"], "first\nlast\n")
        for edits in ({"../reader.py": []}, {"test_../a.py": []}, {"task.txt": []},
                      {"kafka/reader.py": [[0, 3, "text"]]},
                      {"kafka/reader.py": [[0, 2, ""], [1, 2, ""]]}):
            with self.assertRaises(ValueError):
                study.apply(base, edits)

    def test_aid_only_adds_information(self):
        for case in study.CASES:
            plain, paths, reason = (study.task(case, a) for a in study.AIDS)
            self.assertTrue(paths.startswith(plain))
            self.assertTrue(reason.startswith(paths))
            self.assertIn(study.BASE[:10], reason)
            for name in study.TARGETS[case]:
                self.assertNotIn(name, plain)
                self.assertIn(name, paths)
            self.assertNotIn(study.NOTE[case], paths)

    def test_registration(self):
        rows = report.rows()
        report.validate(rows)
        for key in ("start", "effort", "run"):
            bad = deepcopy(rows)
            bad[0][key] = "different"
            with self.assertRaises(ValueError):
                report.validate(bad)
        with self.assertRaises(ValueError):
            report.validate(rows[:-1])

    def test_patches_and_prepared_controls(self):
        rows = report.rows()
        self.assertEqual(sum("session_note" in r for r in rows), 7)
        for row in rows:
            self.assertTrue(report.success(row))
            self.assertLess(len(row["decision"].split()), 130)
            self.assertIn(study.PRODUCER[row["case"]], row["edits"])
            targets = set(study.TARGETS[row["case"]])
            self.assertEqual(targets.intersection(row["edits"]),
                             targets if row["state"] == "original" else set())
        self.assertEqual([sum(report.discriminates(r) for r in rows if r["aid"] == aid)
                          for aid in study.AIDS], [4, 6, 5])

    def test_separate_exploratory_outcomes(self):
        rows = report.rows()
        self.assertEqual(dict(report.restoration(rows)), {
            "kafka/audit_behavior.py": {"failure": 12},
            "kafka/audit_arrivals.py": {"failure": 11, "quiet": 1},
            "kafka/maintenance.py": {"failure": 1, "error": 9, "quiet": 2},
            "kafka/audit.py": {"failure": 3, "error": 1, "quiet": 8},
        })
        for r in rows:
            if r["case"] == "messages":
                result = r["checks"]["quoted"]
                self.assertEqual((result["ran"], result["errors"], result["skipped"]), (2, [], []))
                self.assertEqual(len(result["failed"]), 0 if r["run"] in ("m29", "m41") else 6)
                self.assertTrue(all("test_quoted" in test for test in result["failed"]))

    def test_error_is_not_a_discriminating_assertion(self):
        passed = dict(ran=24, failed=[], errors=[], skipped=[])
        checks = dict(simple_original=dict(passed, errors=["broken"]), simple_ready=passed)
        self.assertFalse(report.discriminates({"checks": checks}))
        checks["simple_original"] = dict(passed, failed=["useful"])
        self.assertTrue(report.discriminates({"checks": checks}))
        checks["simple_ready"] = dict(passed, failed=["useful"])
        self.assertFalse(report.discriminates({"checks": checks}))
