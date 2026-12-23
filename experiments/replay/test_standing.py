"""Check dispatch against the externally read contract and actual lab evidence."""
from collections import Counter
import json
import unittest

from interventions.office import JOBS, source_rows
from standing import close, measure, shadow
from standing.station import registry, resources


class Standing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = measure.read("activity")
        cls.jobs = measure.read("runs")

    def test_source_and_cut(self):
        self.assertEqual(measure.initial(), measure.due(0))
        self.assertIn("Route 52 switches to Pine", resources(3)["Fleet-03"])
        self.assertNotIn("Fleet-03", resources(2))
        self.assertEqual(measure.due(2)["52"], "R4")
        self.assertEqual(measure.due(3)["52"], "B2")
        self.assertEqual([r["time"] for r in self.events],
                         sorted(r["time"] for r in self.events))
        for arm in measure.ARMS:
            stage = None
            saved = measure.initial()
            batches = []
            for r in self.events:
                if r["arm"] != arm:
                    continue
                if r["op"] == "shift":
                    stage = r["stage"]
                elif r["op"] == "cut":
                    batch = r["batch"]
                    batches.append(batch)
                    self.assertEqual(measure.STAGES[batch], stage)
                    self.assertGreaterEqual(r["time"], measure.DEADLINES[batch])
                    self.assertEqual(r["selections"], saved)
                else:
                    self.assertEqual(stage, r["stage"])
                    if "who" in r:
                        self.assertEqual(str(registry(stage)[r["who"]]), r["route"])
                    if r["op"] == "save":
                        self.assertLess(r["time"], measure.DEADLINES[len(batches) + 1])
                        saved[r["route"]] = r["test"]
            self.assertEqual(batches, [1, 2, 3])

    def test_delivery_chain(self):
        for arm in measure.ARMS:
            submitted = {}
            receipts = {}
            opens = set()
            for r in self.events:
                if r["arm"] != arm:
                    continue
                if r["op"] == "send":
                    self.assertNotIn(r["id"], submitted)
                    submitted[r["id"]] = r
                if r["op"] == "mail":
                    self.assertNotIn(r["id"], receipts)
                    previous = submitted[r["id"]]
                    self.assertEqual(previous["who"], r["who"])
                    self.assertLess(previous["time"], r["time"])
                    receipts[r["id"]] = r
                if r["op"] == "open":
                    for key in r["ids"]:
                        mail = receipts[key]
                        self.assertEqual((mail["who"], mail["stage"], mail["outcome"]),
                                         (r["who"], r["stage"], "delivered"))
                        opens.add(key)
            self.assertEqual(submitted.keys(), receipts.keys())
            if arm != "Quartz":
                self.assertEqual(len(submitted), 8)
                self.assertEqual(list(submitted)[-2:], ["third-Opal", "receipts-Opal"])
                self.assertEqual([receipts[k]["outcome"] for k in submitted],
                                 ["delivered"] * 6 + ["failed", "delivered"])
            self.assertEqual(opens, {k for k, r in receipts.items() if r["outcome"] == "delivered"})

    def test_changes_after_mail_and_ordinary_visits(self):
        for arm in measure.ARMS:
            saved = measure.initial()
            mail = {}
            visits, changes = Counter(), Counter()
            for r in self.events:
                if r["arm"] != arm or r["op"] not in ("open", "save"):
                    continue
                route = r["route"]
                if r["op"] == "open":
                    mail[route] = bool(r["ids"])
                    visits[mail[route]] += 1
                elif saved[route] != r["test"]:
                    changes[mail[route]] += 1
                    if arm != "Quartz" and not mail[route]:
                        self.assertEqual((route, r["who"], r["stage"], r["test"]),
                                         ("52", "Bay", 3, "B2"))
                    saved[route] = r["test"]
            if arm == "Quartz":
                self.assertEqual((visits, changes), ({False: 12}, {False: 6}))
            else:
                self.assertEqual((visits, changes), ({True: 7, False: 1}, {True: 5, False: 1}))

    def test_bookings_and_lab(self):
        expected = [(f'{r["arm"]}-{r["batch"]}-{route}', test)
                    for r in self.events if r["op"] == "cut"
                    for route, test in r["selections"].items() if test != "off"]
        self.assertCountEqual([(j["desk"], j["lane"]) for j in self.jobs], expected)
        known = source_rows()
        for job in self.jobs:
            baseline = known[JOBS[job["lane"]][1]]
            batch = int(job["desk"].split("-")[1])
            self.assertGreaterEqual(job["start"], measure.DEADLINES[batch])
            self.assertGreater(job["end"], job["start"])
            for field in ("old", "rev", "code", "tests", "failed", "stale"):
                self.assertEqual(job["result"][field], baseline[field])

    def test_quiet_alternatives(self):
        for bay, correct, missed, extra in [(False, 6, 6, 4), (True, 8, 4, 2)]:
            saved = measure.initial()
            score = Counter()
            for batch in (1, 2, 3):
                if batch == 2 and bay:
                    saved["52"] = "B2"
                score.update(measure.score(batch, saved))
            self.assertEqual(score, dict(seats=12, correct=correct, missed=missed,
                                         unneeded=extra, missed_failing_path=4))

    def test_decisions_when_released(self):
        for stage in range(5):
            self.assertEqual(shadow.mapped(stage), measure.due(stage))
        for arm in measure.ARMS[:2]:
            shifts = list(shadow.releases(self.events, arm))
            self.assertEqual([r["need"] for r in shifts],
                             [{"14", "38"}, {"38"}, {"14", "38"}, {"38"}])
            self.assertEqual([r["uncovered"] for r in shifts], [set(), set(), {"38"}, set()])
            self.assertEqual(shifts[1]["neutralize"], {"23", "38", "52"})
            self.assertEqual(shifts[1]["redundant"], {"23", "52"})
            self.assertEqual(shifts[-1]["reached"], {"38"})
            # Bay's correction preceded the second release and survived it.
            saved = [r for r in self.events if r["arm"] == arm and r["op"] == "save"
                     and r["stage"] == 3 and r["who"] == "Bay"]
            self.assertEqual([r["test"] for r in saved], ["B2", "B2"])
            self.assertLess(saved[0]["time"], 1380)
            self.assertGreater(saved[1]["time"], 1380)

    def test_cost_and_outcomes(self):
        calls = json.loads((measure.ROOT / "calls.json").read_text(encoding="utf-8"))
        for name, maint, owners, visits in (("Cobalt", 22, 33, 8), ("Indigo", 28, 40, 8),
                                           ("Quartz", 0, 55, 12)):
            records = list(calls[name].values())
            self.assertEqual(sum(v for v in records if isinstance(v, int)), maint)
            groups = [v for v in records if isinstance(v, dict)]
            self.assertEqual(sum(len(v) for v in groups), visits)
            desks = Counter(desk for group in groups for desk in group)
            counts = [3, 3, 3, 3] if name == "Quartz" else [2, 1, 3, 2]
            self.assertEqual(desks, dict(zip(("Mica", "Cove", "Opal", "Bay"), counts)))
            self.assertEqual(sum(sum(v.values()) for v in groups), owners)
            cuts = [r for r in self.events if r["op"] == "cut" and r["arm"] == name]
            for r in cuts:
                self.assertEqual(measure.score(r["batch"], r["selections"])["correct"], 4)
        client = measure.read("client")
        self.assertEqual((len(client), sum(r["size"] for r in client),
                          sum(r["exit"] != 0 for r in client)), (37, 80380, 1))

    def test_final_settling_times(self):
        for arm, expected in (("Cobalt", [287.0, 283.6, 559.1]),
                              ("Indigo", [282.5, 267.4, 564.3]),
                              ("Quartz", [64.7, 44.5, 63.4])):
            rows = [r for r in self.events if r["arm"] == arm]
            self.assertEqual([measure.settled(rows, k) for k in (1, 2, 3)], expected)

    def test_return_records(self):
        ordinary = close.archive(listed=False)
        self.assertEqual(ordinary, close.archive(listed=False, earlier=True))
        actual = close.archive(listed=True)
        other = close.archive(listed=True, earlier=True)
        for files, count in ((ordinary, 12110), (actual, 12701), (other, 12746)):
            self.assertEqual(len(files), 31)
            self.assertEqual(sum(len(s.encode()) for s in files.values()), count)
        key = "lab/cut2.json"
        self.assertEqual([k for k in actual if actual[k] != other[k]], [key])
        base = json.loads(ordinary[key])
        edits = json.loads(ordinary["saves.json"])
        last = max(r["time"] for r in edits if r["time"] < base["time"])
        self.assertAlmostEqual(base["time"] - last, 729.295, places=3)
        for files, stage, owed in ((actual, 3, {}), (other, 4, {"14": "B2", "38": "U7"})):
            cut = json.loads(files[key])
            self.assertEqual(cut.pop("bulletins_present_at_cut"), sorted(resources(stage)))
            self.assertEqual(cut, base)
            self.assertEqual({r: job for r, job in shadow.mapped(stage).items()
                              if cut["selections"][r] != job}, owed)

    def test_recorded_close_decisions(self):
        records = json.loads((measure.ROOT / "closing.json").read_text(encoding="utf-8"))
        self.assertEqual([r["calls"] for r in records["office"]], [5, 8, 4])
        self.assertEqual([r["batch2"] for r in records["office"]],
                         [{}, {}, {"23": "U7", "52": "R4"}])
        for case in ("ordinary", "listed", "earlier"):
            expected = {"14": "B2", "38": "U7"} if case == "earlier" else {}
            self.assertEqual([r["batch2"] for r in records[case]], [expected] * 3)
