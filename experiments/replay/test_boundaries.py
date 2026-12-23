"""Offline outcome checks for the parcel comparison. No agents or store required."""
import hashlib
import json
from pathlib import Path
import unittest

from boundaries import matrix
from boundaries.sources import records


BASE = Path(__file__).resolve().parent / "boundaries"


def read(stem):
    return json.loads((BASE / (stem + ".json")).read_text(encoding="utf-8"))


def configs(team, stage):
    return {owner: next(op["data"] for op in person["ops"] if op["op"] == stage)
            for owner, person in team["owners"].items()}


class Parcel(unittest.TestCase):
    def test_local_and_combined(self):
        first = configs(read("ordinary"), "estimate")
        last = configs(read("ordinary"), "submit")
        for method in ["ordinary", "review", "early"]:
            team = read(method)
            for phase, sample in (("estimate", first), ("submit", last)):
                actual = configs(team, phase)
                self.assertEqual(actual, sample)
                self.assertTrue(all(matrix.quick(actual).values()))
                self.assertFalse(matrix.failed(actual, latest=phase == "submit"))
            self.assertIn("elm", team["reviewer"]["decision"].lower())
            self.assertIn("fir", team["reviewer"]["decision"].lower())
        self.assertEqual(matrix.failed(first), {"Elm", "Fir"})
        late = matrix.assess(first)
        self.assertEqual(late["Elm"]["states"]["relief"], 0)
        self.assertEqual(late["Fir"]["states"]["retained"], 0)
        self.assertTrue(all(r["states"]["normal"] == len(matrix.JOBS) for r in late.values()))
        self.assertEqual(matrix.failed(last, latest=False), {"Elm", "Fir"})
        self.assertEqual(sum(sum(r["states"].values()) for r in matrix.assess(last).values()), 45)

    def test_messages_and_access(self):
        mail = read("maintenance")["messages"]
        self.assertEqual(set(mail), {"Juniper", "Alder"})
        for method, cost in [("ordinary", 24), ("review", 33), ("early", 34)]:
            team = read(method)
            self.assertEqual(sum(p["calls"] for p in team["owners"].values())
                             + team["reviewer"]["calls"], cost)
            for k, v in team["owners"].items():
                actions = [r["op"] for r in v["ops"]]
                self.assertEqual(actions.count("estimate"), 1)
                self.assertEqual(actions[-1], "submit")
                self.assertEqual(actions.count("board"), 2)
                self.assertIn("board", actions[actions.index("estimate") + 1:])
                self.assertEqual("context" in actions, method != "ordinary")
                self.assertEqual("delivery" in actions, method == "early" and k != "panel")
                if "delivery" in actions:
                    role = {"press": "Juniper", "counter": "Alder"}[k]
                    sent = ("Incoming team message\n" + mail[role]).encode("utf-8")
                    self.assertEqual(v["ops"][actions.index("delivery")]["bytes"], len(sent))
            self.assertEqual(bool(team["reviewer"]["log"]), method != "ordinary")

    def test_maintained_sources_and_work(self):
        for step, size in [(0, 7041), (1, 7975)]:
            snapshot = read("reading" + str(step))
            self.assertEqual(len((json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n")
                                 .encode("utf-8")), size)
            self.assertEqual((snapshot["revision"], snapshot["through"]),
                             (step + 1, 2 * (step + 1)))
            for claim in snapshot["claims"]:
                for item in claim["evidence"]:
                    passage = item["passage"]
                    self.assertIn(passage, records(step)[item["source"]])
                    self.assertEqual(hashlib.sha256(passage.encode("utf-8")).hexdigest(),
                                     item["sha256"])
        cli = read("maintenance")["cli"]
        for phase, count, volume in [("initial", 16, 59177), ("later", 15, 60558)]:
            self.assertEqual(len(cli[phase]), count)
            self.assertEqual(sum(r[2] for r in cli[phase]), volume)
        self.assertEqual([r[:2] for v in cli.values() for r in v if r[1]], [["preview", 1]])


    def test_later_arrival_comparison(self):
        record = read("sensitivity")
        for mode, calls in [("ordinary", 5), ("review", 6)]:
            self.assertEqual(record[mode]["calls"], calls)
            self.assertEqual(bool(record[mode]["log"]), mode == "review")
            text = record[mode]["decision"].lower()
            for word in ("elm", "fir", "hold", "both"):
                self.assertIn(word, text)
