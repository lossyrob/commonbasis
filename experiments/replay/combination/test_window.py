import json
import unittest

if __package__:
    from .verify import ROOT, leaves, records, verify
else:
    from verify import ROOT, leaves, records, verify


class Pair(unittest.TestCase):
    def test_join(self):
        states = records()
        verify(states)
        left, right = states["pending"], states["landing"]
        self.assertEqual(len(left["leaves"]), 1)
        self.assertEqual(len(right["leaves"]), 1)
        self.assertNotEqual(left["leaves"], right["leaves"])
        combined = {**left["tail"], **right["tail"]}
        self.assertEqual(states["projected"]["tail"], combined)
        self.assertEqual(states["integrated"]["tail"], combined)
        self.assertEqual(len(leaves(combined)), 2)
        repair = states["repaired"]
        end, = leaves(repair["tail"])
        self.assertEqual(sorted(repair["tail"][end]), leaves(combined))
        self.assertEqual({k: v for k, v in repair["tail"].items() if k != end}, combined)

    def test_one_chain(self):
        new = records()
        both = new["integrated"]["tail"]
        a, b = leaves(both)
        self.assertEqual(both[a], both[b])
        self.assertEqual(leaves({**both, a: [b]}), [a])

    def test_dated_queue(self):
        rows = [json.loads(line) for line in
                (ROOT / "proposals.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 29)
        self.assertEqual(len({r["pr"] for r in rows}), 29)
        observed = [r for r in rows if r["head"]]
        self.assertEqual(len(observed), 14)
        self.assertTrue(all(r["time"] <= "2025-06-20T12:10:03Z" for r in observed))
        self.assertTrue(all(r["watch"][0] == r["watch"][1] for r in observed))
        selected, = [r for r in observed if r["pr"] == 17842]
        self.assertEqual(selected["head"], records()["pending"]["object"])
        self.assertEqual(selected["watch"][:2], [0, 0])
        self.assertEqual(len(selected["watch"][2]), 3)

    def test_upgrade_observations(self):
        rows = [json.loads(line) for line in
                (ROOT / "upgrade.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 12)
        self.assertEqual({(r["prior"], r["kind"]) for r in rows},
                         {(p, k) for p in ["start", "event", "status"]
                          for k in ["fork", "rekey", "chain", "join"]})
        states = records()
        status, = states["pending"]["leaves"]
        event, = states["landing"]["leaves"]
        previous, = states["before"]["leaves"]
        join, = states["repaired"]["leaves"]
        rekey = "0215_order_order_status_idx"
        for r in rows:
            before, after = r["setup"], r["after"]
            prior, kind = r["prior"], r["kind"]
            self.assertIsNone(before["why"])
            self.assertEqual(before["applied"], [previous] + {
                "event": [event], "status": [status], "start": []}[prior])
            self.assertEqual(after, r["retry"])
            if kind == "fork":
                self.assertEqual(after, dict(before, why="fork"))
                continue
            if prior == "status" and kind == "chain":
                self.assertEqual(after, dict(before, why="inconsistent"))
                continue
            self.assertEqual([(name, valid) for name, _, valid in after["indexes"]],
                             [("order_orderevent_date_idx", True), ("order_status_idx", True)])
            collision = prior == "status" and kind == "rekey"
            self.assertEqual(after["why"], "status_index_exists" if collision else None)
            expected = [previous, event, rekey if kind == "rekey" and not collision else status]
            if kind == "join":
                expected.append(join)
            self.assertCountEqual(after["applied"], expected)

    def test_saved_replies(self):
        rows = [json.loads(line) for line in
                (ROOT / "desks.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 12)
        for desk, calls in (("Ordinary", [11, 18, 7, 5]), ("Watch", [9, 12, 11, 7]),
                            ("Advice", [12, 14, 7, 4])):
            stages = [r for r in rows if r["desk"] == desk]
            self.assertEqual([r["stage"] for r in stages],
                             ["triage", "developer", "release", "revision"])
            self.assertEqual([r["calls"] for r in stages], calls)
            for row, low, high in zip(stages, (0, 947, 1781, 2019.5), (947, 1781, 2019, 3641)):
                self.assertTrue(low < row["saved"] < high)
                self.assertEqual(len(row["answer"].encode("utf-8")), row["bytes"])
            self.assertIn("17842", stages[0]["answer"])
            self.assertIn("q-51", stages[3]["answer"])
