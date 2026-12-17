"""The old dependency and the status that can defeat it."""
from copy import deepcopy
from unittest import TestCase

from status import audit, catalog, study


class StatusTest(TestCase):
    def test_same_underlying_mail_and_only_the_last_notice_changes(self):
        for case in study.CASES:
            active, withdrawn = (study.history(case, s) for s in study.STATES)
            self.assertEqual(active[:-1], withdrawn[:-1])
            self.assertNotEqual(active[-1][-1], withdrawn[-1][-1])
            for state in study.STATES:
                views = [study.view(case, state, aid) for aid in study.AIDS]
                for data in views:
                    self.assertEqual(data["messages"], views[0]["messages"])
                    self.assertEqual(data["task"], views[0]["task"])
                    self.assertTrue(data["entry"].startswith(views[0]["entry"]))
                self.assertEqual(views[1]["entry"], "\n".join(
                    line for line in views[2]["entry"].splitlines() if not line.startswith("Latest ")))
                rows = study.history(case, state)
                self.assertIn(rows[2][2], views[1]["entry"])
                self.assertIn(rows[3][2], views[1]["entry"])
                self.assertNotIn(rows[-1][2], views[1]["entry"])
                self.assertIn(rows[-1][2], views[2]["entry"])
                self.assertNotIn(rows[-1][-1].splitlines()[1], views[2]["entry"])

    def test_saved_comparison(self):
        results = audit.summary(audit.readings())
        for key, expected in dict(calls=[15, 16, 16], size=[10018, 10797, 13040],
                                  same=[3, 2, 0], correct=[3, 2, 4], latest=[1, 1, 4],
                                  supported=[1, 1, 4], direct=[1, 1, 4],
                                  interruptions=[1, 1, 0]).items():
            self.assertEqual([results[a][key] for a in study.AIDS], expected, key)

    def test_update_id_without_contents_and_answers_identical_across_states(self):
        rows = {r["id"]: r for r in audit.readings()}
        result = audit.measure(rows["f51"])
        self.assertTrue(result["citations"])
        self.assertEqual(result["divergence"], 4)
        self.assertIsNone(result["latest"])
        self.assertFalse(result["status"])
        for key in ("h17", "x35", "w72", "b78", "j93"):
            self.assertIsNone(audit.measure(rows[key])["divergence"])

    def test_invalid_receipt(self):
        row = audit.readings()[0]
        for change in (dict(view_sha256="changed"), dict(effort="low"),
                       dict(answer="0000000000"), dict(trace=row["trace"][1:])):
            with self.assertRaises(ValueError):
                audit.measure(dict(row, **change))
        edited = deepcopy(row)
        edited["trace"][-1]["bytes"] -= 1
        with self.assertRaisesRegex(ValueError, "length"):
            audit.measure(edited)

    def test_three_calls_can_get_every_notice_in_these_small_views(self):
        for case in study.CASES:
            for state in study.STATES:
                data = study.view(case, state, "search")
                keys, complete, size = catalog.catalog(data)
                self.assertEqual(keys, list(data["messages"]))
                self.assertEqual(complete, set(keys[1:]))
                self.assertLess(size, 3000)
