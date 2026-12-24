"""Check what an issue, PR or draft lookup can actually recover offline."""
from collections import Counter
import unittest

from freeze import board


class Exceptions(unittest.TestCase):
    def setUp(self):
        self.rows = board.read()
        self.approved = board.approvals(self.rows)
        self.index = {r["item"]: r for r in self.rows}

    def test_snapshot(self):
        self.assertEqual(len(self.rows), len(self.index))
        for b, numbers in {"241": (103, 9, 9, 9, 9), "264": (112, 11, 9, 10, 11),
                           "269": (107, 15, 12, 15, 10)}.items():
            rows = [x for x in self.rows if x["board"] == b]
            self.assertEqual(tuple(board.summary(rows).values()), numbers)
        self.assertEqual(board.summary(self.rows),
                         dict(items=322, approved=35, direct=30,
                              with_candidates=34, with_code_link=30))
        self.assertEqual(Counter(x["kind"] for x in self.rows),
                         {"Issue": 311, "DraftIssue": 11})

    def test_two_distinct_fives(self):
        drafts = [x for x in self.approved if x["kind"] == "DraftIssue"]
        missing = [x for x in self.approved if not any(
            p.startswith("kubernetes/") for p in x["pulls"].split())]
        self.assertEqual({x["item"] for x in missing if x in drafts}, {"310679833"})
        self.assertEqual({board.issue(x, self.rows) for x in drafts},
                         {"4563", "5359", "5758", "6011", None})
        self.assertIsNone(board.issue(self.index["216985594"], self.rows))
        self.assertEqual(self.index["216985594"]["pulls"], "kubernetes/138198")

    def test_scope_survives_join(self):
        first, later = self.index["251738855"], self.index["306921809"]
        self.assertEqual(board.issue(later, self.rows), first["ref"])
        self.assertEqual(first["phase"], "Enhancements Freeze")
        self.assertNotIn(first, self.approved)
        self.assertIn(later, self.approved)
        self.assertEqual(later["pulls"], "kubernetes/142885")
        repeated = [r for r in self.approved if "kubernetes/139277" in r["pulls"].split()]
        self.assertEqual([(x["ref"], x["board"]) for x in repeated],
                         [("6063", "264"), ("6063", "269")])
        self.assertEqual(self.index["192247688"]["status"], "Rejected")
        self.assertEqual(self.index["242628704"]["status"], "")
        self.assertNotIn(self.index["216531542"], self.approved)

    def test_no_ambiguous_or_cross_board_match(self):
        draft, item = self.index["306921809"], self.index["251738855"]
        for sources in ([], [item, item], [dict(item, board="264")],
                        [dict(item, title_digest="changed")]):
            self.assertIsNone(board.issue(draft, sources))
        self.assertIsNone(board.issue(dict(draft, ref=""), [item]))

    def test_extract(self):
        def sample(kind, name, link):
            return {"content_type": kind, "id": 1,
                    "content": {"number": 5359, "html_url": link},
                    "fields": [{"name": "Title", "value": {"raw": name}},
                               {"name": "Exception Status", "value": {"name": {"raw": "Approved"}}},
                               {"name": "Exception Related PRs",
                                "value": {"raw": "https://github.com/kubernetes/kubernetes/pull/142885"}}]}
        url = "https://github.com/kubernetes/enhancements/issues/5359"
        a = board.project(269, sample("Issue", "Example", url))
        for title in ("Example #5359", "KEP-5359: Example", "KEP-5359 Example"):
            d = board.project(269, sample("DraftIssue", title, ""))
            self.assertEqual(a[4], d[4])
            self.assertEqual(d[6:], ["Approved", "kubernetes/142885"])
        with self.assertRaises(ValueError):
            board.project(269, sample("Issue", "Example", url.replace("enhancements", "other")))


class Reading(unittest.TestCase):
    def test_what_was_available(self):
        from freeze import reach
        cuts = {r["kep"]: r for r in reach.read("cuts")}
        pulls = reach.read("pulls")
        self.assertEqual(len(cuts), 9)
        self.assertEqual(len({(p["kep"], p["pr"]) for p in pulls}), len(pulls))
        for c in cuts.values():
            self.assertLess(c["plan_version"], c["cutoff"])
        for p in pulls:
            limit = cuts[p["kep"]]["cutoff"]
            self.assertLessEqual(p["created"], p["version"])
            self.assertLess(p["version"], limit)
            self.assertLess(p["inbound"], limit)
            self.assertEqual(p["numeric_only"] == "1",
                             not (p["listed"] == "1" or p["inbound"]))
        for lead in reach.read("leads"):
            scope = reach.scope(cuts[lead["kep"]])
            self.assertIn(lead["seed"], scope["seeds"])
            self.assertNotIn(lead["candidate"], scope["search"])
            self.assertLess(lead["observed"], cuts[lead["kep"]]["cutoff"])

    def test_extra_hop(self):
        from freeze import reach
        t = reach.totals()
        self.assertEqual([(t[k], t[k + "_matched"]) for k in
                          ("plan", "direct", "search", "expanded")],
                         [(66, 33), (109, 50), (129, 52), (202, 53)])
        self.assertEqual((t["seeds"], t["new_in"], t["new_out"]), (104, 73, 20))
        short = reach.totals(recent=True)
        self.assertEqual((short["seeds"], short["new_in"], short["expanded_matched"]),
                         (41, 14, 53))
        fresh = reach.totals("reader")
        self.assertEqual((fresh["mentions"], fresh["direct_matched"], fresh["search_matched"],
                          fresh["new_in"], fresh["new_in_matched"]), (45, 44, 45, 55, 0))
        candidate = next(x for x in reach.read("cuts") if x["kep"] == "4885")
        self.assertEqual(candidate["sample"], "calibration")
        self.assertIn("143006", reach.scope(candidate)["new_in"])

    def test_sessions(self):
        import json
        from freeze import reach
        sessions = json.loads((board.HERE / "readers.json").read_text(encoding="utf-8"))["sessions"]
        cuts = {c["kep"]: c for c in reach.read("cuts") if c["sample"] == "reader"}
        self.assertEqual(cuts.keys(), sessions.keys())
        for kep, session in sessions.items():
            universe = reach.scope(cuts[kep])["search"]
            self.assertEqual(session["cutoff"], cuts[kep]["cutoff"])
            self.assertEqual(session["pull_count"], len(universe))
            self.assertLessEqual({str(p) for p in session["reported_pulls"]}, universe)
        self.assertEqual(sum(len(x["reported_pulls"]) for x in sessions.values()), 45)
        self.assertEqual(sum(sum(x["calls"]) for x in sessions.values()), 37)
        self.assertEqual([sum(v[k]["bytes"] for v in sessions.values())
                          for k in ("limited", "extra")], [103358, 395453])


class ChangesAfterMerge(unittest.TestCase):
    def setUp(self):
        from freeze import clocks
        self.records = clocks.records()
        self.results = {r["item"]: clocks.assess(r) for r in self.records}

    def test_eligibility(self):
        rows = board.read()
        selected = {}
        for x in board.approvals(rows):
            prs = {key.split("/")[1] for key in x["pulls"].split()
                   if key.startswith("kubernetes/")}
            kep = board.issue(x, rows)
            if prs and kep:
                selected[x["item"]] = board.BOARDS[int(x["board"])], int(kep), prs
        self.assertEqual(len(self.records), 29)
        self.assertEqual(selected, {r["item"]: (r["version"], r["issue"], set(r["merges"]))
                                    for r in self.records})
        for r in self.records:
            for name in ("milestone", "labels"):
                dates = [at for _, at in r[name]]
                self.assertEqual(dates, sorted(dates))
            self.assertEqual(r["plan_mentions"], sorted(r["plan_mentions"], key=lambda x: x[0]))

    def test_clocks(self):
        from datetime import datetime
        from freeze import clocks
        results = list(self.results.values())
        self.assertTrue(all(x["removed"] for x in results))
        self.assertEqual(sum(x["restored"] is not None for x in results), 26)
        self.assertEqual(Counter((x.get("at_merge"), x.get("mentioned")) for x in results),
                         {("off", True): 18, ("off", False): 1, ("on", True): 3,
                          ("on", False): 3, (None, None): 4})
        seconds = []
        for v in results:
            if v.get("at_merge") == "off" and v["next_on"]:
                delta = (datetime.strptime(v["next_on"], clocks.FORMAT) -
                         datetime.strptime(v["complete"], clocks.FORMAT))
                seconds.append(delta.total_seconds())
        self.assertEqual((len(seconds), min(seconds), max(seconds)), (18, 1093, 69380))
        self.assertEqual([sum(x > h * 3600 for x in seconds) for h in (1, 6, 12)], [15, 8, 4])
        ticket = self.results["306921809"]
        self.assertEqual(ticket["linked_later"], "2026-11-20T13:02:46Z")
        self.assertEqual(ticket["next_on"], "2026-11-20T13:04:34Z")
        self.assertIsNone(self.results["197763304"]["next_on"])
        self.assertEqual([(r["version"], r["issue"]) for r in self.records
                          if clocks.assess(r, "labels").get("at_merge") !=
                          self.results[r["item"]].get("at_merge")], [("1.37", 5598)])

    def test_references(self):
        from datetime import datetime, timedelta
        from freeze import clocks, reach
        records = {x["item"]: x for x in self.records}
        signals = reach.read("references")
        self.assertEqual(len(signals), 17)
        self.assertEqual(len({x["item"] for x in signals}), 8)
        self.assertEqual(len({(x["item"], x["source_pr"]) for x in signals}), 17)
        for x in signals:
            item = records[x["item"]]
            self.assertNotIn(x["source_pr"], item["merges"])
            self.assertLess(item["merges"][x["merged_pr"]], x["event"])
            if x["source_merge"]:
                self.assertLess(x["event"], x["source_merge"])
            when = datetime.strptime(x["event"], clocks.FORMAT)
            start = datetime.strptime(clocks.FREEZE[item["version"]], "%Y-%m-%d") + timedelta(hours=12)
            self.assertTrue(start - timedelta(days=7) <= when < start + timedelta(days=14))
        change = next(x for x in signals if x["source_pr"] == "140959")
        self.assertEqual((change["merged_pr"], change["event"], change["source_merge"]),
                         ("138916", "2026-07-27T09:59:46Z", "2026-07-27T12:15:59Z"))
