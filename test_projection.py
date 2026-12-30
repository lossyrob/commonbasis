"""Fixed-prefix, grant and question checks, without requiring a native installation."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import uuid

import basis
import inquiry
import projection
import upkeep
from test_support import OBJECTION, recovery


class Feed:
    fresh = basis.Host.fresh

    def __init__(self, directory):
        self.project = str(uuid.uuid4())
        self.destination = "fixture"
        self.view = dict(directory=directory, project=self.project, destination=self.destination,
                         generation="1", audience="engineering", actor="one", grant="full", author=True)
        self.cost = dict(bytes=0, calls=0)
        self.events = []
        self.interrupt = self.race = self.deny = False

    def append(self, finding=None):
        self.events.append(dict(kind="receipt", actor="one", project=self.project,
                                event=len(self.events)+1, receipt=str(uuid.uuid4()),
                                finding=finding or {"note": "Nothing new."}))

    def head(self):
        if self.deny:
            raise ValueError("access denied")
        return dict(actor="one", pin=f"at:{self.project}:0:{len(self.events)}")

    def native(self, command, limit, value, *args):
        assert (command, limit, value) == ("changes", "--limit", "500")
        if args[0] == "--cursor":
            if self.interrupt:
                raise ValueError("page lost")
            _, _, first, pin = args[1].split(":", 3)
            after = int(first)
        else:
            pin = args[1]
            after = int(args[3].split(":")[-1]) if len(args) > 2 else 0
        through = int(pin.split(":")[-1])
        end = min(after+500, through)
        if self.race:
            self.race = False
            self.append(upkeep.finding(OBJECTION))
        return dict(pin=pin, project=self.project, through=through, revision=0,
                    after=after, after_revision=0, read_through=end,
                    events=self.events[after:end],
                    next_cursor=None if end == through else f"changes:0:{end}:{pin}")


class Inquiry(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.host = Feed(tmp.name)
        self.host.append()
        self.sql = "SELECT event,kind FROM knowledge WHERE kind='objection' ORDER BY event"
        query = dict(sql=self.sql, key=["event"], scope=recovery())
        self.host.view["queries"] = {"test": query, "other": query.copy()}

    def query(self, **args):
        return basis.handle(self.host, "read", dict(op="query", **args))

    def replay(self, key):
        return basis.handle(self.host, "read", dict(op="replay", reading=key))

    def test_fork_only_affects_reached_family(self):
        from test_upkeep import FACT
        self.host.append(upkeep.finding(FACT))
        earlier = self.host.events[-1]["receipt"]
        for value in ("V3", "V4"):
            self.host.append(upkeep.finding(dict(FACT, passage=value, previous=earlier)))
        self.host.append()
        read = self.query(name="test")
        self.assertFalse(read["gaps"])
        self.assertEqual(read["support"]["uses"]["retire"]["goal"]["impact"], "survives")
        self.assertEqual(self.query(sql="SELECT * FROM successors ORDER BY event")["matches"],
                         [dict(event=3, prior=2), dict(event=4, prior=2)])
        scope = self.host.view["queries"]["test"]["scope"]
        for row in self.host.events[1:4]:
            scope["population"]["waiver"]["receipt"] = row["receipt"]
            read = self.query(name="test")
            self.assertIn("competing successors of event 2", read["gaps"])
            self.assertEqual(read["support"]["uses"]["retire"]["goal"]["impact"], "unknown")
            self.assertEqual({r["event"] for r in read["support"]["leads"]}, {2, 3, 4})

    def test_exclude_only_the_examined_unreached_finding(self):
        finding = dict(note=projection.MARK + "[]")
        self.host.append(finding)
        rid = self.host.events[-1]["receipt"]
        scope = self.host.view["queries"]["test"]["scope"]
        scope["accounted"] = {rid: "Ignored"}
        self.assertTrue(self.query(name="test")["gaps"])
        item = dict(finding=inquiry.digest(finding), reason="Test of the marker in an unrelated manual")
        scope["outside"] = {rid: item}
        read = self.query(name="test")
        self.assertFalse(read["gaps"])
        self.assertEqual(read["support"]["outside"][rid]["reason"], item["reason"])
        self.assertTrue(self.query(sql=self.sql)["gaps"])
        with mock.patch.dict(item, finding="wrong"), self.assertRaisesRegex(ValueError, "different finding"):
            self.query(name="test")
        scope["population"]["waiver"]["receipt"] = rid
        self.assertTrue(self.query(name="test")["gaps"])

    def test_catalog_interval_pages_or_fails_closed(self):
        before = self.host.head()["pin"]
        for _ in range(501):
            self.host.append()
        at = self.host.head()["pin"]
        self.host.interrupt = True
        with self.assertRaisesRegex(ValueError, "page lost"):
            upkeep.interval(self.host, before, at)
        self.host.interrupt = False
        self.host.race = True
        self.assertEqual(upkeep.interval(self.host, before, at), 501)
        with mock.patch.dict(self.host.events[501], received_under=1), self.assertRaises(ValueError):
            upkeep.interval(self.host, before, at)
        native = self.host.native

        def broken(*args):
            return dict(native(*args), next_cursor="incorrect")

        with mock.patch.object(self.host, "native", broken), self.assertRaisesRegex(ValueError, "cursor"):
            upkeep.interval(self.host, before, at)

    def test_fixed_end_and_crossing_empty_interval(self):
        self.host.race = True
        old = self.query(name="test", save=True)
        self.assertEqual(old["matches"], [])
        self.assertEqual(old["at"].split(":")[-1], "1")
        self.assertTrue(old["historical"])
        self.assertEqual(old["head"], self.host.head()["pin"])
        self.assertEqual(old["head"].split(":")[-1], "2")
        new = self.query(name="test", before=old["reading"])
        self.assertFalse(new["historical"])
        self.assertEqual(new["changes"]["evidence"]["added"], [(2,)])
        self.assertEqual(new["support"]["uses"]["retire"]["goal"]["impact"], "lost_last")
        self.assertEqual(self.query(sql="SELECT max(event) AS n FROM events", at=old["at"])["matches"],
                         [{"n": 1}])
        self.assertTrue(self.replay(old["reading"])["historical"])
        for name in ("earlier.sqlite", "facts.sqlite"):
            (self.root / name).unlink()
        self.assertEqual(self.replay(old["reading"])["chain"], old["chain"])
        self.host.events[0]["finding"]["note"] = "Different prefix."
        (self.root / "facts.sqlite").unlink()
        with self.assertRaisesRegex(ValueError, "differs"):
            self.replay(old["reading"])

    def test_interrupted_suffix_and_broken_page(self):
        old = self.query(name="test")
        for _ in range(500):
            self.host.append()
        self.host.append(upkeep.finding(OBJECTION))
        self.host.interrupt = True
        with self.assertRaisesRegex(ValueError, "page lost"):
            self.query(name="test")
        with closing(projection.store(self.root / "facts.sqlite")) as db:
            self.assertEqual(db.execute("SELECT pin FROM _state").fetchone(), (old["at"],))
            self.assertEqual(db.execute("SELECT count(*) FROM events").fetchone(), (1,))
        self.host.interrupt = False
        with mock.patch.dict(self.host.events[5], event=18), self.assertRaises(ValueError):
            self.query(name="test")
        read = self.query(name="test")
        self.assertEqual(read["cost"]["passes"][0]["pages"], 2)
        self.assertEqual(read["matches"], [dict(event=502, kind="objection")])

    def test_changed_decoder_without_new_events(self):
        self.host.append(upkeep.finding(OBJECTION))
        ingest = projection.ingest

        def earlier(db, row):
            if row["event"] == 2:
                row = dict(row, finding={"note": "Old adapter treated this as prose."})
            ingest(db, row)

        with mock.patch.object(projection, "ingest", earlier), mock.patch.object(upkeep, "DECODER", "old"):
            old = self.query(name="test", save=True)
        read = self.query(name="test", before=old["reading"])
        self.assertEqual(read["at"], old["at"])
        self.assertEqual(read["chain"], old["chain"])
        self.assertTrue(read["changes"]["decoder_changed"])
        self.assertEqual(read["changes"]["evidence"]["added"], [(2,)])
        self.assertTrue(read["cost"]["passes"][0]["rebuild"])
        with self.assertRaises(ValueError):
            self.replay(old["reading"])

    def test_new_reply_changes_joins_without_changing_original(self):
        self.host.append()
        base = " FROM events e LEFT JOIN replies r ON r.target=e.event WHERE e.event=1"
        query = dict(sql="SELECT e.event,r.event AS reply" + base, key=["event"])
        missing = dict(query, sql=query["sql"] + " AND r.event IS NULL")
        found = dict(query, sql=query["sql"] + " AND r.event IS NOT NULL")
        before = [self.query(save=True, **q)["reading"] for q in (query, missing, found)]
        self.host.append(dict(note="Counterexample", relation=dict(challenges=self.host.events[0]["receipt"])))
        for q, key, reading in zip((query, missing, found), ("changed", "lost", "added"), before):
            result = self.query(before=reading, **q)
            self.assertEqual(result["changes"]["evidence"][key], [(1,)])
            self.assertEqual(result["changes"]["meaning"][key], [])

    def test_wrong_type_and_future_parent_are_gaps(self):
        def work(through, **action):
            pin = f"at:{self.host.project}:0:{through}"
            note = projection.WORK + inquiry.encode(dict(by="team", reason="required", action=action)).decode()
            self.host.append(dict(note=note, basis=pin, source="work", source_revision="1"))

        work(1, kind="proposal", intent="Verify", checks=[dict(id="a", outcome="proof",
                                                                 consumer="team", verify="inspect")])
        work(1, kind="select", proposal=2)
        work(2, kind="accept", adoption=2, scope="review")
        work(2, kind="request", proposal=2, check="a", ask="proof")
        parent = self.host.events[1]
        self.host.append(dict(parent["finding"], relation={"challenges": parent["receipt"]}))
        result = self.query(sql="SELECT event FROM entries ORDER BY event")
        self.assertEqual(result["matches"], [dict(event=2), dict(event=5)])
        self.assertEqual(len(result["gaps"]), 2)
        self.assertEqual(self.query(sql="SELECT event,target FROM replies")["matches"],
                         [dict(event=6, target=2)])

    def test_grants_and_untrusted_recipe_references(self):
        old = self.query(name="test", save=True)["reading"]
        typed = self.query(sql=self.sql, key=["event"], save=True, proof="test")["reading"]
        with self.assertRaises(ValueError):
            self.query(name="other", before=old)
        for key in ("actor", "project", "destination", "grant", "generation", "audience"):
            with mock.patch.dict(self.host.view, {key: "other"}), self.assertRaises(ValueError):
                self.replay(old)
        with mock.patch.dict(self.host.view, author=False), self.assertRaises(ValueError):
            self.replay(typed)
        self.host.view["queries"].pop("test")
        for key in (old, typed, "../facts.sqlite"):
            with self.assertRaises(ValueError):
                self.replay(key)
        self.host.deny = True
        with self.assertRaises(ValueError):
            self.query(sql=self.sql)

    def test_invalid_and_unmapped(self):
        self.host.append({"note": projection.WORK + "{}"})
        self.host.append({"note": projection.MARK + "[]"})
        read = self.query(name="test")
        self.assertEqual(len(read["gaps"]), 2)
        self.assertEqual(read["support"]["uses"]["retire"]["goal"]["impact"], "unknown")
        with self.assertRaises(ValueError):
            self.query(at="at:other:0:3", sql=self.sql)
        with self.assertRaises(ValueError):
            self.query(at=f"at:{self.host.project}:0:4", sql=self.sql)
        with self.assertRaises(ValueError):
            self.query(sql="SELECT 1 AS event UNION ALL SELECT 1", key=["event"])
        with self.assertRaises(ValueError):
            self.query(sql="SELECT event FROM events", definitions={"events": "SELECT 1 AS event"})

    def test_invalid_successor_cannot_clear_a_decision(self):
        receipt = self.host.events[0]["receipt"]
        self.host.append(upkeep.finding(dict(OBJECTION, previous=receipt)))
        pin = self.host.head()["pin"]
        summary, answer = upkeep.assess(self.host, dict(reader="query", question="test"), pin, None)
        self.assertTrue(summary["gaps"])
        self.assertEqual(answer["support"]["uses"]["retire"]["goal"]["impact"], "unknown")
        self.assertFalse(answer["matches"])
        detail = basis.handle(self.host, "read", dict(op="inspect-event", event=2, at=pin))
        self.assertEqual(detail["event"], self.host.events[1])
