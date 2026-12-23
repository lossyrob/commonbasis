"""Check the archived outcomes and the distinction between readings at three cutoffs."""
from itertools import product
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent / "recheck"


class Recheck(unittest.TestCase):
    def test_outcomes(self):
        data = [json.loads(line) for line in
                (ROOT / "results.jsonl").read_text(encoding="utf-8").splitlines()]
        phases = ["preview", "after", "late"]
        cases = ["quiet", "base", "head", "withdraw", "test", "noise", "unlinked", "external"]
        self.assertEqual([(r["attempt"], r["scenario"]) for r in data],
                         list(product(phases, cases)))
        self.assertEqual(sum(r["calls"] for r in data), 468)
        for r in data:
            phase, case = r["attempt"], r["scenario"]
            with self.subTest(phase=phase, case=case):
                accepted = (phase, case) != ("preview", "test")
                self.assertIs(r["published"], accepted)
                if not accepted:
                    self.assertEqual((r["at"], r["calls"]), (7, 14))
                    continue
                report = case not in ("quiet", "external")
                visible = report and phase != "late"
                self.assertEqual(r["published_cut"], 8 + int(report and phase == "preview"))
                self.assertEqual((r["at"], r["end"]), (8 + int(visible), 8 + int(report)))
                self.assertEqual(r["direct"], [["whole", []], ["whole", []]])
                self.assertEqual(r["changed"], [False, False])
                self.assertEqual(r["plan"], 0)
                target = {"base": "permit", "head": "permit", "withdraw": "permit",
                          "test": "check", "noise": "venue"}.get(case)
                self.assertEqual(r["pending"], [([target] if target else [])] if visible else [])
                self.assertEqual(r["links"], {k: int(visible and target == k)
                                              for k in ("permit", "check")})
                self.assertEqual(r["calls"], 19 + int(report))
                self.assertGreater(r["size"], 0)

    def test_readers(self):
        readers = json.loads((ROOT / "orders.json").read_text(encoding="utf-8"))
        self.assertEqual(len(readers), 6)
        for index, r in enumerate(readers):
            units = ("ox-8", "sh-11", "cn-22") if index < 3 else ("cn-22", "kv-3", "rb-17")
            for unit in units:
                self.assertIn(unit, r["answer"])
            self.assertEqual(r["calls"], (4, 5, 5, 4, 7, 5)[index])
            self.assertEqual(sum(row[1] for row in r["lookups"]),
                             (0, 0, 25875, 0, 21400, 17607)[index])
            self.assertEqual(r["route"], ("files", "skill", "hint")[index % 3])
