"""Check the scored observations, independent of Git history or any new review."""
import unittest

from versions.score import REVIEWS, resolve_as, score
from versions.study import CASES


class VersionTests(unittest.TestCase):
    def test_two_observed_reviews(self):
        self.assertEqual(dict(score(REVIEWS["change"])), dict(
            reopened=4, kept=6, pending_reopen=6, pending_keep=6, requested_pairs=8))
        self.assertEqual(dict(score(REVIEWS["sources"])), dict(reopened=10, kept=12))

    def test_forcing_an_answer_hides_the_choice(self):
        rows = REVIEWS["change"]
        self.assertEqual(dict(score(resolve_as(rows, "K"))), dict(reopened=4, kept=12, missed=6))
        self.assertEqual(dict(score(resolve_as(rows, "R"))), dict(reopened=10, kept=6, extra=6))
        # Two arrivals looked identical without the source. They need opposite actions.
        self.assertEqual(CASES[4][:3], CASES[14][:3])
        self.assertEqual([REVIEWS["sources"][i][2] for i in (4, 14)], ["KK", "RR"])

    def test_reject_partial_results(self):
        rows = REVIEWS["sources"]
        for broken in ([], rows[:-1], rows[:1] + rows[:-1],
                       [rows[0], (2, "HL", "K", "One decision absent")] + rows[2:]):
            with self.assertRaises(ValueError):
                score(broken)
