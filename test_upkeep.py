"""Decision boundaries independent of the client, query worker and native stores."""

from copy import deepcopy
import unittest
from unittest.mock import patch
import uuid

import basis
import upkeep


class Store:
    project = "demo"
    use_id = "retire"

    def __init__(self):
        self.rows = []
        self.answer = dict(coverage="team", versions=dict(decoder="A1", predicate="v1"),
                           matches=[], support=None, gaps=[])

    def head(self, at=None):
        return dict(pin=at or "at:demo:0:" + str(len(self.rows)))

    def fresh(self, request, at, *, before=None, save=False):
        if request != "startup":
            raise ValueError("missing grant")
        result = dict(deepcopy(self.answer), at=at, reading=basis.digest(at) if save else None)
        if before:
            for row in self.rows:
                prior = upkeep.decode(row).get("assessment")
                if prior and prior["reading"] == before:
                    result["changes"] = dict(before=before, earlier=prior["at"], prior_versions=prior["versions"])
        return result

    def read(self, at, keys, **kw):
        hits = []
        for row in self.rows[:int(at.split(":")[-1])]:
            key = "receipt:" + row["receipt"]
            found = {"term:" + k for k in basis.unpack(row)["keys"]}
            if key in keys or found.intersection(keys):
                hits.append(row)
        return dict(reports=hits, history=[])

    def dispatch(self, note):
        row = dict(project=self.project, actor="test", receipt=str(uuid.uuid4()), request=str(uuid.uuid4()),
                   received_at="test", event=len(self.rows) + 1, finding=note, run="reader")
        self.rows.append(row)
        return dict(delivery="received", receipt=row["receipt"], event=row["event"])


FACT = dict(kind="observation", subjects=["registry"], source="log#5", revision="3",
            execution=dict(issuer="ci", project="restore", run="43", attempt="2"), passage="Policy visible")
DATE = "2026-12-30T10:00:00Z"
OPEN = dict(kind="opportunity", subjects=["registry"], source="plan", revision="3", passage="Retire?",
            owner="team", authority="team/roles", route="team/review", use="retire", date=DATE,
            deadline="2026-12-30T12:00:00Z", return_at=DATE, end="retirement", question="startup",
            premises=["isolated"], reader="query")
CURRENT = upkeep.binding(OPEN)
MSG = dict(survives="Policy visible.", uncertainty="Source unknown.", check="Trace from startup.")


class Upkeep(unittest.TestCase):
    def setUp(self):
        self.host = Store()
        clock = patch.object(upkeep, "clock", return_value=DATE)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

    def open(self, **extra):
        return basis.handle(self.host, "use", dict(op="record-use", record=dict(OPEN, **extra)))

    def step(self, kind, receipt, current=CURRENT, **extra):
        record = dict(kind=kind, previous=receipt, use="retire", date=DATE, authority="owner",
                      source="answer", revision="2", passage="Original decision evidence")
        record.update(extra)
        return basis.handle(self.host, "use", dict(op="record-use", record=record, current=current))

    def check(self, current=CURRENT, op="recheck", **kw):
        return basis.handle(self.host, "use", dict(op=op, current=current, use="retire", **kw))

    def test_marker_keys_and_identity(self):
        note = upkeep.finding(FACT)
        ref = dict(finding=note)
        result = upkeep.decode(ref)
        self.assertIsNone(upkeep.decode(dict(finding=basis.plain("An ordinary sentence."))))
        execution = result["execution"]
        for key in execution:
            changed = dict(execution, **{key: "other"})
            self.assertNotEqual(upkeep.execution_id(execution), upkeep.execution_id(changed))
        for malformed in (dict(FACT, reviewed=True), dict(FACT, version=True), dict(FACT, revision=" "),
                          dict(FACT, execution=dict(execution, request="ticket")), dict(FACT, subjects=[])):
            self.assertRaises(ValueError, upkeep.finding, malformed)
        altered = dict(basis.unpack(ref), keys=["upkeep:use:stolen"])
        forged = basis.finding(upkeep.MARK + basis.encode(altered).decode(), upkeep.SOURCE, basis.digest(altered))
        self.assertRaises(ValueError, upkeep.decode, dict(finding=forged))
        self.assertRaises(ValueError, upkeep.decode, dict(finding=dict(note, source="other")))

    def test_forks_limits_and_missing_interval(self):
        first = upkeep.contribute(self.host, FACT)["receipt"]
        for reading in ("yes", "no"):
            upkeep.contribute(self.host, dict(FACT, passage=reading, previous=first))
        result = upkeep.discover(self.host, clue="registry")
        self.assertEqual(len(result["forks"][first]), 2)
        self.assertTrue(result["gaps"])
        with patch.object(self.host, "read", side_effect=ValueError("catalog limit")):
            limited = upkeep.discover(self.host, receipt=first)
        self.assertTrue(limited["gaps"])
        page = dict(project="demo", pin=result["at"], after=0, after_revision=0, through=3,
                    revision=0, events=[], read_through=0, next_cursor="more")
        with patch.object(self.host, "native", return_value=page, create=True):
            partial = upkeep.discover(self.host, clue="registry", before="at:demo:0:0")
        self.assertTrue(partial["gaps"])
        self.assertIsNone(partial["interval"])

    def test_wrong_grant_or_stale_route(self):
        host = self.host
        for role in ("read", "maintain", "contribute", "submit"):
            self.assertRaises(ValueError, basis.handle, host, role, dict(op="record-use", record=OPEN))
        self.assertRaises(ValueError, self.open, use="drill")
        self.assertRaises(ValueError, self.open, question="ungranted")
        self.assertRaises(ValueError, self.open, assessment={})
        self.assertFalse(host.rows)
        registration = self.open()["receipt"]
        for key in CURRENT:
            self.assertRaises(ValueError, self.check, dict(CURRENT, **{key: "moved"}))
        self.assertRaises(ValueError, self.step, "response", registration, answer="retained", reason="Owner")
        self.assertRaises(ValueError, self.step, "effect", registration, outcome="changed", reason="Signed")
        self.assertRaises(ValueError, self.step, "close", registration, status="transferred",
                          remaining="Check", reopen="Restore", acceptance="")
        self.assertEqual(len(host.rows), 1)

    def test_incomplete_does_not_replace_last_complete(self):
        prior = self.open()
        self.host.answer["gaps"] = ["private source unavailable"]
        partial = self.open(previous=prior["receipt"])
        self.assertTrue(partial["recheck"])
        self.assertNotIn("private source", str(self.host.rows))
        self.assertTrue(self.check()["incomplete"])
        self.host.answer["gaps"] = []
        self.host.answer["versions"] = {"decoder": "A2"}
        new = self.check()
        self.assertEqual(new["last_complete"], prior["assessment"]["at"])
        self.assertEqual(new["changed"], ["versions"])
        self.assertFalse(new["incomplete"])
        self.assertEqual(len(self.host.rows), 2)

    def test_prior_unavailable_or_mismatched(self):
        self.open()
        fresh = self.host.fresh

        def mismatched(request, at, **kw):
            result = fresh(request, at, **kw)
            if kw.get("before"):
                result["changes"]["earlier"] = "different"
            return result

        with patch.object(self.host, "fresh", mismatched):
            changed = self.check()
            self.assertTrue(changed["incomplete"] and changed["answer"]["gaps"])

    def test_new_match_and_intervening_arrival(self):
        pin = self.open()["assessment"]["at"]
        reader = self.host.fresh

        def arrival(*args, **kw):
            result = reader(*args, **kw)
            upkeep.contribute(self.host, FACT)
            return result

        with patch.object(self.host, "fresh", arrival):
            stale = self.check(op="consequence", message=MSG)
        self.assertTrue(stale["stale"] and stale["hold"])
        self.host.answer["matches"] = [dict(lead="private passage")]
        now = self.check()
        self.assertEqual(now["last_complete"], pin)
        self.assertIn("evidence", now["changed"])
        self.assertNotIn("private passage", str(self.host.rows))
        self.assertEqual(len(self.host.rows), 2)

    def test_dispatch_race_and_interrupted_acknowledgment(self):
        send = self.host.dispatch

        def arrival(note):
            send(upkeep.finding(FACT))
            return send(note)

        with patch.object(self.host, "dispatch", arrival):
            result = self.open()
        self.assertTrue(result["recheck"])
        self.assertEqual(result["delivery"], "received")
        with patch.object(self.host, "dispatch", return_value=dict(delivery="unknown", request="r")):
            lost = self.open(previous=result["receipt"])
        self.assertTrue(lost["recheck"])
        self.assertEqual(lost["request"], "r")

    def test_delivery_and_effect_are_separate(self):
        previous = self.open()["receipt"]
        first = self.check(op="consequence", message=MSG)
        self.assertFalse(first["hold"])
        late = "2026-12-30T12:01:00Z"
        self.clock.return_value = late
        self.assertTrue(self.check(op="consequence", message=MSG)["hold"])
        sent = self.step("delivery", previous, date=late, draft=first["draft"], **MSG)
        self.assertTrue(sent["missed"])
        self.assertTrue(self.check(op="consequence", message=MSG)["repeat"])
        response = self.step("response", sent["receipt"], date=late, answer="changed", reason="Rerun.")
        effect = self.step("effect", response["receipt"], date=late, outcome="unknown", reason="No log yet.")
        moved = dict(OPEN, date=late, owner="other", route="new", previous=effect["receipt"])
        self.open(**moved)
        retry = self.check(upkeep.binding(moved), op="consequence", message=MSG)
        self.assertFalse(retry["repeat"])
        self.assertTrue(retry["hold"])

    def test_delivery_across_new_report_reopens(self):
        previous = self.open()["receipt"]
        initial = self.check(op="consequence", message=MSG)
        self.host.answer["matches"] = [{"objection": "late"}]
        actual = self.step("delivery", previous, draft=initial["draft"], **MSG)
        self.assertTrue(actual["recheck"])
        self.assertFalse(self.check(op="consequence", message=MSG)["repeat"])
        self.assertEqual(len(self.host.rows), 2)


if __name__ == "__main__":
    unittest.main()
