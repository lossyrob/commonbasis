"""Offline regression cases. The optional live lab uses disposable synthetic rows."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from attention.score import forks
from attention.sweep import METHODS, propose, snapshot


ROOT = Path(__file__).parent / "attention"


def records(file):
    return [json.loads(row) for row in (ROOT / file).read_text(encoding="utf-8").splitlines()]


class InspectionBudget(unittest.TestCase):
    def test_replay_budget_and_missing_observations(self):
        windows = records("windows.jsonl")
        self.assertEqual([(len(w["work"]), len(w["unavailable"])) for w in windows],
                         [(21, 10), (20, 7), (5, 12), (17, 3), (15, 4)])
        for w in windows:
            for method in METHODS:
                all_rows = propose(w, 100, method)
                for budget in (0, 1, 2, 3, 5):
                    result = propose(w, budget, method)
                    self.assertEqual(result["inspect"], all_rows["inspect"][:budget])
                    self.assertEqual(result["deferred"],
                                     [r["pr"] for r in all_rows["inspect"][budget:]])
                    self.assertEqual(result["unavailable"], w["unavailable"])

    def test_do_not_interpret_overlap_as_unresolved(self):
        first, later, _, _, check = records("windows.jsonl")
        labels = records("dependencies.jsonl")
        self.assertEqual([len(forks(w, labels)) for w in records("windows.jsonl")], [3, 2, 0, 0, 0])
        with self.assertRaises(ValueError):
            forks(first, labels[1:])

        def ids(window, method):
            return [x["pr"] for x in propose(window, 3, method)["inspect"]]
        for w in (first, later):
            self.assertEqual(ids(w, "area"), [17726, 17664, 17623])
        self.assertFalse({17726, 17664, 17623} & set(ids(first, "recent")))
        self.assertEqual({17726, 17664, 17623} & set(ids(first, "files")), {17726})
        # The next observation of the same PR includes the merge migration.
        self.assertNotEqual(propose(first, 1)["inspect"], propose(later, 1)["inspect"])
        self.assertEqual(ids(check, "area")[0], 17364)

    def test_adapter_and_rejections(self):
        when = "2025-05-27T00:00:00Z"
        def comparison(head, name):
            return {"commits": [{"sha": head, "commit": {"committer": {"date": when}}}],
                    "base_commit": {"sha": "base" if head == "a" else "a"},
                    "merge_base_commit": {"sha": "base"},
                    "files": [{"filename": "saleor/x/migrations/" + name}]}
        a, b = comparison("a", "0010_one.py"), comparison("b", "0010_two.py")
        window = snapshot(when, "base", a, [(1, when, "b", b)], [2])
        self.assertEqual(window["work"][0][-2:], [0, ["x"]])
        self.assertIn("ancestry", propose(window, 1)["inspect"][0]["check"])
        for bad in (dict(cut="2025-05-26T00:00:00Z"), dict(unavailable=[1])):
            with self.assertRaises(ValueError):
                propose(dict(window, **bad), 1)
        with self.assertRaises(ValueError):
            propose(window, -1)
        with self.assertRaisesRegex(ValueError, "after observation"):
            snapshot(when, "base", a, [(1, "2025-05-26T00:00:00Z", "b", b)], [])
        for bad in (dict(commits=[]), dict(files=b["files"] * 300), dict(base_commit={"sha": "x"})):
            with self.assertRaises(ValueError):
                snapshot(when, "base", a, [(1, when, "b", dict(b, **bad))], [])


class PostgreSQLObservations(unittest.TestCase):
    def test_every_pair_from_the_same_initial_rows(self):
        rows = records("observations.jsonl")
        states = {r["phase"]: r["initial"] for r in rows if "initial" in r}
        self.assertEqual(states["seed"], states["before"])
        self.assertEqual(states["migrate"], states["old"])
        self.assertEqual(states["old"], states["new"])
        self.assertEqual([row[7] for row in states["before"][:3]], [None, "null", '{"keep": "yes"}'])
        self.assertEqual([row[7] for row in states["old"][:3]], ["{}", "null", '{"keep": "yes"}'])
        writes = {(r["phase"], r["case"], r["ids"][0]): r for r in rows if "case" in r}
        self.assertEqual((len(rows), len(states), len(writes)), (41, 5, 36))
        for phase in ("before", "old", "new"):
            for case in ("omitted", "supplied", "narrow", "name"):
                for first in (1, 2, 5):
                    result = writes[phase, case, first]
                    ids = [first, 6 if first == 5 else 3]
                    self.assertEqual(result["ids"], ids)
                    changed = deepcopy([states[phase][i - 1] for i in ids])
                    writes_null = (first == 2 and case in ("name", "omitted")
                                   or first == 5 and case == "name")
                    failed = phase == "old" and writes_null
                    self.assertEqual(result["result"], "23502" if failed else 2)
                    if not failed:
                        for row in changed:
                            if case == "name":
                                row[2] = "after"
                            else:
                                row[1] += 1
                            if case == "supplied":
                                row[3:5] = [False, "object"]
                                data = json.loads(row[7] or "null") or {}
                                row[7] = json.dumps(dict(data, added="yes"))
                        if phase == "before" and writes_null:
                            index = 3 if first == 2 else 5
                            changed[0][index:index + 2] = [True, None]
                            changed[0][7 if first == 2 else 8] = None
                    self.assertEqual(result["observed"], changed, (phase, case, first))
