"""Check substitution counts without reaching GitHub or Git mirrors."""
from collections import Counter
import unittest

if __package__:
    from .later import alternatives, windows
else:
    from later import alternatives, windows


class LaterReviews(unittest.TestCase):
    def test_observation_units(self):
        for repo, totals in (("kafka", (14029, 670, 19, 24)), ("saleor", (855, 11, 1, 1))):
            all_points = sum(1 + p[3] for _, prs in windows(repo) for p in prs)
            rows = list(alternatives(repo))
            self.assertEqual((all_points, len(rows), len({r["pr"] for r in rows}),
                              len({r["review"] for r in rows})), totals)
            for row in rows:
                self.assertIn(f'/{repo}/pull/{row["pr"]}#pullrequestreview-', row["review"])

    def test_direction_and_consequence(self):
        rows = list(alternatives("kafka")) + list(alternatives("saleor"))
        pairs = {(r["head"], r["tip"]): r["order"] for r in rows}
        self.assertEqual(Counter(pairs.values()), {"earlier": 12, "later": 3, "diverged": 8})
        flips = Counter((r["pr"], r["order"], bool(r["original"])) for r in rows
                        if bool(r["original"]) != bool(r["substitute"]))
        self.assertEqual(flips, {(20203, "earlier", False): 239,
                                 (20221, "diverged", False): 36,
                                 (20235, "later", True): 10})
