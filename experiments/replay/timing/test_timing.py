from hashlib import sha256
import unittest

from .run import TIP
from .score import actual, model, offsets, blocks, scattered, READERS, rows


class Timing(unittest.TestCase):
    def test_trace(self):
        data = rows()
        first = data[0]
        self.assertEqual(first["factor"], 100)
        self.assertEqual(first["build"], "351cb271fc09a9f853a070151e75f02646d0c60e")
        writes = [r for r in data if r["kind"] == "write"]
        self.assertEqual([r["i"] for r in writes], list(range(1, 89)))
        self.assertEqual(writes[-1]["sha"], TIP)
        # Independently checked against first-parent Git IDs and committer times.
        schedule = "".join(f"{r['sha']} {r['due']:.2f}\n" for r in writes).encode()
        self.assertEqual(sha256(schedule).hexdigest(),
                         "22745b772e03075ab796f5ec24aa7f11644ddc4d7f7ebb23668b243e3bf4aeea")
        due = [r["due"] for r in writes]
        self.assertEqual(sorted(due), due)
        self.assertEqual(due[-1], 8765.42)
        end, = [r for r in data if r["kind"] == "finish"]
        # The loop ends at the last scheduled wake through the horizon.
        self.assertGreaterEqual(end["done"], 9060)
        self.assertLess(end["done"], due[-1] + 300)
        observed = 0
        last = 0
        for r in data[1:]:
            self.assertGreaterEqual(r["done"], last)
            last = r["done"]
            if r["kind"] == "write":
                self.assertGreaterEqual(r["done"], r["due"])
                observed += 1
            if r["kind"] == "read":
                self.assertEqual(r["i"], observed)
                self.assertEqual(len(r["costs"]), 2)
                self.assertTrue(all(n > 0 for n in r["costs"]))
                self.assertEqual(r["reason"] == "audit", r["done"] > end["done"])

    def test_before_audit(self):
        data = rows()
        scores = {key: actual(data, key) for key in READERS}
        self.assertEqual([scores[k]["checks"] for k in READERS], [302, 30, 77, 107])
        self.assertEqual([scores[k]["missing"] for k in READERS], [0, 0, 1, 0])
        for name in READERS:
            rec = [r for r in data if r.get("reader") == name]
            self.assertEqual([r["i"] for r in rec if r["reason"] == "message"],
                             [i for i in range(1, 89) if i % 8] if name in ("signal", "hybrid") else [])
            self.assertEqual([r["i"] for r in rec if r["reason"] == "audit"], [88])
            self.assertEqual(rec[-1]["before"], 88 - scores[name]["missing"])
            self.assertEqual(scores[name]["calls"], 2 * scores[name]["checks"])
        self.assertEqual(sum(r["missing"] for r in offsets(data)), 1)
        self.assertEqual(sum(r["missing"] for r in offsets(data, 300)), 0)

    def test_outage_shape(self):
        trace = rows()
        outages = blocks(trace)
        self.assertEqual(len(outages), 78)
        self.assertEqual([r["missing"] for r in outages], [0] * 77 + [11])
        for family in (blocks, scattered):
            for score in family(trace, 300):
                self.assertEqual(score["missing"], 0)
                self.assertLessEqual(score["worst"], 300)
                self.assertGreaterEqual(score["by30"], 77)

    def test_replay_vs_sensitivity(self):
        # The model assumes instantaneous reads. Final missed signals stay missing.
        all_lost = {1, 2, 3}
        self.assertEqual(model([0, 100, 300], all_lost)["missing"], 3)
        ticks = model([0, 100, 300], all_lost, 300)
        self.assertEqual((ticks["by30"], ticks["worst"]), (1, 300))
        later = model([1, 2, 10], {1, 3})
        self.assertEqual((later["missing"], later["worst"]), (1, 1))
        broken = [{"kind": "write", "done": 1}, {"kind": "read", "reader": "fast",
                  "before": 1, "i": 1, "costs": [1, 2], "done": 2}]
        with self.assertRaises(ValueError):
            actual(broken, "fast")
