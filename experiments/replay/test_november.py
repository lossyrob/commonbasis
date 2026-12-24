"""Check the separation of the public historical shifts and their archived traces."""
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
