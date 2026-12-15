"""Verify the two-stage review from its receipts without needing network or Git."""
from copy import deepcopy
import unittest

from versions.resume import FOLLOW_UP, INITIAL, PENDING, UNAVAILABLE, evaluate, project
from versions.score import REVIEWS, score
from versions.study import CASES


class ResumeTests(unittest.TestCase):
    def test_only_unsettled_work_is_sent(self):
        self.assertEqual(list(PENDING), [2, 4, 5, 6, 9, 11, 14, 15])
        self.assertEqual(sum(map(len, PENDING.values())), 12)
        self.assertTrue(all(actions == "F" * len(keys) for i, keys, actions, _ in INITIAL
                            if i in PENDING))
        arrivals = [dict(case=i, id=case[0]) for i, case in enumerate(CASES, 1)]
        common = dict(register={}, arrivals=arrivals)
        pairs = {r["case"]: dict(reviewed="old", current=f'new-{r["case"]}') for r in arrivals}
        result = project(common, pairs)
        self.assertEqual([r["case"] for r in result["arrivals"]], list(PENDING))
        self.assertEqual(list(result["source_passages"]), list(PENDING))
        self.assertEqual(UNAVAILABLE, 2)
        self.assertEqual([i for i, pair in result["source_passages"].items()
                          if pair["current"] is None], [2])
        self.assertEqual(pairs[2]["current"], "new-2")
        self.assertNotEqual(result["source_passages"][5], result["source_passages"][15])

    def test_reconcile_by_case_and_decision(self):
        totals, guesses = evaluate(FOLLOW_UP)
        self.assertEqual(guesses, 0)
        self.assertEqual(dict(totals), dict(kept=10, reopened=10, pending_keep=2, requested_pairs=1))
        self.assertEqual(dict(score(REVIEWS["sources"])), dict(kept=12, reopened=10))
        original = {i: actions for i, _, actions, _ in REVIEWS["sources"]}
        for i, _, actions, _ in FOLLOW_UP:
            self.assertEqual(actions, "FF" if i == UNAVAILABLE else original[i])

    def test_do_not_credit_a_lucky_guess_or_merge_incomplete_work(self):
        guessed = deepcopy(FOLLOW_UP)
        guessed[0][2] = "KK"
        totals, unsupported = evaluate(guessed)
        self.assertEqual(totals, score(REVIEWS["sources"]))
        self.assertEqual(unsupported, 2)
        for bad in (FOLLOW_UP[:-1], FOLLOW_UP[1:] + FOLLOW_UP[1:2],
                    [INITIAL[0]] + FOLLOW_UP[1:], [[2, "H", "F", "partial"]] + FOLLOW_UP[1:]):
            with self.assertRaises(ValueError):
                evaluate(bad)
