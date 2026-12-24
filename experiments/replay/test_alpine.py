"""Check the recorded opportunities separately from the actions and readings."""

from collections import Counter
import json
import unittest

from alpine import replay as r


class Alpine(unittest.TestCase):
    def setUp(self):
        self.rows = r.read("returns.json")
        self.log = r.read("usage.json")

    def test_arrivals(self):
        events = self.log["feed"]
        self.assertEqual([(e["event"], e["source"]) for e in events],
                         [(at, ref) for at, ref, _ in r.EVENTS])
        for event in events:
            self.assertLessEqual(event["due"], event["delivered"])
            self.assertEqual(r.seconds(event["event"]) - r.seconds("10:03:23"),
                             r.seconds(event["due"][:8]) - r.seconds("16:12:00"))
        for desk, when, prefix, pool in self.log["preflights"]:
            self.assertIn(desk, set(self.rows) | {"lake"})
            self.assertIn(pool, r.POOLS)
            if not r.BASE.startswith(prefix):
                arrival, = [e["delivered"] for e in events
                            if r.CLOCK.get(e["event"], "").startswith(prefix)]
                self.assertGreaterEqual(when, arrival)
        self.assertNotIn(r.REVISED, r.feed("10:48:09"))
        self.assertNotIn(r.FINAL, r.feed("11:11:14"))
        with self.assertRaises(ValueError):
            r.prediction("11:11:14", r.FINAL, "shelf")

    def test_handoffs(self):
        self.assertEqual([(v["revision"], v["event"]) for v in r.read("published.json")],
                         [(1, 2), (2, 4), (3, 6)])
        self.assertEqual(self.rows["clover"]["early.txt"]["text"], self.rows["wax"]["early.txt"]["text"])
        self.assertEqual(self.rows["clover"]["latest.txt"]["text"], self.rows["palm"]["advice.txt"]["text"])
        for name in ("green", "chalk"):
            rule = self.rows[name]["reminders.json"]
            self.assertLess(rule["utc"], "17:19:51")
            self.assertEqual(r.reminders(json.loads(rule["text"])), ["11:11:14", "11:30:00", "12:15:59"])
        self.assertEqual(r.reminders(dict(subscriptions=["merge"], times=[])), ["12:15:59"])
        self.assertEqual(len(self.log["cli"]), 32)
        self.assertEqual(sum(c[3] for c in self.log["cli"]), 129268)

    def test_orders(self):
        counts = Counter(row[0] for row in self.log["preflights"] if row[1] < "17:43:37")
        self.assertEqual([counts[k] for k in ("ash", "wax", "palm")], [9, 5, 12])
        for name in ("ash", "wax", "palm", "rise", "sky"):
            order = r.filed(name)
            for key in ("order.json", "team.txt"):
                self.assertLess(self.rows[name][key]["utc"], "17:43:37")
            for mode in ("commit", "candidate"):
                for tree in (r.BASE, r.EARLY):
                    self.assertEqual(r.reservation(order, tree, mode), "fern")
                self.assertEqual(r.reservation(order, r.REVISED, mode), "shelf")
                misses = name in {"palm", "rise"} and mode == "commit"
                self.assertEqual(r.reservation(order, r.FINAL, mode), "fern" if misses else "shelf")
        self.assertEqual(r.filed("rise"), r.filed("palm"))
        self.assertNotEqual(r.filed("sky"), r.filed("palm"))

    def test_late_review(self):
        lake = r.read("lake.json")
        self.assertEqual((lake["event"], lake["revision"], lake["published_event"]), (7, 4, 8))
        self.assertEqual(lake["readbacks"], [[3, 7], [4, 8]])
        self.assertEqual(lake["earlier"]["event"], 5)
        self.assertEqual(lake["relation"]["challenges"], lake["earlier"]["receipt"])
        self.assertEqual(lake["revision_three_inputs"][0]["receipt"], lake["earlier"]["receipt"])
        self.assertEqual(lake["coverage"], "whole")
        self.assertFalse(lake["open_challenges"])
        evaluation, = lake["evaluations"]
        self.assertEqual(evaluation["disposition"], "incorporated")
        self.assertIn(evaluation["receipt"], lake["pending"])
        self.assertIn("No booking or credit action", lake["pending"])
        self.assertEqual(lake["order"], "palm/order.json")
        self.assertEqual(lake["review"], "yard/review.txt")
        failed, filed, *returning = lake["actions"]
        self.assertGreater(failed[0], "17:43:37")
        self.assertEqual(failed[1:3], ["note", 1])
        self.assertEqual(filed[1:3], ["note", 0])
        self.assertEqual((len(returning), sum(x[-1] for x in returning)), (10, 68388))
        self.assertEqual(sum(1 for x in self.log["preflights"] if x[0] == "lake"), 12)

    def test_return_and_behavior(self):
        data = r.read("lock.json")
        self.assertEqual(data["revision"], r.FINAL)
        self.assertGreaterEqual(data["observed"], "18:26:37")
        measured = data["observations"]
        table = r.read("../skiff/observed.json")["merged"]
        for pool, mode in r.POOLS.items():
            enabled, pods = measured[pool]
            self.assertEqual([enabled, len(pods)], table[mode])
            expected = ["pod1_ns1"] if pool == "shelf" else ["pod1_ns1", "pod2_ns1", "pod3_ns1"]
            self.assertEqual(pods, expected)
        late = Counter(row[0] for row in self.log["preflights"] if row[1] >= "18:26:37")
        self.assertEqual(late, Counter(ash=3, wax=2, palm=4))
        self.assertEqual(len(self.log["preflights"]), 126)
        for name in ("ash", "wax", "palm"):
            row = self.rows[name]
            for key in ("final.json", "lock.txt"):
                self.assertGreaterEqual(row[key]["utc"], "18:26:37")
            self.assertIn("R31", row["lock.txt"]["text"])
            request = json.loads(row["final.json"]["text"])
            self.assertEqual(request, dict(R18="stock", R24="shelf",
                                           credits=int(name == "palm"), reschedule=name == "palm"))
            literal, incorporated = r.at_lock(name)
            self.assertEqual(literal["needs_switch"], name == "palm")
            self.assertFalse(incorporated["needs_switch"])
            self.assertEqual(literal["moved_if_launched"], 1)
