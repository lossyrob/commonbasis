"""Semantics of design readings. Packed two-store checks live in tests/design_case.py."""
from contextlib import ExitStack, closing
import io
import json
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import UUID

import basis
import design
import design_scan
import participate
import test_participate
from investigate import digest, encode
import upkeep


def receipt(n):
    return str(UUID(int=n))


def row(n, idea="storage", *, version=1, previous=None, conditions=None):
    value = dict(kind="observation", subjects=["design/" + str(version), "idea:" + idea],
                 source="history#purpose", revision="1", passage="Keep an original", previous=previous,
                 conditions=conditions or [])
    finding = upkeep.finding(value)
    return dict(receipt=receipt(n), event=n, actor="author", reporter="test", reviews=[], whole_reviewed=False,
                digest=digest(finding), value=upkeep.decode(dict(finding=finding)), finding=None)


def unwritable(directory, blocked=True):
    """Stand in for a private file that declines every kept interpretation."""
    with closing(sqlite3.connect(Path(directory) / "design.sqlite")) as db, db:
        if blocked:
            db.execute("CREATE TRIGGER unwritable BEFORE INSERT ON _readings "
                       "BEGIN SELECT RAISE(ABORT, 'unwritable'); END")
            db.execute("DELETE FROM _readings")
        else:
            db.execute("DROP TRIGGER unwritable")


def capped(path, store=design_scan.p.store):
    """Open a private file that may not grow past its present size. A real page limit, with no portable count."""
    db = store(path)
    if path.name == "design.sqlite":
        db.execute("PRAGMA max_page_count=%d" % db.execute("PRAGMA page_count").fetchone()[0])
    return db


class Batches(unittest.TestCase):
    def test_split_preserves_cutoff_and_rejects_partial_results(self):
        keys = {str(i) for i in range(1025)}
        seen = []

        def read(pin, group, follow):
            self.assertEqual(pin, "cutoff")
            self.assertTrue(follow)
            seen.extend(group)
            self.assertLessEqual(len(group), 512)
            return dict(reports=[dict(event=3), dict(event=len(seen) + 3)], history=[dict(event=1)])

        host = SimpleNamespace(read=read)
        with self.assertRaises(ValueError):
            upkeep.catalog_round(host, "cutoff", keys, set(), {})
        self.assertFalse(seen)
        audit = dict(batch_keys=True)
        result = upkeep.catalog_round(host, "cutoff", keys, set(), audit)
        self.assertEqual(sorted(keys), seen)
        self.assertEqual(len(result["reports"]), 4)
        self.assertEqual(len(result["history"]), 1)
        with self.assertRaises(ValueError):
            upkeep.catalog_round(host, "cutoff", keys, set(range(8192)), audit)
        with patch.object(host, "read", side_effect=[result, ValueError("lost page")]):
            with self.assertRaisesRegex(ValueError, "lost page"):
                upkeep.catalog_round(host, "cutoff", keys, set(), audit)
        with patch.object(host, "read", side_effect=[result, dict(history=[dict(event=1, changed=True)])]):
            with self.assertRaises(ValueError):
                upkeep.catalog_round(host, "cutoff", keys, set(), audit)


class Design(unittest.TestCase):
    def setUp(self):
        self.project = str(UUID(int=526))
        self.pin = "at:" + self.project + ":0:8"
        self.rows = [row(i, "storage-" + str(i)) for i in range(1, 9)]
        self.page = dict(at=self.pin, records=self.rows, forks={}, gaps=[])
        trace = patch.object(design.stewardship, "trace", return_value=self.page)
        self.trace = trace.start()
        self.addCleanup(trace.stop)
        self.guard = SimpleNamespace(host=SimpleNamespace(project=self.project), can=lambda k: k == "catalog",
                                     initial=self.pin, seal=lambda name, data: digest([name, data]),
                                     authenticate=self.authenticate)

    def authenticate(self, name, data, seal):
        if self.guard.seal(name, data) != seal:
            raise ValueError("bad seal")

    def read(self, **kwargs):
        return design.handle(self.guard, dict(op="design", **kwargs))

    def test_empty_denied_and_unsupported(self):
        self.rows.clear()
        result = self.read(sources={"unavailable": None, "new": "v2"})
        self.assertEqual(result["coverage"]["unseen"], ["new", "unavailable"])
        self.assertIn("unavailable originals", result["gaps"])
        self.assertEqual(result["total"], 0)
        self.guard.can = lambda key: False
        with self.assertRaises(ValueError):
            self.read()
        self.trace.assert_called_once()

    def test_coverage_independent_of_rank(self):
        self.rows[-1] = row(8, "rollback", conditions=["by:reader", "commitment:proposal", "role:question"])
        first = self.read()
        self.assertEqual(first["items"][0]["event"], 1)
        last = design.handle(self.guard, first["next"])
        self.assertEqual(last["inventory"], first["inventory"])
        self.assertEqual(last["items"][-1]["event"], 8)
        self.assertIsNone(last["next"])
        question = self.read(question="Does rollback work?")
        self.assertEqual(question["items"][0]["event"], 8)
        self.assertEqual(question["inventory"], first["inventory"])
        target = self.read(idea="rollback", sources={"history#purpose": "2"})
        self.assertEqual(target["items"][0]["original"], "changed")
        self.assertEqual(target["coverage"]["reached"], 8)
        self.assertEqual(target["inventory"], first["inventory"])

    def test_cannot_promote_a_malformed_record(self):
        self.rows[:] = [row(1, version=2), row(2, conditions=["commitment:endorsed"]),
                        row(3, conditions=["role:purpose", "role:decision"]),
                        row(4, conditions=["commitment:deferred", "by:someone"]),
                        row(5, conditions=["role:unknown"])]
        result = self.read()
        self.assertEqual(len(result["gaps"]), 5)
        self.assertTrue(all(r["standing"] == "unsupported" and not r["idea"] for r in result["items"]))
        self.assertEqual(self.read(idea="storage")["total"], 0)

    def test_successor_does_not_resolve_disagreement(self):
        self.rows[:] = [row(1), row(2, previous=receipt(1)), row(3, previous=receipt(1))]
        self.page.update(forks={receipt(1): [receipt(2), receipt(3)]}, gaps=["competing successors"])
        result = self.read(idea="storage")
        self.assertTrue(all(c["standing"] == "fork" for c in result["items"]))
        self.assertEqual(len(result["items"][0]["replies"]), 2)
        self.rows[-1] = row(3, "new", previous=receipt(1))
        self.assertIn("successor changes idea " + receipt(3), self.read()["gaps"])

    def test_same_cutoff_reference_and_changed_source(self):
        initial = self.read()
        same = self.read(before=initial["ref"])
        self.assertFalse(same["changes"]["changed"])
        diff = self.read(before=initial["ref"], sources={"history#purpose": None})
        self.assertEqual(diff["changes"]["changed"], ["sources"])
        with self.assertRaises(ValueError):
            self.read(before=dict(initial["ref"], inventory="altered"))
        self.rows[-1] = row(8, "replacement")
        with self.assertRaises(ValueError):
            self.read(before=initial["ref"])

    def test_claim_review_and_basis_remain_substantive(self):
        reading = dict(last_reviewed=7, change={"basis": "original"}, carried_forward=False)
        page = dict(pin="at:one", guide={"args": ["at:one"]}, records={"a": reading})
        later = dict(page, pin="at:two", guide={"args": ["at:two"]},
                     records={"a": dict(reading, carried_forward=True)})
        self.assertEqual(design.substance(page), design.substance(later))
        for change in (dict(last_reviewed=8), dict(change={"basis": "changed"}), dict(challenges=[1])):
            actual = dict(later, records={"a": dict(reading, **change)})
            self.assertNotEqual(design.substance(page), design.substance(actual))
        self.assertIn("pin", page)
        self.assertIn("carried_forward", reading)

    def test_work_still_rejects_mismatched_native_pins(self):
        work = dict(proposal=1, receipt=receipt(1), links={})
        item = dict(event=1, receipt=receipt(1), basis=self.pin, source="choice",
                    entry=dict(action=dict(kind="proposal", checks=[], intent="Example")))
        page = dict(pin=self.pin, matched=[1], invalid=[], entries=[item], checks={"1": {}})
        self.guard.host.read = lambda *a, **k: dict(page, pin="wrong")
        with self.assertRaisesRegex(ValueError, "workstream coverage"):
            self.read(work=work)
        self.guard.host.read = lambda *a, **k: dict(pin="wrong") if "projection" in k else page
        with self.assertRaisesRegex(ValueError, "wrong projection"):
            self.read(work=work)

    def test_catalog_page_reserves_a_prior_reference(self):
        command = dict(op="design", sources={"s": ""})
        room = design.REQUEST_LIMIT - design.request_size(command, self.project)
        command["sources"]["s"] = "x" * room
        first = design.handle(self.guard, command)
        self.assertEqual(design.handle(self.guard, first["next"])["items"][-1]["event"], 8)
        repeat = design.handle(self.guard, dict(command, before=first["ref"]))
        self.assertFalse(design.handle(self.guard, repeat["next"])["changes"]["changed"])
        command["sources"]["s"] += "x"
        refused = design.handle(self.guard, command)
        self.assertTrue(refused["hold"] and not refused["next"] and not refused["reads"])

    def test_supplied_work_explains_a_gap_without_dispatch(self):
        entry = dict(idea="storage-1", state="served", by="reviewer", source="outside",
                     revision="r2", reason="Other team reported the recovery check.")
        records = [entry, dict(entry, state="misread", reason="That only checked the latest version.")]
        result = self.read(work=dict(reports=records))
        self.assertEqual(result["work"]["reports"], records)
        self.assertNotIn(entry["idea"], result["work"]["unmapped"])
        self.assertIn("storage-8", result["work"]["unmapped"])
        with self.assertRaises(ValueError):
            self.read(work=dict(reports=[dict(entry, state="deferred")]))
        for args in [dict(offset=-1), dict(offset=True), dict(offset=9), dict(path="/tmp/file"),
                     dict(idea=""), dict(work=dict(proposal=1)), dict(sources=["filename"])]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.read(**args)


class History(unittest.TestCase):
    setUp = test_participate.Participant.setUp
    write = test_participate.Participant.write
    guard = test_participate.Participant.guard

    def add(self, finding):
        self.feed.append(finding)
        event = self.feed.events[-1]
        event.update(request=receipt(event["event"]), run="reader", received_at="test")
        return event["receipt"]

    def call(self, **kwargs):
        return participate.handle(self.guard(view=True), dict(dict(op="design", history=True), **kwargs))

    def test_denial_and_bad_inputs_never_start_retention(self):
        path = Path(self.feed.view["directory"]) / "design.sqlite"
        with self.assertRaises(ValueError):
            participate.handle(self.guard(), dict(op="design", history=True))
        for bad in (dict(history=1), dict(cursor="500"), dict(path="x"), dict(remaining=0)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.call(**bad)
        self.assertFalse(path.exists())

    def test_history_command_reserves_recheck_and_both_kinds_of_next(self):
        for _ in range(501):
            self.add(basis.plain("Design a release"))
        command = dict(op="design", history=True, sources={"s": ""})
        room = design.REQUEST_LIMIT - design.request_size(command, self.feed.project)
        for n in (room+1, 131061-len(encode(command)), design.REQUEST_LIMIT-len(encode(command))):
            rejected = self.call(sources={"s": "a"*n})
            self.assertTrue(rejected["hold"] and "Split" in rejected["gaps"][0])
            self.assertFalse(rejected["reads"] or rejected["next"] or "recheck" in rejected)
        self.assertFalse((Path(self.feed.view["directory"]) / "design.sqlite").exists())
        first = self.call(sources={"s": "é"*(room//2) + "x"*(room%2)})
        self.assertEqual(first["progress"]["remaining"], 1)
        step = first["next"]
        for key in ("next", "recheck", "next", "recheck"):
            self.assertLessEqual(len(encode(step)), design.REQUEST_LIMIT)
            result = participate.handle(self.guard(view=True), step)
            self.assertEqual(result["total"], 501)
            step = result[key]

    def test_empty_then_partial_then_lost_page(self):
        initial = self.call()
        self.assertEqual(initial["coverage"]["reached"], 0)
        self.assertTrue(initial["gaps"])
        for _ in range(502):
            self.add(basis.plain("Design a release"))
        first = self.call()
        self.assertTrue(first["hold"])
        self.assertNotIn("ref", first)
        self.assertEqual(first["progress"]["remaining"], 2)
        native = self.feed.native

        def incomplete(*args):
            page = native(*args)
            if page["after"] == 500:
                page["events"] = page["events"][:-1]
            return page

        with patch.object(self.feed, "native", side_effect=incomplete):
            failed = self.call()
        self.assertTrue(failed["hold"] and failed["progress"]["failed"])
        self.assertEqual(failed["progress"]["through"], 500)
        self.assertIsNone(failed["next"])
        self.assertNotIn("inventory", failed)
        resumed = participate.handle(self.guard(view=True), failed["retry"])
        self.assertEqual(resumed["progress"]["added"], 2)
        self.assertEqual(resumed["coverage"]["reached"], 502)
        self.assertFalse(resumed["gaps"])
        self.assertEqual(self.call(before=resumed["ref"])["changes"]["changed"], [])
        with self.assertRaises(ValueError):
            participate.handle(self.guard(view=True), dict(op="design", before=resumed["ref"]))

    def test_changed_authority_or_cached_bytes_cannot_yield_an_answer(self):
        self.add(basis.plain("Design a release"))
        self.add(basis.plain("Another design"))
        self.assertEqual(self.call()["total"], 2)
        with self.assertRaises(ValueError):
            participate.handle(self.guard(view=True, secret="e"*64), dict(op="design", history=True))
        path = Path(self.feed.view["directory"]) / "design.sqlite"
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("DELETE FROM events WHERE event=1")
        with self.assertRaisesRegex(ValueError, "damaged"):
            self.call()

    def test_revocation_during_fetch_does_not_commit_the_page(self):
        self.add(basis.plain("Design a release"))
        guard = self.guard(view=True)
        native = self.feed.native

        def revoked(*args):
            page = native(*args)
            self.write(self.access, dict(guard.grant, until="2001-01-01T00:00:00Z"))
            return page

        with patch.object(self.feed, "native", side_effect=revoked), self.assertRaises(ValueError):
            participate.handle(guard, dict(op="design", history=True))
        self.assertEqual(self.call()["progress"]["added"], 1)

    def test_oversized_native_page_resizes_at_same_pin(self):
        self.add(basis.plain("Design a release"))
        native = self.feed.native
        attempts = []

        def bounded(op, flag, limit, *args):
            attempts.append((limit, args))
            if limit == "500":
                raise basis.OversizedResponse()
            return native(op, flag, "500", *args)

        with patch.object(self.feed, "native", side_effect=bounded):
            self.assertEqual(self.call()["total"], 1)
        self.assertEqual([n for n, _ in attempts], ["500", "250"])
        self.assertEqual(attempts[0][1], attempts[1][1])

    def test_deep_links_and_unrelated_receipt(self):
        first = self.add(basis.plain("Design review"))
        rid = first
        for n in range(14):
            rid = self.add(upkeep.finding(dict(kind="observation", source="entry"+str(n), revision="r1",
                                               passage="See the earlier point", subjects=["p"+str(n)], refs=[rid])))
        unrelated = self.add(basis.plain("Release the fixture."))
        last = self.call(receipt=rid)
        self.assertFalse(last["gaps"])
        self.assertEqual(last["coverage"]["reached"], 15)
        self.assertEqual(last["original"]["receipt"], rid)
        with self.assertRaises(ValueError):
            self.call(receipt=unrelated)
        self.add(basis.finding(upkeep.MARK + "bad", upkeep.SOURCE, "bad"))
        self.assertIn("unreadable history event 17", self.call()["gaps"])

    def test_new_inputs_can_lead_to_a_different_claim_repeatedly(self):
        events = []
        revision = 0
        for n in range(1, 7):
            events.append(dict(kind="receipt", actor="one", project=self.feed.project,
                               event=len(events)+1, receipt=receipt(n), run="test", received_at="test",
                               request=receipt(n), finding=basis.plain("Design" if n == 1 else "Another input")))
            if n == 1:
                continue
            for k in (n-1, n):
                revision += 1
                change = dict(claim=dict(id="review-" + str(n)), holds="Check",
                              inputs=[dict(receipt=receipt(k))])
                events.append(dict(kind="publication", revision=revision, event=len(events)+1,
                                   reviewer="one", change=change))
        pin = f"at:{self.feed.project}:{revision}:{len(events)}"
        prefix = design_scan.Prefix(self.feed, pin, events)
        result = design.snapshot(prefix, pin)
        self.assertEqual(set(result["cards"]), {receipt(i) for i in range(1, 7)})
        self.assertFalse(result["gaps"])


class Kept(unittest.TestCase):
    """A completed read may reuse an interpretation. It may not skip a check, keep a request or change a response."""
    setUp = test_participate.Participant.setUp
    write = test_participate.Participant.write
    guard = test_participate.Participant.guard
    add = History.add
    WORK = ("decoded", "hashed", "rebuilt", "reused")
    PROGRESS = {"through", "remaining", "added", "writes", "continuity", "continuity_bytes"}

    def send(self, command):
        self.last = participate.handle(self.guard(view=True), command)
        return self.last

    def call(self, **kwargs):
        return self.send(dict(dict(op="design", history=True), **kwargs))

    def point(self, n, idea="topic"):
        return self.add(upkeep.finding(dict(kind="observation", subjects=["design/1", "idea:" + idea],
                                            source="note/" + str(n), revision="r1",
                                            passage="Design point " + str(n))))

    def earlier(self, pin, **kwargs):
        """The fixture reports only its head. Let it confirm one earlier cutoff."""
        head = self.feed.head
        with patch.object(self.feed, "head", lambda at=None: dict(head(), pin=at or head()["pin"])):
            return self.call(at=pin, **kwargs)

    def store(self):
        return closing(sqlite3.connect(Path(self.feed.view["directory"]) / "design.sqlite"))

    def kept(self):
        with self.store() as db:
            if not db.execute("SELECT 1 FROM sqlite_master WHERE name='_readings'").fetchall():
                return []
            return [pin for pin, in db.execute("SELECT pin FROM _readings ORDER BY through")]

    def work(self, result):
        """Local work of the latest request. The host reports it beside the response, never in it."""
        self.assertIs(result, self.last)
        return [self.feed.history_cost[k] for k in self.WORK]

    def beside(self, name):
        """Answer each request from this view and from a second private one, which stays selected."""
        home, other = self.feed.view["directory"], self.root / name
        other.mkdir(mode=0o700)
        work = []

        def both(hinder=ExitStack, **kwargs):
            replies = []
            for directory, context in ((home, ExitStack), (str(other), hinder)):
                self.feed.view["directory"] = directory
                with context():
                    replies.append(self.call(**kwargs))
                cost = self.feed.history_cost
                work.append(tuple(cost[k] for k in ("rebuilt", "reused", "retained_writes", "unsaved")))
            # A save that fails must not change one byte of a response.
            self.assertEqual(*map(encode, replies))
            return replies[0]

        return both, work, other

    def test_a_repeat_reuses_the_interpretation_and_still_checks_every_event(self):
        for n in range(8):
            self.point(n, "topic-" + str(n % 3))
        first = self.call()
        cost = dict(self.feed.history_cost)
        self.assertEqual(self.work(first), [8, 8, 1, 0])
        self.assertTrue(cost["retained_bytes"] and cost["hashed_bytes"])
        self.assertEqual([cost[k] for k in ("reused_bytes", "checked_bytes", "retained_writes")], [0, 0, 1])
        again = self.call()
        warm = self.feed.history_cost
        self.assertEqual([warm[k] for k in self.WORK + ("retained_bytes", "retained_writes")], [0, 8, 0, 1, 0, 0])
        self.assertEqual([warm[k] for k in ("reused_bytes", "checked_bytes", "hashed_bytes")],
                         [cost["retained_bytes"], cost["retained_bytes"], cost["hashed_bytes"]])
        # A response reports its page as before and none of this local work.
        self.assertEqual(set(first.pop("progress")), self.PROGRESS)
        self.assertEqual(again.pop("progress"), dict(through=8, remaining=0, added=0, writes=0, continuity=1,
                                                     continuity_bytes=0))
        self.assertEqual(again, first)
        clean = design.snapshot(design_scan.Prefix(self.feed, first["at"], self.feed.events), first["at"])
        self.assertEqual(clean["inventory"], first["inventory"])
        # An idea read without a question follows event order. The next page continues the first.
        self.assertEqual([c["event"] for c in self.call(idea="topic-1")["items"]], [2, 5, 8])
        rest = self.send(first["next"])
        self.assertEqual(self.work(rest), [0, 8, 0, 1])
        self.assertEqual([c["event"] for c in first["items"] + rest["items"]], list(range(1, 9)))

    def test_request_inputs_never_enter_the_kept_interpretation(self):
        self.point(1)
        first = self.call(sources={"note/1": None})
        self.assertEqual((first["gaps"], first["items"][0]["original"]), (["unavailable originals"], "unavailable"))
        plain = self.call()
        self.assertEqual(self.work(plain), [0, 1, 0, 1])
        self.assertEqual((plain["gaps"], plain["items"][0]["original"]), ([], "unchecked"))
        changed = self.call(sources={"note/1": "r2"}, before=plain["ref"])
        self.assertEqual(self.work(changed), [0, 1, 0, 2])
        self.assertEqual(changed["items"][0]["original"], "changed")
        self.assertEqual(changed["coverage"]["changed"], [changed["items"][0]["receipt"]])
        self.assertEqual((changed["changes"]["changed"], changed["inventory"]), (["sources"], plain["inventory"]))
        self.assertEqual(self.call(sources={"note/1": "r1"})["items"][0]["original"], "same label")
        self.assertEqual(self.call()["gaps"], [])

    def test_growth_rebuilds_once_and_the_earlier_cutoff_stays_readable(self):
        for n in range(7):
            self.point(n)
        old = self.call()
        self.point(7)
        new = self.call(before=old["ref"])
        self.assertEqual(self.work(new), [8, 8, 1, 1])
        self.assertEqual(len(new["changes"]["added"]), 1)
        page = self.send(new["next"])
        self.assertEqual(self.work(page), [0, 8, 0, 2])
        self.assertEqual(page["changes"], new["changes"])
        past = self.earlier(old["at"])
        self.assertEqual(self.work(past), [0, 8, 0, 1])
        self.assertEqual((past["later"], past["inventory"], past["items"]),
                         (new["at"], old["inventory"], old["items"]))

    def test_damage_anywhere_in_retained_history_refuses_before_any_reuse(self):
        for n in range(9):
            self.point(n)
        early = self.call()
        for n in range(9, 12):
            self.point(n)
        self.assertEqual(self.call()["total"], 12)

        def refused(event, read):
            with self.store() as db, db:
                raw, = db.execute("SELECT raw FROM events WHERE event=?", (event,)).fetchone()
                self.assertIn("Design point", raw)
                db.execute("UPDATE events SET raw=? WHERE event=?",
                           (raw.replace("Design point", "design point"), event))
            with self.assertRaisesRegex(ValueError, "damaged"):
                read()
            with self.store() as db, db:
                db.execute("UPDATE events SET raw=? WHERE event=?", (raw, event))

        # Event 11 follows the earlier cutoff and is the boundary of neither read.
        # Event 2 precedes both cutoffs and is on neither requested page.
        refused(11, lambda: self.earlier(early["at"]))
        refused(11, lambda: self.call(offset=6))
        refused(2, lambda: self.earlier(early["at"], offset=6))
        refused(2, lambda: self.call(offset=6))
        self.assertEqual(self.earlier(early["at"])["inventory"], early["inventory"])

    def test_recoded_event_text_is_refused_even_if_it_decodes_the_same(self):
        self.point(0)
        self.assertEqual(self.call()["total"], 1)
        with self.store() as db, db:
            raw, = db.execute("SELECT raw FROM events").fetchone()
            spaced = json.dumps(json.loads(raw), indent=1)
            self.assertEqual(json.loads(spaced), json.loads(raw))
            db.execute("UPDATE events SET raw=?", (spaced,))
        with self.assertRaisesRegex(ValueError, "damaged"):
            self.call()

    def test_a_kept_interpretation_must_authenticate_while_absence_only_rebuilds(self):
        for n in range(3):
            self.point(n)
        inventory = self.call()["inventory"]
        with self.store() as db:
            (pin, through, runtime, seal, body), = db.execute("SELECT pin, through, runtime, seal, body FROM _readings")
        self.assertEqual((through, runtime), (3, design_scan.RUNTIME))

        def put(**columns):
            with self.store() as db, db:
                for name, value in columns.items():
                    db.execute("UPDATE _readings SET " + name + "=?", (value,))

        for change in (dict(body=body.replace("Design point 1", "Design point 9")), dict(body=body + " "),
                       dict(seal="0" * 64), dict(seal=None), dict(pin=None), dict(pin=pin + "0"),
                       dict(through=1), dict(through=99)):
            with self.subTest(change=sorted(change)):
                put(**change)
                with self.assertRaisesRegex(ValueError, "damaged"):
                    self.call()
                put(pin=pin, through=through, seal=seal, body=body)
        self.assertEqual(self.work(self.call()), [0, 3, 0, 1])
        # A legitimate absence or another runtime rebuilds and says so.
        with self.store() as db, db:
            db.execute("DELETE FROM _readings")
        rebuilt = self.call()
        self.assertEqual((rebuilt["inventory"], self.work(rebuilt)), (inventory, [3, 3, 1, 0]))
        with patch.object(design_scan, "RUNTIME", "another runtime"):
            other = self.call()
        self.assertEqual((other["inventory"], self.work(other)), (inventory, [3, 3, 1, 0]))
        with self.store() as db:
            self.assertEqual(db.execute("SELECT pin, runtime FROM _readings").fetchall(), [(pin, "another runtime")])
        self.assertEqual(self.work(self.call()), [3, 3, 1, 0])
        self.assertEqual(self.work(self.call()), [0, 3, 0, 1])

    def test_every_kept_interpretation_is_checked_even_when_this_read_does_not_need_it(self):
        self.point(0)
        early = self.call()
        self.point(1)
        late = self.call()
        self.assertEqual(self.kept(), [early["at"], late["at"]])
        with self.store() as db, db:
            body, = db.execute("SELECT body FROM _readings WHERE pin=?", (early["at"],)).fetchone()
            db.execute("UPDATE _readings SET body=? WHERE pin=?", (body + " ", early["at"]))
        with self.assertRaisesRegex(ValueError, "damaged"):
            self.call()
        with self.store() as db, db:
            db.execute("UPDATE _readings SET body=? WHERE pin=?", (body, early["at"]))
        self.assertEqual(self.work(self.call()), [0, 2, 0, 1])

    def test_two_cutoffs_stay_and_a_named_earlier_reference_survives(self):
        self.point(0)
        a = self.call()
        self.point(1)
        b = self.call(before=a["ref"])
        self.assertEqual(self.kept(), [a["at"], b["at"]])
        self.point(2)
        c = self.call(before=a["ref"])
        self.assertEqual((self.work(c), self.kept()), ([3, 3, 1, 1], [a["at"], c["at"]]))
        self.point(3)
        d = self.call()
        self.assertEqual(self.kept(), [c["at"], d["at"]])
        again = self.earlier(a["at"])
        self.assertEqual((again["inventory"], self.work(again)), (a["inventory"], [1, 4, 1, 0]))
        self.assertEqual(self.kept(), [a["at"], d["at"]])

    def test_an_incomplete_read_keeps_nothing_and_reports_no_local_work(self):
        for _ in range(501):
            self.add(basis.plain("Design a release"))
        hold = self.call()
        self.assertTrue(hold["hold"])
        self.assertEqual(set(hold["progress"]), self.PROGRESS)
        self.assertEqual(self.feed.history_cost, dict.fromkeys(design_scan.COSTS, 0))
        self.assertEqual(self.kept(), [])

    def test_authority_revoked_before_saving_keeps_nothing(self):
        self.point(0)
        guard = self.guard(view=True)
        build = design.snapshot

        def revoke(prefix, pin):
            value = build(prefix, pin)
            self.write(self.access, dict(guard.grant, until="2001-01-01T00:00:00Z"))
            return value

        with patch.object(design, "snapshot", revoke), self.assertRaises(ValueError):
            participate.handle(guard, dict(op="design", history=True))
        self.assertEqual(self.kept(), [])
        self.assertEqual(self.work(self.call()), [1, 1, 1, 0])

    def test_a_request_that_fails_after_the_rebuild_still_leaves_a_reusable_interpretation(self):
        # The kept value never depends on the request, so a later request error does not undo it.
        self.point(0)
        with self.assertRaisesRegex(ValueError, "page outside"):
            self.call(offset=6)
        self.assertEqual(len(self.kept()), 1)
        self.assertEqual(self.work(self.call()), [0, 1, 0, 1])

    def test_a_warm_receipt_read_decodes_that_one_original(self):
        rid = self.point(0)
        self.point(1)
        self.call()
        opened = self.call(receipt=rid)
        self.assertEqual(self.work(opened), [1, 2, 0, 1])
        self.assertEqual(opened["original"], self.feed.events[0])

    def test_keeping_an_interpretation_never_changes_a_response(self):
        """Every byte of every response matches a reader that keeps nothing and rebuilds each time."""
        kept, bare = self.feed.view["directory"], self.root / "bare"
        bare.mkdir(mode=0o700)
        head, work = self.feed.head, []

        def both(**kwargs):
            replies = []
            for directory, keeping in ((kept, True), (str(bare), False)):
                self.feed.view["directory"] = directory
                with ExitStack() as stack:
                    stack.enter_context(patch.object(
                        self.feed, "head", lambda at=None: dict(head(), pin=at or head()["pin"])))
                    if not keeping:
                        stack.enter_context(patch.object(design_scan.History, "retain", lambda *args: None))
                    replies.append(self.call(**kwargs))
                cost = self.feed.history_cost
                work.append((cost["rebuilt"], cost["reused"], cost["retained_writes"]))
            self.assertEqual(*map(encode, replies))
            self.assertEqual(set(replies[0]["progress"]), self.PROGRESS)
            return replies[0]

        for n in range(7):
            self.point(n, "topic-" + str(n % 2))
        first = both()
        both()
        both(offset=6)
        rid = first["items"][0]["receipt"]
        both(receipt=rid)
        self.point(7)
        self.point(8)
        both(before=first["ref"])
        both(before=first["ref"], offset=6)
        both(at=first["at"])
        both(at=first["at"], receipt=rid)
        # The keeping reader wrote private rows and reused what it kept. No response shows either,
        # so no count in a response can grow a digit because an interpretation was kept.
        self.assertEqual(work[0::2], [(1, 0, 1), (0, 1, 0), (0, 1, 0), (0, 1, 0),
                                      (1, 1, 1), (0, 2, 0), (0, 1, 0), (0, 1, 0)])
        self.assertEqual(work[1::2], [(1, 0, 0), (1, 0, 0), (1, 0, 0), (1, 0, 0),
                                      (2, 0, 0), (2, 0, 0), (1, 0, 0), (1, 0, 0)])

    def test_a_declined_save_costs_no_answer_and_leaves_nothing_to_reuse(self):
        """While the private file declines every kept interpretation, each read answers as one that keeps does."""
        both, work, declined = self.beside("declined")
        rid = self.point(0)
        self.point(1)
        first = both()
        unwritable(declined)
        # A completed cutoff, an original receipt and a new head after one arrival.
        both()
        both(receipt=rid)
        self.point(2)
        grown = both(before=first["ref"])
        # The arrival was committed. Nothing was saved, so each read reconstructed again
        # and none reused an interpretation that was never kept.
        self.assertEqual((grown["progress"]["added"], self.kept()), (1, []))
        unwritable(declined, False)
        # The next read saves again, and the one after reuses what it saved.
        both()
        last = both()
        self.assertEqual(self.kept(), [last["at"]])
        self.assertEqual(work[0::2], [(1, 0, 1, 0), (0, 1, 0, 0), (0, 1, 0, 0),
                                      (1, 1, 1, 0), (0, 1, 0, 0), (0, 1, 0, 0)])
        self.assertEqual(work[1::2], [(1, 0, 1, 0), (1, 0, 0, 1), (1, 0, 0, 1),
                                      (2, 0, 0, 2), (1, 0, 1, 0), (0, 1, 0, 0)])

    def test_a_full_private_file_costs_no_answer_and_recovers_once_it_has_room(self):
        """The page of a new event is committed, its interpretation finds no room, and the read still answers."""
        both, work, _ = self.beside("full")
        retain = design_scan.History.retain

        def full(*args):
            # Only the save meets the limit: the file may not grow past the size the committed page left it.
            with patch.object(design_scan.p, "store", capped):
                return retain(*args)

        def no_room():
            return patch.object(design_scan.History, "retain", full)

        rid = self.add(basis.plain("design quota trial"))
        first = both(no_room, receipt=rid)
        both(no_room, receipt=rid)
        self.assertEqual((first["progress"]["added"], self.kept()), (1, []))
        # With room again the next read saves, and the one after reuses what it saved.
        both(receipt=rid)
        last = both(receipt=rid)
        self.assertEqual(self.kept(), [last["at"]])
        self.assertEqual(work[0::2], [(1, 0, 1, 0), (0, 1, 0, 0), (0, 1, 0, 0), (0, 1, 0, 0)])
        self.assertEqual(work[1::2], [(1, 0, 0, 1), (1, 0, 0, 1), (1, 0, 1, 0), (0, 1, 0, 0)])

    def test_a_failed_save_excuses_no_other_failure(self):
        """Only keeping is optional. While it fails, authority, view, history and page commits are still required."""
        self.point(0)
        self.point(1)
        inventory = self.call()["inventory"]
        unwritable(self.feed.view["directory"])
        unsaved = self.call()
        self.assertEqual((unsaved["inventory"], self.work(unsaved), self.feed.history_cost["unsaved"]),
                         (inventory, [2, 2, 1, 0], 1))
        guard = self.guard(view=True)
        build = design.snapshot

        def revoke(prefix, pin):
            value = build(prefix, pin)
            self.write(self.access, dict(guard.grant, until="2001-01-01T00:00:00Z"))
            return value

        def move(prefix, pin):
            value = build(prefix, pin)
            self.feed.view["generation"] = "2"
            return value

        # The save fails first each time. A revoked grant and a changed view still refuse the read.
        with patch.object(design, "snapshot", revoke), self.assertRaisesRegex(ValueError, "external grant"):
            participate.handle(guard, dict(op="design", history=True))
        with patch.object(design, "snapshot", move), self.assertRaisesRegex(ValueError, "grant changed"):
            self.call()
        self.feed.view["generation"] = "1"
        # Damaged history is refused before any save.
        with self.store() as db, db:
            raw, = db.execute("SELECT raw FROM events WHERE event=1").fetchone()
            db.execute("UPDATE events SET raw=? WHERE event=1", (raw.replace("Design point", "design point"),))
        with self.assertRaisesRegex(ValueError, "damaged"):
            self.call()
        with self.store() as db, db:
            db.execute("UPDATE events SET raw=? WHERE event=1", (raw,))
        # A storage error in a required read is no failed save.
        with self.store() as db, db:
            db.execute("ALTER TABLE events RENAME TO elsewhere")
        with self.assertRaises(sqlite3.OperationalError):
            self.call()
        with self.store() as db, db:
            db.execute("ALTER TABLE elsewhere RENAME TO events")
        # A full file excuses the save and nothing else. A page that finds no room holds
        # as a failed page, and no failed save is counted for it.
        self.add(basis.plain("design " + "." * 100000))
        with patch.object(design_scan.p, "store", capped):
            hold = self.call()
        self.assertTrue(hold["hold"] and hold["progress"]["failed"])
        self.assertEqual((hold["progress"]["through"], "inventory" in hold), (2, False))
        self.assertEqual(self.feed.history_cost, dict.fromkeys(design_scan.COSTS, 0))
        done = self.send(hold["retry"])
        self.assertEqual((done["progress"]["added"], self.work(done), self.feed.history_cost["unsaved"]),
                         (1, [3, 3, 1, 0], 1))
        self.assertEqual(self.kept(), [])

        def lose(prefix, pin):
            value = build(prefix, pin)
            with self.store() as db, db:
                db.execute("DROP TABLE _state")
                db.execute("CREATE TABLE _state(elsewhere)")
            return value

        # Only a step that writes is excused. A checkpoint the save cannot read stops the read.
        with patch.object(design, "snapshot", lose), self.assertRaises(sqlite3.OperationalError):
            self.call()


class Limit(unittest.TestCase):
    """Reporting cost never decides whether an answer fits. Check the actual result limit from both sides."""
    setUp = test_participate.Participant.setUp
    write = test_participate.Participant.write
    guard = test_participate.Participant.guard
    add = History.add
    WIDTH = 16384

    def entry(self, command, *flags):
        """Send one request through the registered entry. Return its exit status and the exact line written."""
        request = encode(command)
        # Keep every request the same length so that `request_bytes` keeps its width.
        request += b" " * (self.WIDTH - len(request))
        self.assertEqual(len(request), self.WIDTH)
        # Each request has its own process. Start this one without an earlier request's work.
        vars(self.feed).pop("history_cost", None)
        written = io.BytesIO()
        with ExitStack() as stack:
            for context in (patch.object(participate, "Guard", lambda path: self.guard(view=True)),
                            patch.object(participate, "monotonic", return_value=0),
                            patch.object(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(request))),
                            patch.object(sys, "stdout", SimpleNamespace(buffer=written))):
                stack.enter_context(context)
            status = 0
            try:
                participate.main(["--profile", str(self.path), *flags])
            except SystemExit as stop:
                status = stop.code
        line = written.getvalue()
        self.assertEqual(line[-1:], b"\n")
        return status, line[:-1]

    def reader(self):
        """One plain finding so large that reading its original nearly fills a result."""
        rid = self.add(basis.plain("design " + "." * 4190000))

        def request(pad):
            # A response repeats the sources once. One more byte of padding is one more byte of result.
            return dict(op="design", history=True, receipt=rid, sources={"pad": "x" * pad})

        return request, lambda pad, *flags: self.entry(request(pad), *flags)

    def view(self, name):
        """Give the next read a new private directory, so that it starts from nothing."""
        directory = self.root / name
        directory.mkdir(mode=0o700)
        self.feed.view["directory"] = str(directory)

    def test_an_answer_that_exactly_fills_a_result_is_returned_and_one_byte_more_is_refused(self):
        request, ask = self.reader()
        # The first read fetches the event and keeps its interpretation. The rest reuse it.
        self.assertEqual(ask(1)[0], 0)
        status, line = ask(1)
        probe = json.loads(line)
        # Size the answer in the form it had before interpretations were kept.
        plain = dict(probe, progress={k: probe["progress"][k] for k in Kept.PROGRESS})
        room = basis.CAP - len(encode(plain))
        self.assertTrue(status == 0 and 0 < room < self.WIDTH - 1024, (status, room))
        status, exact = ask(1 + room)
        self.assertEqual((status, len(exact)), (0, basis.CAP))
        answer = json.loads(exact)
        # Compare large values directly. A failed comparison should not try to print them.
        self.assertTrue(answer["original"] == self.feed.events[0])
        # Nothing was dropped to make room. The page progress, a reference that
        # authenticates and the one follow-up are all there.
        self.assertEqual(answer["progress"], dict(through=1, remaining=0, added=0, writes=0, continuity=1,
                                                  continuity_bytes=0))
        ref = answer["ref"]
        self.guard(view=True).authenticate("design", {k: v for k, v in ref.items() if k != "seal"}, ref["seal"])
        self.assertEqual(answer["recheck"], dict(request(1 + room), before=ref))
        self.assertEqual((answer["reads"], answer["next"]), ([], None))
        status, refusal = ask(2 + room)
        self.assertEqual((status, set(json.loads(refusal))), (1, {"hold", "reasons"}))
        # Measuring changes neither outcome nor the result. Its local work is left out here, not zeroed.
        status, line = ask(1 + room, "--measure")
        measured = json.loads(line)
        self.assertTrue(status == 0 and encode(measured["result"]) == exact)
        self.assertEqual(measured["work"]["response_bytes"], basis.CAP)
        self.assertNotIn("history", measured["work"])
        self.assertEqual(ask(2 + room, "--measure"), (1, refusal))

    def test_a_read_that_keeps_its_interpretation_fills_a_result_exactly_like_one_that_keeps_nothing(self):
        _, ask = self.reader()

        def first(name, pad):
            """The first read from a new private directory fetches the event and rebuilds."""
            self.view(name)
            status, line = ask(pad)
            return status, line, self.feed.history_cost

        with patch.object(design_scan.History, "retain", lambda *args: None):
            status, plain, cost = first("keeps-nothing", 1)
        self.assertEqual((status, cost["rebuilt"], cost["retained_writes"]), (0, 1, 0))
        room = basis.CAP - len(plain)
        self.assertTrue(0 < room < self.WIDTH - 1024, room)
        status, exact, cost = first("exact", 1 + room)
        self.assertEqual((status, len(exact)), (0, basis.CAP))
        # This read wrote a private row to keep its interpretation. Its response counts only its page,
        # so that row cannot add a digit to `writes` and cost the answer its place.
        self.assertEqual((cost["rebuilt"], cost["retained_writes"]), (1, 1))
        progress = json.loads(exact)["progress"]
        self.assertEqual(progress, json.loads(plain)["progress"])
        self.assertEqual((progress["added"], progress["continuity"]), (1, 0))
        self.assertEqual(first("over", 2 + room)[0], 1)

    def test_a_read_that_cannot_save_its_interpretation_still_fills_a_result_exactly(self):
        _, ask = self.reader()
        self.assertEqual(ask(1)[0], 0)
        status, kept = ask(1)
        room = basis.CAP - len(kept)
        self.assertTrue(status == 0 and 0 < room < self.WIDTH - 1024, (status, room))
        unwritable(self.feed.view["directory"])
        status, exact = ask(1 + room)
        cost = self.feed.history_cost
        self.assertEqual((status, len(exact)), (0, basis.CAP))
        self.assertEqual([cost[k] for k in ("rebuilt", "reused", "retained_writes", "unsaved")], [1, 0, 0, 1])
        self.assertEqual(ask(2 + room)[0], 1)
        # The failed save is counted beside the response, which is the one a kept interpretation gives.
        status, line = ask(1, "--measure")
        measured = json.loads(line)
        self.assertEqual((status, measured["work"]["history"]["unsaved"]), (0, 1))
        self.assertTrue(encode(measured["result"]) == kept)

    def test_a_cost_report_is_left_out_where_it_would_cost_the_measured_line_its_transport(self):
        _, ask = self.reader()
        self.assertEqual(ask(1)[0], 0)
        status, line = ask(1, "--measure")
        probe = json.loads(line)
        work = dict(probe["work"])
        local = work.pop("history")
        self.assertEqual((status, [local[k] for k in Kept.WORK]), (0, [1, 1, 0, 1]))
        bare = len(encode(dict(result=probe["result"], work=work)))
        self.assertLess(bare, len(line))
        # One more byte of padding is one more byte of output while every count keeps its width.
        last = basis.CAP - len(line)
        status, line = ask(last, "--measure")
        self.assertEqual((status, len(line) + 1), (0, basis.CAP))
        self.assertEqual(json.loads(line)["work"]["history"], local)
        status, line = ask(last + 1, "--measure")
        self.assertEqual((status, len(line)), (0, bare + last))
        reply = json.loads(line)
        self.assertNotIn("history", reply["work"])
        self.assertTrue(encode(reply["result"]) == ask(last + 1)[1])

    def test_a_missing_cost_report_is_never_a_zero(self):
        status, line = self.entry(dict(op="consult", question="What should we check?"), "--measure")
        # No history was read. Nothing was measured, so nothing is reported.
        self.assertEqual((status, "history" in json.loads(line)["work"]), (0, False))
        for _ in range(501):
            self.add(basis.plain("Design a release"))
        status, line = self.entry(dict(op="design", history=True), "--measure")
        hold = json.loads(line)
        # An unfinished prefix was measured and did no local work. These zeros are counts.
        self.assertEqual((status, hold["result"]["hold"]), (0, True))
        self.assertEqual(hold["work"]["history"], dict.fromkeys(design_scan.COSTS, 0))
        status, line = self.entry(hold["result"]["next"], "--measure")
        done = json.loads(line)
        self.assertEqual((status, [done["work"]["history"][k] for k in Kept.WORK]), (0, [501, 501, 1, 0]))
        self.assertEqual(set(done["result"]["progress"]), Kept.PROGRESS)


if __name__ == "__main__":
    unittest.main()
