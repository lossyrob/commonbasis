"""Small behavior checks, independent of any reader's answer."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from view import GUIDE, load, render, select


def at(time):
    return "2026-01-12T" + time + ":00Z"


class Cutoff(unittest.TestCase):
    def setUp(self):
        self.rows = load(GUIDE)
        self.by_id = {row["id"]: row for row in self.rows}

    def view(self, time, mode="historical", omit=()):
        return {r["id"]: r for r in select(self.rows, mode, at(time), omit)}

    def test_can_rebuild_each_reader_input_without_run_outputs(self):
        runs = load(GUIDE.with_name("guide-runs.jsonl"))
        self.assertEqual([r["id"] for r in runs], [f"g{i}" for i in range(1, 9)])
        for run in runs:
            with self.subTest(run=run["id"]):
                inputs = select(self.rows, run["mode"], run["at"], run["omit"])
                self.assertEqual([r["id"] for r in inputs], run["inputs"])
                self.assertTrue(set(run["cited"]) <= set(run["inputs"]))
                data = render(self.rows, run["mode"], run["at"], run["omit"]).encode("ascii")
                self.assertEqual(len(data), run["bytes"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), run["sha256"])

    def test_jsonl_rejects_duplicate_times_and_keeps_unicode_in_text(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "readings.jsonl"
            raw = json.dumps(self.by_id["s5"])
            extra = '"available_at": "' + at("09:30") + '"'
            for line in [raw[:-1] + ', ' + extra + '}', '{' + extra + ', ' + raw[1:]]:
                path.write_text(line, encoding="utf8")
                with self.assertRaisesRegex(ValueError, "Duplicate field"):
                    load(path)
            path.write_text(raw.replace("online erratum", "online\u2028erratum"), encoding="utf8")
            self.assertIn("online\u2028erratum", load(path)[0]["text"])

    def test_effect_available_recorded_and_interpreted_differ(self):
        early = {"s1", "s2", "s3", "s6"}
        for time, extra in [("09:18", set()), ("09:20", {"s4"}), ("09:22", {"s4"})]:
            sources = self.view(time, "reconstruct")
            self.assertEqual(set(sources), early | extra)
            self.assertNotIn("recorded_at", json.dumps(sources))
            self.assertEqual(set(self.view(time)), early | {"a1"})
        self.assertEqual(set(self.view("09:24")), early | {"a1", "s4"})
        self.assertNotIn("a2", self.view("09:25"))
        self.assertEqual(self.view("09:26")["a2"]["scope"], ["edition 12"])

    def test_exchange_survives_revision(self):
        for mode, time, active in [
                ("historical", "09:29", None), ("reconstruct", "09:29", "s7"),
                ("historical", "09:30", "s7"), ("historical", "09:36", "s7"),
                ("reconstruct", "09:36", "s5"), ("historical", "09:37", "s5")]:
            parts = {k for k, row in self.view(time, mode).items() if row.get("item") == "guide-thread"}
            self.assertEqual(parts, {"s6", "s4"} | ({active} if active else set()))
        self.assertNotIn("09:34", json.dumps(self.view("09:36")))
        self.assertNotIn("a3", self.view("09:38"))
        self.assertIn("a3", self.view("09:39"))

    def test_uncaptured_source(self):
        self.by_id["s4"]["recorded_at"] = None
        self.assertIn("s4", self.view("09:40", "reconstruct"))
        self.assertFalse({"s4", "a2", "a3"}.intersection(self.view("09:40")))

    def test_unavailable_body_replaces_prior_version(self):
        del self.by_id["s5"]["text"]
        self.by_id["s5"]["gap"] = "Version unavailable"
        for mode in ["historical", "reconstruct"]:
            current = self.view("09:40", mode)
            self.assertIn("gap", current["s5"])
            self.assertNotIn("s7", current)
            self.assertNotIn("a3", current)

    def test_omission_removes_shortcuts_only(self):
        baseline = self.view("09:40")
        reduced = self.view("09:40", omit=["a2"])
        self.assertEqual(set(baseline) - set(reduced), {"a2", "a3"})
        self.assertEqual(reduced, {k: v for k, v in baseline.items() if k not in ("a2", "a3")})
        self.assertIn("a1", reduced)
        for omit in ("s1", "a3", "unknown"):
            with self.assertRaises(ValueError):
                self.view("09:30", omit=[omit])
        with self.assertRaises(ValueError):
            self.view("09:30", "reconstruct", ["a2"])

    def test_old_basis_does_not_follow_latest(self):
        self.by_id["a2"]["basis"].append("s7")
        self.assertIn("a2", self.view("09:30"))
        self.assertFalse({"a2", "a3"}.intersection(self.view("09:40")))

    def test_order_independent(self):
        before = select(self.rows, "historical", at("09:40"))
        self.rows.reverse()
        self.assertEqual(select(self.rows, "historical", at("09:40")), before)

    def test_reject_ambiguous_versions_labels_and_broken_links(self):
        for key, changes in [
                ("s1", {"outcome": "later"}), ("s7", {"revision": "r2"}),
                ("s7", {"available_at": at("09:36")}), ("s3", {"id": "s1"}),
                ("s3", {"text": None}), ("s3", {"recorded_at": "today"}),
                ("a2", {"basis": ["unknown"]}), ("a2", {"basis": ["a3"]})]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                rows = [dict(r, **changes) if r["id"] == key else r for r in self.rows]
                select(rows, "historical", at("09:40"))
