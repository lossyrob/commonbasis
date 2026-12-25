"""Audit the recorded window and the actual simulated handoffs."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parent / "friday"


class Friday(unittest.TestCase):
    def test_scope(self):
        items = [json.loads(line) for line in (ROOT / "week.jsonl").read_bytes().splitlines()]
        self.assertEqual(40, len(items))
        self.assertEqual(40, len({r["url"] for r in items}))
        self.assertEqual(159101, 5588 + sum(r["bytes"] for r in items))
        self.assertEqual(74, sum(k.startswith("comment by ") for r in items for _, k, _ in r["events"]))
        self.assertEqual({"16296", "16308", "16311", "16315"},
                         {r["url"].rsplit("/", 1)[1] for r in items if r["omitted"]})
        for row in items:
            self.assertLessEqual("2024-05-06", row["opened"])
            self.assertLess(row["opened"], "2024-05-11")
            if row["edited"]:
                self.assertLess(row["edited"], "2024-05-11")
            for at, _, _ in row["events"]:
                self.assertLess(at, "2024-05-11")
        source = next(r for r in items if r["url"].endswith("/16317"))
        self.assertEqual("closed", source["state"])
        self.assertEqual("2024-05-10T22:06:43Z", source["edited"])
        self.assertIn(["2024-05-10T20:38:01Z", "closed", None], source["events"])

    def test_delivery(self):
        data = json.loads((ROOT / "shifts.json").read_bytes())
        routes = {"single": ["duty"], "pair": ["duty", "peer"], "mixed": ["duty", "maintenance"]}
        for name, route in routes.items():
            self.assertEqual(route, data[name]["notes"])
            self.assertIn(16317, data[name]["threads_before"])
            self.assertTrue(data[name]["explanation"])
        self.assertIn(16317, data["mixed"]["threads_after"])
        for name, record in data.items():
            if name in routes:
                for phase in ("initial", "queue"):
                    self.assertIn("7359", record[phase])
                    self.assertNotIn("16317", record[phase])
            else:
                self.assertIn("16317", record["shift"])
            raw = "\n\n".join(data[key]["shift"] + "\n" for key in routes.get(name, [name]))
            self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(), record["delivery_sha256"])
            self.assertEqual(len(raw.encode()), record["delivery_bytes"])
            self.assertEqual(len(raw.split()), record["delivery_words"])
