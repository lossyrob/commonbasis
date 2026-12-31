"""Host policy and current-use checks. tests/participate_case.py runs the packed client."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import uuid

import basis
from investigate import digest, encode
import participate
from participate_guard import BuildMismatch, Guard, checksum
from test_projection import Feed
from test_support import recovery, OBJECTION
import upkeep


class Participant(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "profile"
        self.program = self.root / "program"
        self.program.write_bytes(b"fixture")
        self.outbox = self.root / "outbox"
        self.outbox.mkdir(mode=0o700)
        self.access = self.root / "grant"
        self.view_path = self.root / "view"
        self.decision_path = self.root / "mandate"
        prefix = self.root / "prefix"
        prefix.mkdir(mode=0o700)
        self.feed = Feed(str(prefix))
        self.feed.view.update(focus={}, queries={"west": dict(
            sql="SELECT event FROM events WHERE 0", key=["event"], scope=recovery())})
        self.given = dict(use="waiver", question="west", owner="one", recipient="one",
                          route="desk", authority="maintainers", source="checklist/waiver", revision="v1",
                          until="2099-01-01T00:00:00Z")
        self.base = dict(format=1, program=checksum(self.program), client=str(self.program),
                         build=checksum(self.program), backend="local", home=str(self.root),
                         reporter="reporter", secret="f"*64, activity="off", logging="off",
                         external=str(self.access), outbox=str(self.outbox),
                         permissions=["catalog", "sentence", "findings"],
                         **{k: self.feed.view[k] for k in
                            ("actor", "project", "destination", "audience", "grant", "generation")})
        for context in [patch.dict(os.environ, SIMPLEX_HOME=str(self.root), COMMONBASIS_ACTIVITY="off",
                                   COMMONBASIS_HOST_LOGGING="off"),
                        patch.object(sys, "argv", [str(self.program)]),
                        patch.object(basis.Host, "head", side_effect=self.feed.head)]:
            context.start()
            self.addCleanup(context.stop)

    def write(self, path, data):
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as stream:
            stream.write(encode(data))

    def guard(self, *, view=False, **changes):
        subject = dict(self.base, **changes)
        grant = dict(until="2099-01-01T00:00:00Z")
        if view:
            self.write(self.view_path, self.feed.view)
            self.write(self.decision_path, self.given)
            subject.update(view=str(self.view_path), decision=str(self.decision_path),
                           permissions=self.base["permissions"] + ["full-prefix", "decision", "record"])
            grant.update(view=digest(self.feed.view), decision=digest(self.given))
        self.write(self.path, subject)
        self.write(self.access, dict(grant, profile=digest(subject)))
        g = Guard(self.path)
        if view:
            g.host = self.feed
            g.host.read = lambda *args: dict(reports=[])
        else:
            g.host.read = lambda *args, **kwargs: dict(reports=[])
        return g

    def test_reserved_upkeep_source_never_issues_confirmation(self):
        guard = self.guard()
        with self.assertRaisesRegex(ValueError, "reserved"):
            participate.handle(guard, dict(op="preview", words="An ordinary note", source=upkeep.SOURCE))
        with self.assertRaisesRegex(ValueError, "reserved"):
            basis.plain("An ordinary note", source=upkeep.SOURCE)
        self.assertFalse(list(self.outbox.iterdir()))
        self.assertIn("submit", participate.handle(
            guard, dict(op="preview", words="An ordinary note", source="knowledge/upkeep.md")))

    def test_fixed_grant(self):
        for changes in [dict(actor="two"), dict(permissions=["catalog", "unknown"]),
                        dict(permissions=["catalog"]), dict(logging="on"), dict(activity="on"),
                        dict(backend=None), dict(secret="bad"), dict(shell="invalid")]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.guard(**changes)
        for key in ("COMMONBASIS_ACTIVITY", "COMMONBASIS_HOST_LOGGING", "SIMPLEX_HOME"):
            with patch.dict(os.environ, {key: "other"}), self.assertRaises(ValueError):
                self.guard()
        with self.assertRaises(BuildMismatch):
            self.guard(build="1"*64)
        g = self.guard()
        for command in [dict(op="preview", words="x", actor="two"), dict(op="look", shell="cmd"),
                        dict(op="recover", request=str(uuid.uuid4()), retry=True),
                        dict(op="orient", clue="west"), dict(op="rule"), dict(op="leave", words="x"),
                        dict(op="preview", words="commonbasis:reserved")]:
            with self.subTest(command=command), self.assertRaises(ValueError):
                participate.handle(g, command)
        self.assertFalse(list(self.outbox.iterdir()))

    def test_grant_revoked_while_checking_current_head(self):
        g = self.guard()

        def revoke():
            self.write(self.access, {})
            return self.feed.head()

        with patch.object(g.host, "head", revoke), self.assertRaises(ValueError):
            participate.handle(g, dict(op="preview", words="unchanged"))
        self.assertFalse(list(self.outbox.iterdir()))

    def test_decline_confirmation_and_silent_failure(self):
        g = self.guard()
        preview = dict(op="preview", words="A new distinction.", revision="v1", source="test")
        reply = participate.handle(g, preview)
        self.assertEqual(participate.handle(g, reply["decline"]), dict(delivery="declined"))
        submit = reply["submit"]
        with self.assertRaises(ValueError):
            participate.handle(g, dict(submit, draft=dict(submit["draft"], revision="v2")))
        self.assertFalse(list(self.outbox.iterdir()))
        with patch.object(g.host, "native", side_effect=basis.NativeError("")) as missing:
            lost = participate.handle(g, submit)
            self.assertEqual(lost["delivery"], "unknown")
            retry = participate.handle(g, preview)
            self.assertNotIn("submit", retry)
            self.assertEqual(retry["pending"], lost)
            self.assertEqual(participate.handle(g, retry["recover"]), lost)
            self.assertEqual(participate.handle(g, submit), lost)
            self.assertEqual([c.args[0] for c in missing.call_args_list], ["leave", "receipt", "receipt"])
            with self.assertRaises(ValueError):
                g.close_unattempted(submit["request"])
        self.assertEqual(g.pending()["pending"], [lost])
        self.assertEqual(self.guard(generation="restored").pending()["pending"], [])

    def test_interrupted_reservation_and_upgraded_build(self):
        g = self.guard()
        preview = dict(op="preview", words="A new distinction.")
        submit = participate.handle(g, preview)["submit"]
        with patch.object(g.host, "send") as send, patch.object(g, "verify", side_effect=OSError):
            with self.assertRaises(OSError):
                participate.handle(g, submit)
            send.assert_not_called()
        self.assertEqual(g.close_unattempted(submit["request"])["delivery"], "not_dispatched")
        later = participate.handle(g, preview)["submit"]
        with patch.object(g.host, "native", side_effect=OSError):
            self.assertEqual(participate.handle(g, later)["delivery"], "unknown")
        self.program.write_bytes(b"upgraded")
        upgraded = self.guard(program=checksum(self.program), build=checksum(self.program))
        row = dict(project=self.feed.project, actor="one", request=later["request"],
                   event=1, receipt=str(uuid.uuid4()), run="reporter",
                   finding=basis.plain(preview["words"]), client_build=self.base["build"])
        recover = dict(op="recover", request=later["request"])
        with patch.object(upgraded.host, "native", return_value=row):
            self.assertEqual(participate.handle(upgraded, recover)["receipt"], row["receipt"])
        self.assertEqual(upgraded.pending()["pending"], [])
        self.assertEqual(participate.handle(upgraded, dict(recover, request=submit["request"]))["delivery"],
                         "not_dispatched")

    def test_focus_and_direct_rule_refresh(self):
        g = self.guard(view=True)
        read = dict(op="prepare", query=dict(name="west"))
        card = participate.handle(g, read)
        for command in card["answer"]["reads"]:
            self.assertIn(command["op"], ("expand", "refresh-focus"))
            participate.handle(g, command)
        check = dict(op="check", prepared=card["prepared"])
        self.assertFalse(participate.handle(g, check)["hold"])
        self.feed.append()
        self.assertFalse(participate.handle(self.guard(view=True), check)["hold"])
        self.feed.view["queries"]["west"]["scope"] = recovery("independent")
        changed = participate.handle(self.guard(view=True), check)
        self.assertTrue(changed["hold"])
        self.assertNotIn("answer", changed)
        self.assertIn("evidence", changed["reasons"])
        now = self.guard(view=True)
        second = participate.handle(now, changed["refresh"])
        self.feed.view["queries"]["west"]["scope"]["checks"]["retire"]["goal"] = "seed"
        quiet = participate.handle(self.guard(view=True), dict(check, prepared=second["prepared"]))
        self.assertIn("rule", quiet["reasons"])
        self.assertEqual(quiet["at"], second["at"])

    def test_moved_recipient_expiry_and_caller_errors(self):
        g = self.guard(view=True)
        read = dict(op="prepare", query=dict(name="west"))
        prepared = participate.handle(g, read)["prepared"]
        with self.assertRaises(ValueError):
            participate.handle(g, dict(op="check", prepared=dict(prepared, recipient="other")))
        with self.assertRaises(ValueError):
            participate.handle(g, dict(op="focus", query=dict(sql="SELECT 1")))
        self.given.update(route="other")
        check = dict(op="check", prepared=prepared)
        self.assertEqual(participate.handle(self.guard(view=True), check)["reasons"], ["mandate"])
        self.given.update(until="2010-01-01T00:00:00Z")
        self.assertEqual(participate.handle(self.guard(view=True), check)["reasons"], ["expired"])
        self.given.update(owner="two")
        with self.assertRaises(ValueError):
            self.guard(view=True)

    def test_evidence_change_and_bad_registration(self):
        g = self.guard(view=True)
        read = dict(op="prepare", query=dict(name="west"))
        prepared = participate.handle(g, read)["prepared"]
        self.feed.append(upkeep.finding(OBJECTION))
        attempt = participate.handle(self.guard(view=True), dict(op="check", prepared=prepared))
        self.assertTrue(attempt["hold"])
        self.assertIn("evidence", attempt["reasons"])
        self.given.update(registration=str(uuid.uuid4()))
        with self.assertRaises(ValueError):
            participate.handle(self.guard(view=True), read)
