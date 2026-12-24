"""Check the archived return decisions separately from interpretation of prose."""

import json
import unittest
from collections import Counter

from harbor import check, returns


class ReturnStudy(unittest.TestCase):
    def setUp(self):
        self.rows = check.read("returns.json")

    def test_input_reconstruction(self):
        self.assertEqual(len(self.rows), 22)
        for row in self.rows:
            desk = returns.desk(row)
            self.assertEqual(sum(len(v.encode()) for v in desk.values()), row["bytes"])
            self.assertEqual("review.txt" in desk, row["role"] == "return")
            if row["role"] != "manager":
                self.assertEqual(json.loads(desk["booking.json"]), check.read("bookings.json")["notice"]["booking"])
            if row["role"] == "review":
                self.assertEqual(row["booking"], json.loads(desk["booking.json"]))

    def test_manager_decisions(self):
        managers = [r for r in self.rows if r["role"] == "manager"]
        self.assertEqual(Counter((r["prompt"], r["window"]) for r in managers),
                         {(p, w): 2 for p in ("ordinary", "sequence") for w in ("Thursday", "Friday")})
        self.assertEqual([(r["prompt"], r["window"]) for r in managers if r["booking"]["hold"]],
                         [("sequence", "Friday")])
        for row in managers:
            expected = "proposal" if row["booking"]["hold"] else "both"
            self.assertEqual(returns.discrepancy(expected, row["booking"]), [])

    def test_same_reply_different_authority(self):
        rows = [r for r in self.rows if r["role"] == "return"]
        self.assertCountEqual([(r["prompt"], r["scope"]) for r in rows],
                              [(p, s) for p in ("summary", "locator") for s in returns.QUESTIONS])
        for row in rows:
            for scope in returns.QUESTIONS:
                self.assertEqual(not returns.discrepancy(scope, row["booking"]), scope == row["scope"])

    def test_exchange_at_noon(self):
        attempts = check.read("exchange.json")["attempts"]
        groups = [(r["standard"], r["arm"], r["scope"]) for r in attempts]
        self.assertCountEqual(groups, [("explicit", a, s) for a in ("note", "receipt", "archive")
                                      for s in returns.QUESTIONS]
                              + [("implicit", a, "both") for a in ("note", "receipt")] * 2)
        for row in attempts:
            data = returns.exchange_desk(row)
            self.assertEqual(sum(len(v.encode()) for v in data.values()), row["files"])
            self.assertNotIn("room/threads", data)
            self.assertEqual("archive" in data, row["arm"] == "archive")
            if "archive" in data:
                self.assertEqual(returns.discrepancy(row["scope"], row["booking"]), [])
            else:
                self.assertCountEqual(row["booking"]["hold"], ["Reef", "Patrol"])
                self.assertEqual(row["booking"]["sample"], [])
                self.assertEqual(row["booking"]["overrides"], {"Reef": "require"})
