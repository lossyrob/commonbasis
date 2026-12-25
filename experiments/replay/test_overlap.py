"""Check the public sample, overlap clock, and path comparisons offline."""
from collections import Counter
from pathlib import Path
import runpy
import unittest

study = runpy.run_path(str(Path(__file__).parent / "overlap" / "replay.py"))


class Overlap(unittest.TestCase):
    def test_dated_links(self):
        read = study["read"]
        issues = read("issues")
        self.assertEqual(len({r["issue"] for r in issues}), 266)
        self.assertEqual(sum(r["external"] for r in issues), 37)
        links = [n for r in issues for n, _ in r["refs"]]
        self.assertEqual((len(links), len(set(links))), (95, 84))
        self.assertEqual(set(links), {p["pr"] for p in read("proposals")})
        self.assertEqual(sum(bool(r["refs"]) for r in issues), 69)
        unique, pairs = study["candidates"]()
        self.assertEqual((unique, len(pairs), sum(map(len, pairs.values()))), (29, 8, 9))
        self.assertEqual(pairs[7337, 7321], [7231, 7318])
        self.assertEqual(len({a for a, b in pairs}), 7)
        self.assertNotIn((7903, 8091), pairs)

    def test_clock(self):
        proposals = {p["pr"]: p for p in study["read"]("proposals")}
        rows = {x["other"]: x for x in study["outcomes"]()}
        self.assertEqual(sorted(x["close_seconds"] for x in rows.values() if x["linked_close"]),
                         [1, 2, 3])
        self.assertEqual(rows[7093]["first_activity_seconds"], rows[7093]["close_seconds"])
        self.assertEqual(rows[7093]["close_seconds"], 78548432)
        self.assertEqual(rows[7253]["close_seconds"], 3405)
        self.assertEqual(study["elapsed"](proposals[8091]["open"], proposals[7903]["merge"]), 3307)
        self.assertEqual({n for n, r in rows.items() if r["later_commits"]}, {7212, 7321})
        self.assertFalse(study["open_at"](proposals[7212], "2026-12-02T00:00:00Z"))
        self.assertTrue(study["open_at"](proposals[7212], "2026-12-03T00:00:00Z"))

    def test_sample_paths(self):
        rows = list(study["routing"]())
        self.assertEqual(len(rows), 24)
        direct = [m for _, p, m in rows if not p.startswith("/tree/")]
        self.assertEqual(Counter(map(len, direct)), {1: 12})
        tree = [(rev[:8], p.split("/")[3]) for rev, p, m in rows if p.startswith("/tree/") and m]
        self.assertEqual(Counter(rev for rev, k in tree), {"781dccba": 4, "8bd1704c": 2})
        self.assertEqual([k for rev, k in tree if rev == "8bd1704c"], ["consoles", "terminals"])
