"""Authorization, incomplete searches and scope boundaries independent of the native driver."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import uuid

import basis
import stewardship as d
import upkeep as u
from test_upkeep import DATE, FACT, OPEN, Store


class Catalog(Store):
    destination = "isolated"
    reporter = "specialist"

    def __init__(self):
        super().__init__()
        self.reviews = []

    def head(self, at=None):
        return dict(actor="reader", pin=at or f"at:demo:{len(self.reviews)}:{len(self.rows)+len(self.reviews)}")

    def read(self, at, keys, **kwargs):
        page = super().read(at, keys, **kwargs)
        page["history"] = [p for p in self.reviews if p["event"] <= int(at.split(":")[-1])
                           and "claim:" + p["change"]["claim"]["id"] in keys]
        return page


class Stewardship(unittest.TestCase):
    def setUp(self):
        self.host = h = Catalog()
        time = patch.object(u, "clock", return_value=DATE)
        self.addCleanup(time.stop)
        self.now = time.start()
        self.obs = u.contribute(h, FACT)["receipt"]
        meaning = dict(FACT, kind="interpretation", refs=[self.obs], conditions=["isolated"],
                       proposition="Startup ambiguous", scope="West", rivals=["late"], check="Check clock")
        self.anchor = u.contribute(h, meaning)["receipt"]

    def edit(self, phrase):
        return dict(op="extend", at=self.host.head()["pin"], receipt=self.anchor, changes=dict(proposition=phrase))

    def prepare(self):
        h = self.host
        left, right = [basis.handle(h, "contribute", self.edit(p))["receipt"] for p in ("early", "late")]
        reg = dict(OPEN, conditions=["isolated"], reader="catalog", refs=[self.anchor])
        self.epoch = u.record_use(h, record=reg)["receipt"]
        self.which = dict(use=h.use_id, premise="isolated", anchor=self.anchor, obligation="first")
        self.grant = dict(id="assignment", reviewer="reader", until=reg["deadline"], obligation="first",
                          premise="isolated", anchor=self.anchor)
        self.owner = dict(registration=self.epoch, binding=u.binding(reg), mandates=[self.grant], audience="team")
        h.stewardship = dict(project=h.project, destination=h.destination, generation="g1", actor="reader",
                             audience="team", uses={h.use_id: self.owner})
        self.spec = dict(self.which, action="settle", proposal=left, branches={left: "accept", right: "reject"},
                         grounds="Startup was early", unknown="Control", next="Check a new trace",
                         request_id=str(uuid.uuid4()), until=self.grant["until"])

    def make(self, **kw):
        h = self.host
        return d.candidate(h, h.head()["pin"], h.stewardship, dict(self.spec, **kw), None)[0]

    def publish(self):
        change = self.make()
        pub = dict(change=change, event=len(self.host.rows)+1, revision=1, reviewer="reader",
                   digest=basis.digest(change), request=self.spec["request_id"])
        self.host.reviews.append(pub)
        return pub

    def test_quick_extension_does_not_copy_authority_or_replay_changes(self):
        h = self.host
        cmd = self.edit("Earlier")
        draft = basis.handle(h, "read", cmd)
        self.assertEqual(draft["record"]["previous"], self.anchor)
        self.assertEqual(draft["record"]["execution"], FACT["execution"])
        self.assertEqual(len(h.rows), 2)
        result = basis.handle(h, "contribute", dict(cmd, confirm=draft["confirm"]))
        self.assertEqual(result["delivery"], "received")
        self.assertEqual(basis.handle(h, "contribute", self.edit("Earlier"))["delivery"], "already_present")
        self.assertRaises(ValueError, basis.handle, h, "read", dict(cmd, submit=True))
        self.assertRaises(ValueError, basis.handle, h, "contribute", self.edit("Startup ambiguous"))
        self.assertRaises(ValueError, basis.handle, h, "read", dict(cmd, changes=dict(authority="mine")))
        changed = self.edit("Later")
        changed["changes"].update(revision="v2")
        self.assertRaises(ValueError, basis.handle, h, "contribute", changed)
        approved = basis.handle(h, "read", changed)
        self.assertIn("revision", approved["changed_bindings"])
        other = deepcopy(changed)
        other["changes"].update(execution=dict(FACT["execution"], attempt="4"))
        self.assertRaises(ValueError, basis.handle, h, "contribute", dict(other, confirm=approved["confirm"]))
        self.assertEqual(len(h.rows), 3)

    def test_permission_and_input_shape(self):
        self.prepare()
        h = self.host
        self.assertEqual(self.make()["inputs"][0]["receipt"], self.spec["proposal"])
        self.assertRaises(ValueError, self.make, branches={self.spec["proposal"]: "accept"})
        self.assertRaises(ValueError, self.make, premise="other")
        self.assertRaises(ValueError, self.make, until="2099-01-01T00:00:00Z")
        for role in ("read", "use", "submit", "contribute"):
            self.assertRaises(ValueError, basis.handle, h, role, dict(op="rule"))
            self.assertRaises(ValueError, basis.handle, h, role, dict(op="recover-rule"))
        self.assertRaises(ValueError, basis.handle, h, "read", dict(op="trace", audit={}))
        with patch.dict(self.owner, mandates=[self.grant, self.grant]):
            self.assertRaises(ValueError, self.make)
        with patch.dict(self.owner, audience="unknown"):
            self.assertRaises(ValueError, self.make)
        new = dict(u.decode(h.rows[-1]), previous=self.epoch, deadline="2099-01-01T00:00:00Z")
        h.dispatch(u.finding(new))
        self.assertRaisesRegex(ValueError, "registration", self.make)

    def test_fork_does_not_clear_a_second_fork_or_assignment_conflict(self):
        self.prepare()
        h = self.host
        for revision in ("2", "3"):
            u.contribute(h, dict(FACT, revision=revision, previous=self.obs))
        page = d.trace(h, subject="registry")
        self.assertEqual({c["anchor"] for c in page["causes"]}, {self.obs, self.anchor})
        self.assertRaises(ValueError, self.make)
        # Raw concurrent registrations can both name the same previous owner receipt.
        previous = u.decode(h.rows[4])
        for name in ("replacement", "other"):
            h.dispatch(u.finding(dict(previous, previous=self.epoch, owner=name)))
        self.assertTrue(any(c["kind"] == "assignment" for c in d.trace(h, use=h.use_id)["causes"]))
        self.assertRaises(ValueError, u.journey, h, h.use_id, h.head()["pin"])
        self.assertTrue(d.agenda(h, uses=[h.use_id])["errors"])

    def test_read_rebuilds_authority_and_original_cutoff(self):
        self.prepare()
        pub = self.publish()

        def checked():
            return d.standing(self.host, **self.which, review=1)["effective"]

        with patch.object(u, "interval", return_value=1):
            self.assertTrue(checked())
            for changed in (dict(event=pub["event"]+1), dict(reviewer="other"), dict(request=str(uuid.uuid4()))):
                with patch.dict(pub, changed):
                    self.assertFalse(checked())
            with patch.dict(pub["change"], reason="Changed original approval"):
                self.assertFalse(checked())
            for changed in (dict(id="revoked"), dict(definition="b"*64)):
                with patch.dict(self.grant, changed):
                    self.assertFalse(checked())
            with patch.dict(self.host.stewardship, generation="g2"):
                self.assertFalse(checked())
            with patch.dict(self.owner["binding"], route="new"):
                self.assertFalse(checked())
            with patch.dict(pub["change"], holds="An ordinary review"):
                self.assertFalse(checked())
            self.now.return_value = "2026-12-30T12:00:01Z"
            self.assertFalse(checked())
        self.now.return_value = DATE
        with patch.object(u, "interval", side_effect=ValueError("missing page")):
            self.assertFalse(checked())

    def test_head_moves_during_explicit_and_implicit_standing_check(self):
        self.prepare()
        self.publish()
        original = self.host.head
        for explicit in (True, False):
            start = original()
            later = dict(start, pin="at:demo:1:12")
            current = [start]

            def advance(*args):
                current[0] = later

            def head(at=None):
                return original(at) if at else current[0]

            with patch.object(self.host, "head", head), patch.object(u, "interval", advance):
                status = d.standing(self.host, **self.which, review=1,
                                    at=start["pin"] if explicit else None)
            self.assertTrue(status["historical"])
            self.assertEqual(status["effective"], explicit)
            self.assertEqual(status["head"], later["pin"])

    def test_incomplete_search_and_outbox_conflict(self):
        self.prepare()
        with patch.object(self.host, "read", side_effect=ValueError("too large")):
            page = d.trace(self.host, subject="registry")
            self.assertEqual(page["causes"], [dict(kind="coverage")])
        pub = self.publish()
        with TemporaryDirectory() as tmp:
            h = self.host
            h.journal = Path(tmp)
            ticket = dict(request=pub["request"], project=h.project, destination=h.destination, actor="reader",
                          reporter=h.reporter, change=pub["change"], at=d.decode(pub)["approved"], digest=pub["digest"])
            d.journal(h, ticket)
            self.assertRaises(FileExistsError, d.journal, h, ticket)
            self.assertEqual(d.recover(h, request=pub["request"])["publication"], pub)
            with patch.dict(pub, digest="different"):
                self.assertRaises(ValueError, d.recover, h, request=pub["request"])
            with patch.object(h, "reporter", "another"):
                self.assertRaises(ValueError, d.recover, h, request=pub["request"])
            self.assertRaises(ValueError, d.recover, h, request="../other")


if __name__ == "__main__":
    unittest.main()
