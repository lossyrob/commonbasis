"""Check archived observations and scoring. No Simplex executable or store."""
import json
from pathlib import Path
import unittest

if __package__:
    from .score import records, score
else:
    from score import records, score


class DecisionBudget(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {row["case"]: row for row in records()}

    def test_concurrent_correction(self):
        self.assertEqual(len(self.rows), 9)
        for row in self.rows.values():
            first, second = row["cuts"]
            self.assertEqual(second["events"], 1)
            self.assertEqual(second["through"], first["through"] + 1)
            self.assertEqual(second["pending"], first["pending"] + 1)
            self.assertEqual(second["groups"][0], {
                "proof": "archive", "copies": 1, "targets": ["restore"]})
            self.assertEqual(second["groups"][1:], first["groups"])
            self.assertEqual(score(row, 1, "groups")["total_due"],
                             score(row, 0, "groups")["total_due"] + 1)

    def test_fanout_and_equal_decision_cap(self):
        for case, count in (("small", 1), ("medium", 6), ("large", 15)):
            row = self.rows[case]
            result = score(row, 0, "groups")
            lead = result["prefixes"][0]
            self.assertEqual((lead["open"], lead["closed"], lead["queued"]), (count, 1, 1))
            self.assertEqual(result["urgent_slot"], 2)
            self.assertEqual(result["urgent_decision"], count + 1)
            self.assertEqual(result["due_at_equal_budget"], [1, 2, min(count + 1, 3)])

    def test_challenges_alternatives_and_repeated_paths(self):
        copies = self.rows["copies"]
        self.assertEqual(copies["cuts"][0]["groups"][0]["copies"], 4)
        self.assertEqual(score(copies, 0, "groups"), score(self.rows["large"], 0, "groups"))
        for case, refs, replies in (("proofs", 48, 1), ("combined", 138, 8)):
            prefix = score(self.rows[case], 0, "groups")["prefixes"][2]
            self.assertEqual((prefix["references"], prefix["distinct"]), (refs, 16))
            self.assertEqual((prefix["queued"], prefix["open"]), (replies, 15))
            self.assertFalse(prefix["urgent"])

    def test_owner_list_and_missing_link(self):
        for row in self.rows.values():
            self.assertEqual(set(row["open"]), set(row["recent"]))
            self.assertNotIn("east", row["open"])
            for cut in (0, 1):
                self.assertEqual(score(row, cut, "groups")["missed"], ["west"])
                for method in ("open", "recent"):
                    result = score(row, cut, method)
                    self.assertEqual(result["missed"], [])
                    self.assertEqual(result["urgent_decision"], result["urgent_slot"])
        for case, ranks in (("large", [2, 1, 18]), ("late", [4, 18, 1]),
                            ("replies", [11, 18, 1]), ("combined", [13, 18, 1])):
            self.assertEqual([score(self.rows[case], 0, m)["urgent_slot"]
                              for m in ("groups", "open", "recent")], ranks)


class ShiftOrders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = Path(__file__).parent
        cls.logs = [json.loads(line) for line in
                    (folder / "orders.jsonl").read_text(encoding="utf-8").splitlines()]

    def test_recorded_orders(self):
        self.assertEqual(len(self.logs), 4)
        for row in self.logs:
            first = row["first"]["orders"]
            second = row["next"]["orders"]
            self.assertTrue(all(order["time"] == "10:00" for order in first))
            self.assertTrue(all(order["time"] == "10:32" for order in second))
            controls = {"east"} | {f"s{i:02}" for i in range(1, 9)}
            self.assertTrue(controls.isdisjoint(order["id"] for order in first + second))
            self.assertNotIn("restore", {order["id"] for order in first})
            self.assertTrue({"west", "permit"}.isdisjoint(order["id"] for order in second))
            required = {("west", "PAUSE"), ("s15", "PAUSE"), ("permit", "CONFIRM")}
            self.assertLessEqual(required, {(order["id"], order["action"]) for order in first})
            self.assertLessEqual({("restore", "PAUSE"), ("s15", "RESUME")},
                                 {(order["id"], order["action"]) for order in second})

    def test_retains_the_handoff_that_was_actually_sent(self):
        revised, = [row for row in self.logs if "revised" in row]
        self.assertEqual(revised["first"]["role"], "teak")
        self.assertIn("independent passing evidence", revised["delivered"])
        self.assertIn("applicable passing evidence", revised["revised"])


if __name__ == "__main__":
    unittest.main()
