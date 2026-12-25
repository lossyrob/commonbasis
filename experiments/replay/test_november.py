"""Check the separation of the public historical shifts and their archived traces."""
from datetime import datetime
import json
from pathlib import Path
import unittest


HERE = Path(__file__).parent / "november"


class NovemberTests(unittest.TestCase):
    def test_index(self):
        rows = [line.split(" ", 2) for line in (HERE / "openings.txt").read_text(
            encoding="utf-8").splitlines()]
        self.assertEqual(len({url for date, url, title in rows}), 243)
        self.assertEqual(len(rows), 243)
        self.assertEqual(sum(date <= "2023-11-15T17:00:00Z" for date, _, _ in rows), 238)
        self.assertLessEqual(max(row[0] for row in rows), "2023-11-20T10:00:00Z")
        self.assertTrue(any(u.endswith("/1244") and "Jupytext" in title for _, u, title in rows))
        self.assertFalse(any(u.endswith("/1366") for _, u, _ in rows))

    def test_delivery(self):
        work = json.loads((HERE / "outcomes.json").read_bytes())
        src = json.loads((HERE / "sources.json").read_bytes())
        self.assertNotIn("1363", src["review"])
        for name in ["wood", "plum", "cloud"]:
            self.assertNotIn("request", work[name])
            self.assertNotIn("jupytext", work[name]["release.md"].lower())
        self.assertEqual(src["afterExtras"]["palm"], "")
        self.assertTrue(src["afterExtras"]["acorn"].startswith(src["afterExtras"]["spruce"]))
        self.assertNotIn("request", work["spruce"])
        for name in ["palm", "acorn"]:
            self.assertIn("jupytext", work[name]["request"].lower())
            self.assertIn("1.15.2", work[name]["shift.md"])
        self.assertEqual([len(work[name]["outbox"]) for name in ["palm", "spruce", "acorn"]],
                         [1, 1, 2])
        self.assertIn("jupytext-maintainers.md", work["acorn"]["outbox"])

    def test_packaging_windows(self):
        rows = json.loads((HERE / "times.json").read_bytes())
        self.assertEqual([r["pr"] for r in rows], [135, 136, 138, 139, 141, 143, 144])

        def seconds(stamp):
            return int(datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp())

        def remaining(row, field, periodic=True):
            start = seconds(row[field])
            if periodic:
                start = ((start + 899) // 900) * 900
            return seconds(row["merged"]) - start

        for r in rows:
            self.assertLess(r["published"], r["opened"])
            self.assertEqual(seconds(r["first_request"]) - seconds(r["opened"]), 1)
            self.assertIsNone(r["first_review_by_merge"])
        self.assertEqual({r["pr"]: seconds(r["renamed_to_version"]) - seconds(r["opened"])
                          for r in rows if r["renamed_to_version"]}, {138: 97, 141: 330, 143: 12})
        self.assertEqual(remaining(rows[3], "opened"), 472)
        self.assertEqual(remaining(rows[3], "opened", False), 950)
        for field, ten_minutes, over_25 in [("published", 7, 6), ("opened", 4, 1)]:
            self.assertTrue(all(remaining(r, field) > 0 for r in rows))
            self.assertEqual(sum(remaining(r, field) > 600 for r in rows), ten_minutes)
            self.assertEqual(sum(remaining(r, field, False) > 1500 for r in rows), over_25)
        self.assertTrue(all(remaining(r, "first_request", False) > 600 for r in rows))
