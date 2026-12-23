"""Check substitution counts without reaching GitHub or Git mirrors."""
from collections import Counter
import unittest

if __package__:
    from .later import alternatives, followups, windows
else:
    from later import alternatives, followups, windows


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

    def test_other_accounts(self):
        rows = list(alternatives("kafka")) + list(alternatives("saleor"))
        self.assertEqual({r["state"] for r in rows}, {"COMMENTED"})
        self.assertEqual(sum(r["author"] for r in rows), 612)
        self.assertTrue(all(r["author"] for r in rows if not r["original"] and r["substitute"]))
        other = [r for name in ("kafka", "saleor") for r in alternatives(name, others=True)]
        self.assertEqual(len(other), 102)
        self.assertEqual(Counter(r["pr"] for r in other
                                 if bool(r["original"]) != bool(r["substitute"])), {20235: 10})
        self.assertTrue(all(r["original"] and not r["substitute"] for r in other
                            if r["pr"] == 20235 and bool(r["original"]) != bool(r["substitute"])))

    def test_first_review_from_another_account(self):
        rows = list(followups("kafka")) + list(followups("saleor"))
        self.assertEqual(sum(value is not None for _, value, _ in rows), 20)
        self.assertEqual({r["pr"] for r, value, _ in rows if value is None}, {20221})
        self.assertEqual({r["pr"] for r, v, _ in rows if v and v["now"]}, {20061, 20325, 20385})
        self.assertTrue(all(r["head"] != v["tip"] for r, v, _ in rows if v))
        self.assertEqual(Counter((has, bool(row["now"])) for row, _, has in rows
                                 if has is not None),
                         {(True, False): 13, (False, False): 2, (False, True): 2})
