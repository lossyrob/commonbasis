"""Offline regression checks on the archive. Timing claims are about these runs only."""
import json
from statistics import median
import unittest

from attention.return_cost.measure import CASES, SIZES, ROOT
from attention.return_cost.score import first, medians, rows


class Cost(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(len(list(rows())), 44)
        for backend in ("sqlite", "postgres"):
            sample = first(backend)
            self.assertEqual([tuple(r["case"]) for r, _ in sample if "case" in r], CASES)
            self.assertEqual(tuple(r["size"] for r, _ in sample if "size" in r), SIZES)
            for row, _ in sample:
                stages = row["reads"]
                if "case" in row:
                    gaps, depth, count, background = row["case"]
                    self.assertEqual(row["revision"], background + count *
                                     ((1 + gaps) * depth + min(depth, 2) + 2))
                    events = [2 * min(2, depth) * count + 1, 0, 2 * count, 0]
                    self.assertEqual([s["pending"] for s in stages],
                                     [1 if gaps or background else 2] * 4)
                else:
                    events = [1, 0, 1, 0]
                    self.assertEqual([s["pending"] for s in stages], [0] * 4)
                self.assertEqual([s["events"] for s in stages], events)
                order = ["full", "one", "eight", "thirtytwo"]
                for s in stages:
                    self.assertEqual([t[0] for t in s["trials"]],
                                     [k for i in range(4) for k in order[i:] + order[:i]])
                    for k in order:
                        self.assertEqual(len({(m, b) for n, m, b, _ in s["trials"] if n == k}), 1)
                quiet = medians(stages[-1])
                self.assertEqual({r[0] for r in quiet.values()}, {2})
                self.assertEqual(len({r[1] for r in quiet.values()}), 1)

    def test_first_reads(self):
        for backend in ("sqlite", "postgres"):
            sample = first(backend)
            chains = [t for r, t in sample if "case" in r]
            for k, wins in (("one", 11), ("eight", 13), ("thirtytwo", 15)):
                self.assertEqual(sum(t[k][1] < t["full"][1] for t in chains), wins)
                self.assertTrue(all(t[k][2] >= t["full"][2] for t in chains))
            wide = [r["size"] for r, t in sample if "size" in r and t["one"][2] < t["full"][2]]
            self.assertEqual(wide, [4096] if backend == "postgres" else [512, 1024, 2048, 4096])
        cases = {tuple(r["case"]): t for r, t in first("postgres") if "case" in r}
        row = cases[0, 12, 4, 0]
        self.assertEqual(row["full"][:2], (4, 64023))
        self.assertEqual(row["one"][:2], (52, 73397))
        self.assertEqual(row["thirtytwo"][:2], (6, 61777))

    def test_empty_interval_and_later_arrival(self):
        probes = [json.loads(s) for s in
                  (ROOT / "empty.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(tuple(p["n"] for p in probes), SIZES)
        for p in probes:
            self.assertEqual((p["existing_pending"], p["new_events"], p["following_pending"]),
                             (1, 1, 2))
            self.assertEqual(len(p["rows"]), 25)
        times = {key: median(t for k, size, t in probes[-1]["rows"] if k == key)
                 for key in ("tail", "arrivals", "reports", "view")}
        self.assertLess(max(times["tail"], times["arrivals"]),
                        min(times["reports"], times["view"]))
