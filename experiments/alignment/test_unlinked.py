"""Crank 18. Exercise retrieval without Git history or the scoring key."""
import unittest

from consumers.unlinked import CITATION, NOTE, by_source, search


class FindWording(unittest.TestCase):
    def setUp(self):
        self.docs = {"current": ["Setup\n", "Old. Pair.\n"],
                     "pending": ["New.\n", "Pair.\n"], "note": ["One\n", "Two\n"]}
        source = CITATION.as_posix()
        self.claims = [
            dict(id="change", anchor="Old.", sources=[source + "#procedure"]),
            dict(id="retain", anchor="Pair.", sources=[source], watches=[]),
            dict(id="other", anchor="Absent.", sources=["other/" + CITATION.name])]
        self.edits = {"change": {"replacement": "New."}}
        self.saved = dict(note=NOTE.as_posix(), claims={"change": dict(source=source)})

    def test_keep_both_locations_even_when_anchors_share_a_line(self):
        self.assertEqual(by_source(self.docs, self.claims, self.edits, self.saved),
                         {("current", 2), ("pending", 1), ("pending", 2), ("note", 1), ("note", 2)})

    def test_inexact_locations_stop_retrieval(self):
        for line in ("Missing", "New. New."):
            self.docs["pending"][0] = line
            with self.assertRaisesRegex(ValueError, "change in pending"):
                by_source(self.docs, self.claims, self.edits, self.saved)

    def test_overlapping_context_stays_inside_document(self):
        self.assertEqual(search({"a": ["hit", "middle", "hit"], "b": ["quiet"]}, 2, "hit"),
                         {("a", 1), ("a", 2), ("a", 3)})
