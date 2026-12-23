"""Read-only checks on review scope. Git object checks are optional in at_review.py."""
from collections import Counter
import unittest

if __package__:
    from .at_review import cases, stamp
else:
    from at_review import cases, stamp


class AtReview(unittest.TestCase):
    def test_observation_boundaries(self):
        for name, counts in (("saleor", (49, 10, 24, 3)), ("kafka", (226, 45, 110, 16))):
            samples = list(cases(name))
            entry, alert = ({r["pr"]: r for r in samples if r["start"] == kind}
                            for kind in ("entry", "alert"))
            self.assertEqual((len(entry), len(alert),
                              sum(r["exit"] == "review" for r in entry.values()),
                              sum(r["exit"] == "review" for r in alert.values())), counts)
            for pr, r in alert.items():
                self.assertGreater(r["paths"], 0)
                self.assertGreaterEqual(stamp(r["when"]), stamp(entry[pr]["when"]))
                if r["exit"] == "review":
                    self.assertIn(f"/{name}/pull/{pr}#pullrequestreview-", r["url"])
                if entry[pr]["paths"]:
                    self.assertEqual(dict(entry[pr], start="alert"),
                                     {k: r[k] for k in entry[pr]})

    def test_historical_claim_and_use_at_review(self):
        cases_all = list(cases("kafka")) + list(cases("saleor"))
        alerts = [r for r in cases_all if r["start"] == "alert"]
        self.assertEqual(Counter(r["exit"] for r in alerts),
                         {"closed": 5, "window": 31, "review": 19})
        reviews = [r for r in alerts if r["exit"] == "review"]
        self.assertTrue(all(r["tip"] != r["head"] and r["frozen"] > 0 for r in reviews))
        self.assertEqual([(r["pr"], r["state"]) for r in reviews if r["now"]],
                         [(20385, "APPROVED")])
        self.assertEqual([r["pr"] for r in reviews if r["replacement"]], [20385])
        self.assertEqual([r["pr"] for r in reviews if r["author"]], [20061])
        self.assertEqual(sum(stamp(r["committed"]) <= stamp(r["when"]) for r in reviews), 5)
        clean = [r for r in cases_all if r["start"] == "entry" and
                 r["exit"] == "review" and r["paths"] == 0]
        self.assertEqual((len(clean), sum(r["tip"] == r["head"] for r in clean),
                          sum(r["now"] > 0 for r in clean)), (126, 43, 0))
