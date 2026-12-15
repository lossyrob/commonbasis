"""Does a reader lose an interpretation, an original source, or both?"""
import json
import subprocess
import sys
import unittest

from changes import changes
from independent import ids
from view import GUIDE, load, select


def at(minute):
    return f"2026-01-12T09:{minute:02d}:00Z"


class Withholding(unittest.TestCase):
    def setUp(self):
        self.rows = load(GUIDE)

    def test_cli_keeps_independent_confirmation(self):
        command = [sys.executable, "-B", str(GUIDE.with_name("view.py")), "historical", "09:40"]
        def visible(*args):
            raw = subprocess.check_output(command + list(args))
            return {r["id"] for r in map(json.loads, raw.splitlines())}
        full = visible()
        self.assertEqual(full - visible("--omit", "a2"), {"a2", "a3"})
        self.assertEqual(full - visible("--withhold", "s4"), {"s4", "a2", "a3"})
        self.assertEqual(full - visible("--withhold", "s5"), {"s5", "a3"})
        self.assertEqual(full - visible("--withhold", "s4", "--withhold", "s5"),
                         {"s4", "a2", "a3", "s5"})
        self.assertNotIn("s7", visible("--withhold", "s5"))

    def test_withhold_only_an_eligible_body(self):
        for key in ("s7", "s8", "a2", "unknown"):
            with self.assertRaisesRegex(ValueError, "visible source"):
                select(self.rows, "historical", at(40), withhold=[key])
        note = next(r for r in self.rows if r["id"] == "s4")
        del note["text"]
        note["gap"] = "Not recovered"
        with self.assertRaisesRegex(ValueError, "visible source"):
            select(self.rows, "historical", at(40), withhold=["s4"])

    def test_withholding_keeps_unrelated_inputs(self):
        for mode in ("historical", "reconstruct", "annotated"):
            params = {"annotations_at": at(50)} if mode == "annotated" else {}
            for minute in (19, 22, 24, 30, 36, 40, 45, 50, 51):
                original = select(self.rows, mode, at(minute), **params)
                for r in original:
                    if r["kind"] != "source":
                        continue
                    hidden = [r["id"]]
                    after = select(self.rows, mode, at(minute), withhold=hidden, **params)
                    remaining = ids(self.rows[::-1], mode, at(minute), omit=hidden, **params)
                    self.assertNotIn(r["id"], remaining)
                    self.assertEqual(after, [item for item in original if item["id"] in remaining])
                    self.assertEqual(sorted(item["id"] for item in after), remaining)

    def test_tracing_prior_support_preserves_the_two_readings(self):
        command = [sys.executable, "-B", str(GUIDE.with_name("changes.py")),
                   "historical", at(45), at(51), "--basis"]
        explained = json.loads(subprocess.check_output(command))
        prior = explained.pop("prior_basis")
        self.assertEqual(explained, changes(self.rows, "historical", at(45), at(51)))
        self.assertEqual(prior, {
            "a2": {"absent": ["s4"], "retained": ["s1"]},
            "a3": {"absent": ["a2"], "retained": ["s5"]},
            "a4": {"absent": ["s4"], "retained": []},
        })
        self.assertEqual(explained["replaced"][0]["current"]["id"], "s8")
        # At an earlier annotation cutoff the old assignment wasn't an input.
        earlier = changes(self.rows, "annotated", at(40), at(51),
                          notes_start=at(40), notes_end=at(51), include_basis=True)
        self.assertEqual(set(earlier["prior_basis"]), {"a2", "a3"})
        self.assertNotIn("a4", json.dumps(earlier))

    def test_an_invisible_record_cannot_be_probed_from_the_output(self):
        command = [sys.executable, "-B", str(GUIDE.with_name("view.py")), "historical", "09:40"]
        for key in ("unknown", "s7", "s8", "a2"):
            result = subprocess.run(command + ["--withhold", key], capture_output=True)
            self.assertEqual((result.returncode, result.stdout), (2, b""))
            self.assertIn(b"Withhold only a visible source", result.stderr)
