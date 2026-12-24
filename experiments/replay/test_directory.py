"""Audit recorded local observations. No upstream code or dependencies needed."""

import json
from pathlib import Path
import unittest


def read(name):
    return json.loads((Path(__file__).parent / "directory" / (name + ".json")).read_bytes())


class DirectoryTests(unittest.TestCase):
    def test_calls(self):
        calls = read("calls")
        self.assertEqual([row["server"] for row in calls],
                         ["old", "fixed", "save", "base", "revised"])
        self.assertEqual([[c["matches"] for c in row["calls"]] for row in calls],
                         [[False], [False, True], [False], [True], [True]])

    def test_returns(self):
        runs = read("checks")
        self.assertEqual(set(read("repairs")), {"rust", "amber", "teal"})
        for agent in read("repairs"):
            self.assertEqual(runs[agent], runs["rust"])
        self.assertEqual(sum(map(len, runs.values())), 100)
        for name, rows in runs.items():
            original = name in ("base", "pending")
            repair = name in ("rust", "amber", "teal")
            cells = {(r["manager"], r["opt_in"], r["path"], r["content"]): r for r in rows}
            self.assertEqual(len(cells), len(rows))
            self.assertEqual(len(cells), 10 if original else 20)
            for manager, count in (("FileContentsManager", 8), ("AsyncFileContentsManager", 7)):
                for enabled in ([False] if original else [False, True]):
                    plain = name == "base" or (repair and not enabled)
                    meta = cells[manager, enabled, "set", False]
                    listing = cells[manager, enabled, "set", True]
                    wide = cells[manager, enabled, "wide", True]
                    self.assertEqual(len(wide["calls"]), 1 if plain else 7 if repair else count)
                    self.assertEqual(len(meta["calls"]), 0 if plain else 1)
                    self.assertEqual(meta["without_field"], None if repair else "absent")
                    self.assertEqual(listing["entries"], ["child", "visible"])
                    expected = "absent" if name == "base" else None
                    if enabled or name == "pending":
                        expected = 2 if repair else 3
                    self.assertEqual(listing["count"], expected)
                    self.assertEqual(cells[manager, enabled, "set/visible", False]["calls"], [])
