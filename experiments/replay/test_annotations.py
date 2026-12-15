"""A later reading of old evidence must be distinguishable from an earlier read."""
import json
import unittest

from independent import ids
from view import GUIDE, load, render, select


def at(minute):
    return f"2026-01-12T09:{minute:02d}:00Z"


class Annotations(unittest.TestCase):
    def setUp(self):
        self.rows = load(GUIDE)

    def read(self, evidence, notes, omit=()):
        data = render(self.rows, "annotated", at(evidence), omit, annotations_at=at(notes))
        meta, *records = map(json.loads, data.splitlines())
        self.assertEqual(meta, dict(kind="view", mode="annotated",
                                    source_at=at(evidence), annotations_at=at(notes)))
        return {r["id"]: r for r in records}

    def test_restore_an_interpretation_without_a_future_receipt(self):
        before = self.read(22, 26)
        self.assertIn("a2", before)
        self.assertNotIn("a4", self.read(22, 44))
        later = self.read(22, 45)
        self.assertEqual(later.pop("a4")["basis"], ["s4"])
        self.assertEqual(before, later)
        self.assertFalse({"a3", "s5", "s7", "s8"}.intersection(later))
        self.assertNotIn("recorded_at", later["s4"])
        self.assertNotIn("a4", self.read(19, 55))
        self.assertNotIn("a2", self.read(40, 25))
        self.assertIn("a3", self.read(40, 39))

    def test_shared_basis_is_not_a_dependency(self):
        full = self.read(40, 45)
        self.assertEqual(full.keys() - self.read(40, 45, ["a2"]).keys(), {"a2", "a3"})
        self.assertEqual(full.keys() - self.read(40, 45, ["a4"]).keys(), {"a4"})
        corrected = self.read(50, 55)
        self.assertEqual(full.keys() - corrected.keys(), {"s4", "a2", "a3", "a4"})
        self.assertEqual(corrected.keys() - full.keys(), {"s8"})
        self.assertIn("s5", corrected)
        self.assertIn("s4", {r["id"] for r in select(self.rows, "historical", at(50))})

    def test_two_cutoffs_are_explicit(self):
        for reader in (select, ids):
            for mode, notes in [("annotated", None), ("historical", at(45)),
                                ("reconstruct", at(45)), ("annotated", at(45).lower())]:
                with self.assertRaises(ValueError):
                    reader(self.rows, mode, at(22), annotations_at=notes)

    def test_two_readers_agree_across_boundaries(self):
        for evidence in [19, 20, 22, 24, 29, 36, 40, 49, 50, 51]:
            for notes in [10, 11, 25, 26, 38, 39, 43, 44, 45, 51]:
                inputs = select(self.rows, "annotated", at(evidence), annotations_at=at(notes))
                other = ids(self.rows[::-1], "annotated", at(evidence), annotations_at=at(notes))
                self.assertEqual(sorted(r["id"] for r in inputs), other, (evidence, notes))

    def test_complete_earlier_views_survive_append(self):
        original = [r for r in self.rows if r["id"] not in ("a4", "s8")]
        for minute in range(43):
            for mode in ("historical", "reconstruct", "annotated"):
                options = {"annotations_at": at(minute)} if mode == "annotated" else {}
                self.assertEqual(render(original, mode, at(minute), **options),
                                 render(self.rows[::-1], mode, at(minute), **options))
        # A late edit to the source cannot contaminate even a later annotation of old text.
        before_correction = [r for r in self.rows if r["id"] != "s8"]
        self.assertEqual(render(before_correction, "annotated", at(40), annotations_at=at(55)),
                         render(self.rows, "annotated", at(40), annotations_at=at(55)))
