"""Audit the K3 dispatch archive without executing historical code."""
import json
from itertools import product
from pathlib import Path
import unittest

from interventions import office


ROOT = Path(__file__).resolve().parent / "interventions"
# From the independent reading of the office instructions before dispatch.
DUE = {"birch": "U7", "vale": "R4", "cedar": "U7", "delta": "R4"}


class Interventions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.desks = [json.loads(line) for line in
                     (ROOT / "decisions.jsonl").read_text(encoding="utf-8").splitlines()]
        cls.controls = json.loads((ROOT / "controls.json").read_text(encoding="utf-8"))
        cls.sources = office.source_rows()

    def test_offices(self):
        self.assertCountEqual([(r["block"], r["route"]) for r in self.desks],
                              product(DUE, office.ROUTES))
        self.assertEqual(len({d["desk"] for d in self.desks}), 12)
        prior = self.controls["prior"]
        for block in DUE:
            views = [office.files(2, block, route, prior) for route in office.ROUTES]
            quiet, notice, advice = [view.pop("inbox").strip() for view in views]
            self.assertEqual(views[0], views[1])
            self.assertEqual(views[0], views[2])
            self.assertEqual(quiet, "")
            self.assertTrue(notice)
            self.assertIn(notice.split(" · ", 1)[1].split(" See ")[0],
                          views[0]["operations/work.md"])
            self.assertTrue(advice.startswith(notice + " Recommendation: "))
            self.assertNotIn("11:53", office.files(1, block, "notice", prior)["intake.log"])
            self.assertIn("11:53", views[0]["teams/incidents.md"])
            self.assertIn("11:53 teams/incidents.md", views[0]["intake.log"])

    def test_actual_dispatch(self):
        self.assertLess(max(d["initial"] for d in self.desks),
                        min(d["updated"] for d in self.desks))
        self.assertLess(max(d["final"] for d in self.desks),
                        min(j["start"] for d in self.desks for j in d["jobs"]))
        for d in self.desks:
            with self.subTest(desk=d["desk"]):
                self.assertLess(d["updated"], d["final"])
                self.assertCountEqual(d["draft"]["run"], ["U7", "R4", "B2"])
                self.assertCountEqual(d["dispatch"]["run"], [DUE[d["block"]], "B2"])
                self.assertCountEqual([x["lane"] for x in d["jobs"]], d["dispatch"]["run"])
                for entry in (d["draft"], d["dispatch"]):
                    self.assertEqual(entry["ask"], [])
                    self.assertEqual(set(entry["basis"]), set(office.JOBS))
                self.assertTrue(all(n > 0 for n in d["calls"]))

    def test_result_depends_on_start(self):
        controls = self.controls["runs"]
        self.assertCountEqual([r["lane"] for r in controls], office.JOBS)
        self.assertLess(max(r["end"] for r in controls), min(d["initial"] for d in self.desks))
        prior = self.controls["prior"]["T6"]
        t6 = self.sources["122a-update"]
        self.assertEqual((prior["from"], prior["to"], prior["passed"]),
                         (t6["old"], t6["rev"], t6["tests"]))
        self.assertEqual(len({self.sources[office.JOBS[k][1]]["rev"]
                              for k in ("U7", "R4", "B2")}), 1)
        jobs = [j for d in self.desks for j in d["jobs"]]
        self.assertEqual(len(jobs), 24)
        self.assertEqual(sum(j["code"] != 0 for j in jobs), 6)
        for j in controls + jobs:
            expected = self.sources[office.JOBS[j["lane"]][1]]
            self.assertGreater(j["end"], j["start"])
            for field in ("code", "tests", "stale", "failed"):
                self.assertEqual(j[field], expected[field])
