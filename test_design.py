"""Semantics of design readings. Packed two-store checks live in tests/design_case.py."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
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
    """A completed read may reuse an interpretation. It may not skip a check or carry a request over."""
    setUp = test_participate.Participant.setUp
    write = test_participate.Participant.write
    guard = test_participate.Participant.guard
    add = History.add
    call = History.call
    WORK = ("decoded", "hashed", "rebuilt", "reused")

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
        return [result["progress"][k] for k in self.WORK]

    def test_a_repeat_reuses_the_interpretation_and_still_checks_every_event(self):
        for n in range(8):
            self.point(n, "topic-" + str(n % 3))
        first = self.call()
        cost = first.pop("progress")
        self.assertEqual([cost[k] for k in self.WORK], [8, 8, 1, 0])
        self.assertTrue(cost["retained_bytes"] and cost["hashed_bytes"])
        self.assertEqual((cost["reused_bytes"], cost["checked_bytes"]), (0, 0))
        again = self.call()
        warm = again.pop("progress")
        self.assertEqual(again, first)
        self.assertEqual([warm[k] for k in self.WORK + ("retained_bytes", "writes")], [0, 8, 0, 1, 0, 0])
        self.assertEqual([warm[k] for k in ("reused_bytes", "checked_bytes", "hashed_bytes")],
                         [cost["retained_bytes"], cost["retained_bytes"], cost["hashed_bytes"]])
        clean = design.snapshot(design_scan.Prefix(self.feed, first["at"], self.feed.events), first["at"])
        self.assertEqual(clean["inventory"], first["inventory"])
        # An idea read without a question follows event order. The next page continues the first.
        self.assertEqual([c["event"] for c in self.call(idea="topic-1")["items"]], [2, 5, 8])
        rest = participate.handle(self.guard(view=True), first["next"])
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
        page = participate.handle(self.guard(view=True), new["next"])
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
        self.assertEqual({k: hold["progress"][k] for k in design_scan.COSTS}, dict.fromkeys(design_scan.COSTS, 0))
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


if __name__ == "__main__":
    unittest.main()
