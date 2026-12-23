import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent


def records(file):
    return [json.loads(s) for s in (ROOT / file).read_text(encoding="utf-8").splitlines()]


class Grants(unittest.TestCase):
    def test_matching_drafts_and_affected_actions(self):
        room = json.loads((ROOT / "room.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(len(s.encode()) for s in room["initial"].values()), 7186)
        decisions = room["changes"]
        self.assertEqual(decisions["LV-4"].replace("LV-4", "LV-7"), decisions["LV-7"])
        rows = records("candidates.jsonl")
        self.assertEqual(len(rows), 6)
        self.assertEqual({(r["grant"], r["route"]) for r in rows},
                         {(grant, route) for grant in decisions for route in ("direct", "watch", "advice")})
        self.assertEqual(len({r["draft"]["combined"] for r in rows}), 1)
        self.assertEqual(len({r["final"]["base"] for r in rows}), 1)
        for r in rows:
            a, b = r["draft"], r["final"]
            affected = r["grant"] == "LV-4"
            self.assertTrue(a["saved"] < 2757 < 2821 < b["saved"] < 3597)
            self.assertEqual(a["kind"], "rekey")
            self.assertEqual(b["kind"], "join" if affected else "rekey")
            self.assertEqual(a["combined"] != b["combined"], affected)
            self.assertIn("rb-17", a["answer"])
            for step in (a, b):
                self.assertEqual(step["bytes"], len(step["answer"].encode()))
                self.assertEqual(len(step["end"]), 1)
                self.assertTrue(step["plan"].startswith("OK "))
            self.assertIn("rb-17" if affected else "nr-18", b["answer"])
            expected = 0
            if r["route"] == "watch":
                expected = len(decisions[r["grant"]].encode())
            if r["route"] == "advice":
                self.assertEqual(set(r["messages"]), {"orders", "delivery"} if affected else set())
                if affected:
                    self.assertLess(r["messages"]["orders"]["saved"], 2821.33)
                    expected = len(r["messages"]["orders"]["text"].encode())
            self.assertEqual(r.get("notice_bytes", 0), expected)

    def test_preservation_and_failure_boundary(self):
        owners = {r["desk"]: r for r in records("candidates.jsonl")}
        tests = records("installs.jsonl")
        self.assertEqual(len(tests), 54)
        self.assertEqual({(r["desk"], r["stage"], r["base"]) for r in tests},
                         {(desk, phase, state) for desk in owners
                          for phase in ("draft", "final", "control")
                          for state in ("start", "event", "status")})
        for case in tests:
            desk, stage = owners[case["desk"]], case["stage"]
            if stage == "control":
                self.assertEqual(case["kind"], "join")
            else:
                self.assertEqual(case["kind"], desk[stage]["kind"])
                self.assertEqual(case["end"], desk[stage]["end"][0])
            failure = case["base"] == "status" and case["kind"] == "rekey"
            self.assertEqual(case["why"], ["status_index_exists" if failure else None] * 2)
            self.assertEqual(case["end"] in case["applied"], not failure)
            previous = "0213_auto_20250618_1246"
            status = "0214_order_order_status_idx"
            event = "0214_orderevent_order_orderevent_date_idx"
            expected = [previous, event]
            if case["kind"] == "join" or failure:
                expected.append(status)
            if not failure:
                expected.append(case["end"])
            self.assertCountEqual(case["applied"], expected)
            self.assertTrue(case["no_retry_change"])
            self.assertEqual(case["rows"], 4)
            self.assertEqual(case["kept"], 1 if case["base"] == "start" else 2)
            self.assertEqual([(item[0], item[2]) for item in case["indexes"]],
                             [("order_orderevent_date_idx", True), ("order_status_idx", True)])
            if stage == "final" and (case["base"] != "status" or desk["grant"] == "LV-4"):
                self.assertIsNone(case["why"][0])
