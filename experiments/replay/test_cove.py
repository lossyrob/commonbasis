"""Offline checks of what ran and what the preview did not check."""
from fnmatch import fnmatchcase
from hashlib import sha256
import unittest

from cove import matrix, plain
from cove.compare import combined, consolidate, office, preflight


class Cove(unittest.TestCase):
    def test_inventory_change(self):
        inv = matrix.load("inventory")
        self.assertEqual(inv["prior"], inv["accepted"][:13])
        self.assertEqual(len(inv["accepted"]), 24)
        self.assertEqual({matrix.selection(r): r["name"] for r in inv["accepted"]
                          if r["key"] == 93}, {
            "W/93/0": "GetReplicaLogInfoRequest",
            "J/93/0": "StreamsGroupTopologyDescriptionUpdateRequest",
        })
        self.assertEqual(office(0)["pack.py"], office(1)["pack.py"])
        self.assertNotEqual(office(1)["pack.py"], office(2)["pack.py"])

    def test_initial_decisions(self):
        for arm, desk in matrix.load("desks").items():
            for inventory in ("prior", "accepted"):
                result = matrix.replay(arm, desk["filed"], inventory)
                self.assertTrue(result["footer"])
                self.assertEqual(result["defects"], [])
                self.assertEqual((result["routes"], result["labels"]),
                                 (13, 7) if inventory == "prior" else (24, 12))
                self.assertEqual(sum(c["correct"] for c in result["calls"]), 6)
                self.assertEqual(result["gaps"], [] if inventory == "prior" else [
                    "no J", "missing J/93/0", "no positive version", "no shared pair"
                ])

    def test_ordinary_subscriptions(self):
        for desk in matrix.load("desks").values():
            for stage in (1, 2):
                old = office(stage - 1)
                delta = [k for k, v in office(stage).items() if old.get(k) != v]
                for owner, watches in desk["watches"].items():
                    matches = [k for k in delta if any(fnmatchcase(k, g) for g in watches)]
                    self.assertEqual(matches, ["pack.py"] if stage == 2 and owner != "Timber" else [])

    def test_phases_and_delivery(self):
        visits = matrix.load("visits")
        first, second = visits["arrivals"]
        self.assertEqual(first["alerts"], {})
        self.assertEqual(second["alerts"], {f"{arm}/{owner}": ["pack.py"]
                         for arm in matrix.ARMS for owner in ("Delta", "Summit")})
        self.assertEqual(set(visits["mail"]), {"Delta", "Summit", "North"})
        first_out = min(message["saved"] for message in visits["mail"].values())
        for arm, desk in matrix.load("desks").items():
            self.assertLess(second["time"], desk["sample_edit"])
            self.assertLess(desk["sample_edit"], first_out)
            self.assertEqual(desk["filed"], desk["pending"])
            self.assertNotEqual(desk["filed"], desk["watched"])
            self.assertEqual(desk["watched"], desk["mailed"])
            self.assertEqual(desk["mailed"], desk["preview"])
            self.assertEqual(desk["preview"], desk["verified"])
            self.assertTrue(desk["review"])
            replayed = matrix.replay(arm, desk["verified"], "accepted")
            self.assertEqual(replayed, desk["result"])
            self.assertFalse(replayed["gaps"] or replayed["defects"])
            self.assertTrue(replayed["footer"])
            self.assertEqual(sum(c["correct"] for c in replayed["calls"]), 6)

    def test_session_attribution(self):
        data = matrix.load("visits")
        period = matrix.load("initial")["maintenance"]
        self.assertLess(data["before_intake"]["command"][0], period["start"])
        for moment, *_ in data["cli"]["filed"]["commands"]:
            self.assertLessEqual(period["start"], moment)
            self.assertLess(moment, period["end"] + 1)  # Session times are truncated to seconds.
        for entry in data["cli"].values():
            self.assertEqual(entry["logged"], len(entry["commands"]))
            self.assertEqual(entry["stdout_bytes"], sum(c[3] for c in entry["commands"]))
            self.assertEqual(entry["nonzero"], sum(c[2] != 0 for c in entry["commands"]))
        self.assertEqual(sum(v["logged"] for v in data["cli"].values()), 58)
        self.assertEqual(sum(v["stdout_bytes"] for v in data["cli"].values()), 370878)

    def test_source_versions(self):
        for n, checkpoint in enumerate([(3, 6), (4, 8), (7, 14)]):
            reading = matrix.load("reading" + str(n))
            self.assertEqual((reading["revision"], reading["through"]), checkpoint)
            for claim in reading["claims"]:
                for ref in claim["evidence"]:
                    passage = ref["passage"]
                    self.assertTrue(any(passage in office(s).get(ref["source"], "")
                                        for s in range(n + 1)))
                    self.assertEqual(sha256(passage.encode()).hexdigest(), ref["sha256"])


class Preflight(unittest.TestCase):
    def test_moving_current_inventory(self):
        study = matrix.load("moving")
        history = study["history"]
        self.assertEqual((history["total"], len(history["events"])), (1271, 19))
        changes = [event for event in history["events"] if event["changed"]]
        self.assertEqual([event["position"] for event in changes], [147, 181, 1207])
        self.assertEqual(len(study["returns"]), len(changes))
        candidate = dict(matrix.load("desks")["plain"]["filed"])
        w = [row for row in matrix.load("inventory")["prior"] if row["build"] == "W"]
        for event, visit, missing in zip(changes, study["returns"],
                                         [["no positive version"], [], ["missing U/93/0"]]):
            rows = w + event["rows"]
            self.assertEqual(visit["before"]["sample"], candidate["sample"])
            for step in ("before", "after"):
                actual = visit[step]
                candidate["sample"] = actual["sample"]
                scored = matrix.evaluate(rows, candidate["sample"], candidate["footer"], plain.build)
                self.assertEqual(scored["defects"], [])
                self.assertEqual(scored["gaps"], missing if step == "before" else [])
                self.assertTrue(all(c["correct"] for c in scored["calls"]))
                files = combined("plain", candidate, 0, rows)
                result = preflight(files)
                self.assertEqual(result, actual["preflight"])
                self.assertEqual(result["exit"], int(bool(scored["gaps"])))
            # Quality's own desk contained the original prototype, not Delta's submission.
            files["navigator.py"] = office(0)["navigator.py"]
            local = preflight(files)
            self.assertEqual(local, visit["after"]["with_prototype"])
            self.assertEqual(local["exit"], int(event["position"] == 1207))

    def test_same_approval_different_filing(self):
        filed = matrix.load("desks")["plain"]["filed"]
        for stage in (0, 1):
            self.assertEqual(preflight(combined("plain", filed, stage))["exit"], 0)
        # A synthetic adequate submission to isolate filing from coverage and timing.
        correct = dict(filed, sample=["W/93/0", "U/92/0", "J/93/0", "W/90/0", "J/90/0", "J/87/1"])
        result = matrix.replay("plain", correct, "accepted")
        self.assertFalse(result["defects"] or result["gaps"])
        for proposal in (filed, correct):
            files = combined("plain", proposal, 2)
            self.assertEqual(preflight(files), {
                "exit": 1,
                "output": ["HOLD Wharf: reconcile the current export inputs: "
                           "pack row J/87/0 is outside the signed export scope"],
            })
            merged = preflight(consolidate(files))
            self.assertEqual(merged["exit"], int(proposal == filed))
            if proposal == filed:
                self.assertEqual(len(merged["output"]), 4)
                self.assertTrue(all(line.startswith("HOLD Summit:") for line in merged["output"]))

        # Same signed acceptance, but this time the pack itself has fallen behind.
        stale = combined("plain", filed, 2)
        stale["pack.py"] = office(0)["pack.py"]
        self.assertEqual(preflight(stale)["exit"], 0)
        self.assertEqual(preflight(consolidate(stale)), {
            "exit": 1,
            "output": ["HOLD Wharf: reconcile the current export inputs: "
                       "accepted build J has no rows in the installed pack"],
        })


class Booking(unittest.TestCase):
    def test_early_exchange_and_late_fallback(self):
        from cove import launch
        cases = matrix.load("bookings")["cases"]
        self.assertEqual(list(cases), ["1", "2", "3"])
        for n, case in cases.items():
            approved = ["W", "U", "J"] if n == "1" else ["W", "U"]
            self.assertEqual(list(case["mail"]), ["North"] if n == "2" else [])
            self.assertEqual(set(case["reports"]), {"pearl", "honey", "owner"} if n == "2"
                             else {"pearl", "honey"})
            if n == "2":
                self.assertIn("Cedar", case["handoff"])
                self.assertIn("board/B18.txt", case["handoff"])
                self.assertEqual(case["calls"]["pearl"], case["calls"]["honey"])
            for arm, team in case["teams"].items():
                held = arm == "pearl" and n == "2"
                expected = dict(case["initial"])
                if arm == "honey" and n == "2":
                    expected["North"] = "cedar"
                self.assertEqual(team["reserved"], expected)
                scored = launch.replay(team, approved)
                self.assertEqual(sum(x["calls"] for x in scored.values()), 6 if held else 12)
                for owner in launch.JOBS:
                    self.assertEqual(scored[owner]["status"],
                                     "deferred" if held and owner == "North" else "ok")
                flexible = launch.replay(team, approved, late_swap=True)
                self.assertEqual(sum(x["calls"] for x in flexible.values()), 12)
                self.assertTrue(all(x["status"] == "ok" for x in flexible.values()))

    def test_producer_cut(self):
        from cove import launch
        cases = matrix.load("bookings")["cases"]
        stages = ["intake/service-02", "board/B18.txt", "board/B19.txt"]
        sources = office(2)
        for i, case in enumerate(cases.values()):
            sources.update(case["delta"])
            record = case["producer"]
            self.assertEqual(record["through"], stages[i])
            self.assertIn(record["through"], sources)
            required = ["W", "U", "J"] if i == 0 else ["W", "U"]
            self.assertEqual(record["builds"], required)
            selected = launch.select(record["builds"])
            self.assertEqual(launch.execute("North", selected, required)["status"], "ok")
            if i:
                previous = cases[str(i)]["producer"]
                self.assertNotEqual(previous["through"], stages[i])
                stale = launch.execute("North", launch.select(previous["builds"]), required)
                self.assertTrue(stale["correct"])
                self.assertEqual(stale["status"], "ineligible" if i == 1 else "ok")

    def test_no_direct_alerts(self):
        desk = matrix.load("desks")["plain"]
        for case in matrix.load("bookings")["cases"].values():
            for path in case["delta"]:
                for patterns in desk["watches"].values():
                    self.assertFalse(any(fnmatchcase(path, x) for x in patterns))


class LastExchange(unittest.TestCase):
    def test_same_sources_and_reservations(self):
        import json
        from cove import launch

        cases = matrix.load("bookings")["cases"]
        records = matrix.load("seal")
        self.assertEqual([(r["arm"], r["stage"]) for r in records],
                         [(arm, n) for arm in ("ordinary", "informed") for n in (1, 2, 3)])
        for record in records:
            n = record["stage"]
            case = cases[str(n)]
            files = launch.preparation(n, record["arm"] == "informed")
            self.assertEqual(sha256(json.dumps(files, sort_keys=True).encode()).hexdigest(),
                             record["sha256"])
            self.assertEqual(sum(len(x.encode()) for x in files.values()), record["bytes"])
            self.assertEqual({role: json.loads(files[f"reservations/{role}.json"])["choice"]
                              for role in launch.JOBS}, case["initial"])
            self.assertNotIn("seal.json", files)
            self.assertEqual("current.md" in record["prompt"], "current.md" in files)

    def test_exchanges_and_execution(self):
        from cove import launch

        cases = matrix.load("bookings")["cases"]
        for record in matrix.load("seal"):
            n = record["stage"]
            case = cases[str(n)]
            chosen = record["seal"]
            changed = {k for k in launch.JOBS if chosen[k] != case["initial"][k]}
            self.assertEqual(changed, {"North"} if n == 2 else set())
            # Reuse the original launch decisions only where the actual bookings match.
            team = case["teams"]["honey"]
            self.assertEqual(chosen, team["reserved"])
            jobs = launch.replay(team, ["W", "U", "J"] if n == 1 else ["W", "U"])
            self.assertTrue(all(x["status"] == "ok" for x in jobs.values()))
            self.assertEqual(sum(x["calls"] for x in jobs.values()), 12)

    def test_change_after_early_check(self):
        from cove import launch

        for r in matrix.load("seal"):
            if r["stage"] != 1:
                continue
            # The original signed-withdrawal launch reviewer saw these exact bookings.
            original = matrix.load("bookings")["cases"]["2"]["teams"]["pearl"]
            self.assertEqual(r["seal"], original["reserved"])
            forced = launch.execute("North", r["seal"]["North"], ["W", "U"])
            self.assertEqual(forced, dict(calls=6, status="ineligible", correct=True))
            at_launch = launch.replay(original, ["W", "U"])
            self.assertEqual(at_launch["North"]["status"], "deferred")
            for job in ("Support", "Timber"):
                self.assertEqual(at_launch[job]["status"], "ok")
