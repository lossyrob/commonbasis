"""Check the standalone text references without pinned Git objects."""
import unittest

from versions.reading import restore, shorten, split, write
from versions.resume import PENDING, project
from versions.study import CASES, DECISIONS


class ReadingTests(unittest.TestCase):
    def setUp(self):
        register = {k: dict(reviewed=f"Original observation for {k}.", decisions=v)
                    for k, v in DECISIONS.items()}
        arrivals = [dict(case=i, id=row[0], incoming=register[row[0]]["reviewed"],
                         source_notice=row[2])
                    for i, row in enumerate(CASES, 1)]
        pairs = {i: dict(reviewed=r["incoming"], current=CASES[i - 1][3] or r["incoming"])
                 for i, r in enumerate(arrivals, 1)}
        follow_up = project(dict(register=register, arrivals=arrivals), pairs)
        self.original = write("Review these requests.\n", follow_up)

    def test_sharing_text_preserves_requests_and_missing_evidence(self):
        short = shorten(self.original)
        self.assertLess(len(short), len(self.original))
        restored = restore(short)
        self.assertEqual(restored, self.original)
        _, data = split(restored)
        requests = {r["case"]: r["request"] for r in data["arrivals"]}
        self.assertEqual(list(requests), list(PENDING))
        self.assertEqual(requests[5], requests[15])
        pairs = data["source_passages"]
        self.assertNotEqual(pairs["5"]["current"], pairs["15"]["current"])
        self.assertIsNone(pairs["2"]["current"])

    def test_missing_reference_blocks_reconstruction(self):
        brief, data = split(shorten(self.original))
        data["source_passages"]["2"]["reviewed"] = len(data["texts"])
        with self.assertRaises(ValueError):
            restore(write(brief, data))
