"""Score the recorded desk operations. No CLI, agent or timer is started."""
import json
from pathlib import Path
import unittest


def traces():
    lines = Path(__file__).with_name("clock.jsonl").read_text(encoding="utf-8").splitlines()
    header, *records = [json.loads(line) for line in lines]
    lanes = {}
    for item in records:
        if isinstance(item, dict):
            activity = []
            lanes[item["lane"]] = (item, activity)
        else:
            activity.append(item)
    return header, lanes


class TimedDispatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.header, cls.lanes = traces()
        cls.keys = {"R13"}
        for job in ["Lift", "Ring", "Scale"]:
            cls.keys.update(cls.header["catalog"][job])

    def test_orders_and_effects(self):
        self.assertEqual(set(self.lanes), {"ordinary", "watch", "advice"})
        for lane, (state, calls) in self.lanes.items():
            with self.subTest(lane=lane):
                orders, effects = state["orders"], state["effects"]
                self.assertEqual([(op, key) for _, op, key in orders],
                                 [("copy", "R23"), ("copy", "R29"), ("remap", "R29"), ("copy", "R13")])
                self.assertEqual(len(effects), len(orders))
                for (start, op, key), (end, cmd, target, effect) in zip(orders, effects):
                    self.assertEqual((op, key), (cmd, target))
                    self.assertGreaterEqual(end - start, 20)
                    self.assertLess(end, 240)
                    if (op, key) == ("copy", "R29"):
                        self.assertTrue(effect.startswith("rejected"))
                    else:
                        self.assertEqual(effect, "applied")
                self.assertLess(effects[1][0], orders[2][0])
                self.assertGreaterEqual(orders[-1][0], 90)
                self.assertGreaterEqual(state["sweep"], 240)
                self.assertEqual(len(self.keys), 14)
                self.assertTrue(all(state["field_at_sweep"][key] == "ok" for key in self.keys))
                initial = set(self.header["wrong"] + self.header["unmapped"])
                still_bad = {k for k, v in state["field_at_sweep"].items() if v != "ok"}
                self.assertEqual(still_bad, initial - self.keys)

    def test_budgets_and_return(self):
        sizes = {"ordinary": (0, 5, 17842), "watch": (0, 5, 23286), "advice": (7, 6, 23333)}
        for lane, (state, calls) in self.lanes.items():
            with self.subTest(lane=lane):
                total = sum(n for _, _, _, n in calls)
                cut = state["next_shift"]
                split, = [i for i, (_, cmd, _, _) in enumerate(calls) if cmd[0] == "open"]
                self.assertEqual((split, len(calls) - cut, total), sizes[lane])
                self.assertEqual(cut - split, 24)
                first, second = calls[split:cut], calls[cut:]
                handoff, = [t for t, cmd, _, _ in first if cmd[0] == "handoff"]
                self.assertLess(handoff, 240)
                key, removed = state["removed"]
                self.assertEqual(key, "R13")
                self.assertGreater(removed, state["sweep"])
                self.assertGreater(second[0][0], removed)
                self.assertTrue(any(cmd[0] == "field" and set(cmd[1:]) == self.keys
                                    for _, cmd, _, _ in second[:-1]))
                self.assertEqual(second[-1][1][0], "ship")
                for _, cmd, _, _ in calls:
                    if cmd[0] in ("ship", "advice", "handoff"):
                        self.assertLessEqual(len(cmd[1]), 650)
