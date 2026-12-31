"""Focused denial, paging and successor tests. Run tests/consultation_case.py for actual stores."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock
import uuid

import consultation
import participant_setup as setup
import participate
import test_participate
from investigate import digest, encode


class Setup(unittest.TestCase):
    setUp = test_participate.Participant.setUp
    write = test_participate.Participant.write
    guard = test_participate.Participant.guard

    def inputs(self):
        return dict({k: self.base[k] for k in setup.REQUIRED.split()}, until=self.given["until"],
                    entry=dict(standing=[dict(source="README.md", revision="v1")]))

    def test_approval_checks_exact_private_inputs(self):
        profile = self.root / "route" / "profile"
        request = self.inputs()
        summary = setup.proposal(profile, request, None)
        self.assertEqual(summary["profile"]["permissions"], ["catalog"])
        self.assertNotIn("secret", summary["profile"])
        self.assertFalse((profile.parent / "approval.json").exists())
        self.program.write_bytes(b"different program")
        with self.assertRaises(ValueError):
            setup.authorize(profile, summary["approve"])
        self.program.write_bytes(b"fixture")
        self.write(profile, dict(setup.read(str(profile)), audience="wider"))
        with self.assertRaises(ValueError):
            setup.authorize(profile, summary["approve"])
        self.assertFalse((profile.parent / "approval.json").exists())
        with self.assertRaises(FileExistsError):
            setup.proposal(profile, request, None)

    def test_upgrade_preserves_channel_and_requires_authority(self):
        original = self.guard()
        profile = self.root / "route" / "profile"
        proposal = setup.proposal(profile, dict(client=str(self.program)), str(self.path))
        self.assertNotIn(self.base["secret"].encode(), encode(proposal))
        self.write(self.access, dict(original.grant, until="2001-01-01T00:00:00Z"))
        with self.assertRaises(ValueError):
            setup.authorize(profile, proposal["approve"])
        with self.assertRaises(ValueError):
            setup.proposal(profile, dict(client=str(self.program), audience="new"), str(self.path))

    def test_uses_view_digest_and_holds_after_change(self):
        self.guard(view=True)
        request = dict(self.inputs(), view=str(self.view_path), decision=str(self.decision_path),
                       permissions=["catalog", "full-prefix", "decision"])
        profile = self.root / "route" / "profile"
        summary = setup.proposal(profile, request, None)
        self.assertEqual(summary["grant"]["view"], digest(self.feed.view))
        self.assertTrue(summary["retention"]["whole_prefix"])
        self.assertNotIn(b"SELECT", encode(summary))
        self.write(self.decision_path, dict(self.given, route="elsewhere"))
        with self.assertRaises(ValueError):
            setup.authorize(profile, summary["approve"])

    def test_deny_misconfigured_or_expired_route(self):
        for i, changes in enumerate((dict(permissions=[]), dict(permissions=["catalog", "decision"]),
                                     dict(permissions=["catalog", "record"]), dict(logging="on"),
                                     dict(until="2001-01-01T00:00:00Z"), dict(home="/other"),
                                     dict(entry=dict(standing=[dict(source="/file")])),
                                     dict(entry=dict(shell="cat")), dict(entry=dict(terms=["!"])))):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                setup.proposal(self.root / str(i) / "profile", dict(self.inputs(), **changes), None)

    def test_legacy_profile_and_read_only_entry(self):
        guard = self.guard()
        result = participate.handle(guard, dict(op="consult", question="Should we extend the reader?"))
        self.assertTrue(result["gaps"])
        self.assertFalse(result["checked"]["available"])
        self.assertEqual(result["reads"][-1]["op"], "search")
        self.assertFalse(list(self.outbox.iterdir()))
        for command in (dict(op="consult", question="why", path="/arbitrary"),
                        dict(op="search", words="*", limit=1024), dict(op="grounds", offset=True),
                        dict(op="locate", source=str(self.view_path), project=self.feed.project)):
            with self.assertRaises(ValueError):
                participate.handle(guard, command)
        focused = self.guard(view=True)
        entry = participate.handle(focused, dict(op="consult", question="What matters?"))
        self.assertEqual(entry["checked"]["read"], dict(op="prepare", query=dict(name="west")))


class Consult(unittest.TestCase):
    def setUp(self):
        self.project = str(uuid.uuid4())
        self.pin = "at:" + self.project + ":0:1"
        self.host = Mock(project=self.project, cost=dict(hits=0, scanned=1, loaded=1))
        self.host.head.return_value = dict(pin=self.pin)
        self.rid = str(uuid.uuid4())
        self.row = dict(project=self.project, receipt=self.rid, event=1,
                        finding=dict(source="purpose", source_revision="v1", note="Do less.", relation=None))
        self.host.read.return_value = dict(reports=[self.row], history=[])
        self.guard = SimpleNamespace(host=self.host, initial=self.pin, can=lambda _: False,
                                     profile=dict(program="one", build="two", audience="recipient",
                                                  generation="same", entry=dict(terms=list("abcdefg"))))

    def call(self, **command):
        return consultation.handle(self.guard, command)

    def test_configured_pages_and_literal_locator(self):
        first = self.call(op="consult", question="Repair the job?")
        self.assertEqual(first["total"], 7)
        more = self.call(**first["reads"][-2])
        self.assertEqual(more["sources"][0]["words"], "g")
        result = self.call(op="locate", source="purpose")
        self.assertEqual(result["matches"][0]["receipt"], self.rid)
        self.assertEqual(self.host.read.call_args.args[1], {"source:purpose", "term:upkeep:source:purpose"})
        self.host.find.assert_not_called()
        result = self.call(op="locate", source="/any/path")
        self.assertTrue(result["gaps"])
        self.assertFalse(result["matches"])

    def test_saved_names_separate_and_incomplete_direct_search(self):
        self.host.read.side_effect = ValueError()
        self.host.find.return_value = dict(questions=[dict(name="guide", matched=["job"],
                                                          read=dict(op="ask", name="guide", at=self.pin))])
        result = self.call(op="search", words="job")
        self.assertEqual(result["saved"][0]["saved_name"], "guide")
        self.assertEqual(result["reads"][0]["name"], "guide")
        self.assertIsNone(result["total"])
        self.assertTrue(result["gaps"])

    def test_wrong_audience_generation_version_pin_payload_or_extra_input(self):
        ref = self.call(op="reference", at=self.pin, receipts=[self.rid])["reference"]
        for changes in (dict(audience="other"), dict(generation="other"), dict(format="unknown"),
                        dict(at="at:other:0:1"), dict(query="private"), dict(inputs=ref["inputs"] * 2)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.call(op="recheck", reference=dict(ref, **changes))
        self.row["finding"]["note"] = "Changed payload."
        with self.assertRaises(ValueError):
            self.call(op="recheck", reference=ref)
        with self.assertRaises(ValueError):
            self.call(op="reference", at=self.pin, receipts=[str(uuid.uuid4())])
