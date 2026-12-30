"""Obligation scope, competing interpretations and evidence references."""
from contextlib import closing
from copy import deepcopy
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import application
import basis
import projection
import reference
from test_projection import Feed
from test_support import OBJECTION, WEST, recovery
import upkeep


class Paired(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.host = Feed(temp.name)
        self.scope = recovery("independent")
        scope = self.scope
        scope["population"]["second-owner"] = dict(scope["population"]["waiver"], source="other")
        scope["checks"]["second-owner"] = deepcopy(scope["checks"]["waiver"])
        self.policy = dict(query=dict(name="west"))
        self.host.view.update(focus={}, queries={"west": dict(scope=scope, sql="SELECT event FROM events WHERE 0")})
        root, accepted, rival, accounts = self.fork("first log")
        self.selector = dict(anchor=root, use="waiver", obligation="first", premise="isolation")
        self.mapping = {accepted: "isolated", rival: None}
        self.terms = dict(self.selector, binding=dict(source="checklist/waiver", revision="v1"),
                          definition=application.definition(scope, self.selector, self.mapping),
                          branches={accepted: "accept", rival: "reject"}, accounts=accounts, action="settle")

    def fork(self, source):
        accounts = {}

        def add(record):
            finding = upkeep.finding(record)
            self.host.append(finding)
            row = self.host.events[-1]
            accounts[row["receipt"]] = dict(digest=basis.digest(finding), event=row["event"])
            return row["receipt"]

        original = dict(kind="observation", subjects=["service"], conditions=["isolation"],
                        source=source, revision="v1", passage="Drill started at 4.", execution=WEST)
        note = add(original)
        reading = dict(original, kind="interpretation", refs=[note], proposition="Startup timing.",
                       rivals=["other timing"], scope="first", check="Check clocks")
        root = add(reading)
        return (root, *(add(dict(reading, kind="refinement", previous=root, proposition=v))
                        for v in ("late", "early")), accounts)

    def read(self, effective=True):
        with projection.locked(self.host) as context:
            pin = context[2]
            path, *_ = projection.refresh(self.host, *context, pin)
            status = dict(at=pin, review=1, effective=effective, terms=self.terms, reasons=[])
            with closing(projection.store(path)) as db:
                return application.paired(db, self.scope, pin, self.selector, self.mapping, status)

    def test_scoped_citation(self):
        result = self.read()
        self.assertTrue(result["applied"])
        a, b = result["original"], result["under"]
        self.assertEqual(a["second-owner"], b["second-owner"])
        self.assertEqual(a["retire"], b["retire"])
        self.assertEqual(a["waiver"]["goal"], b["waiver"]["goal"])
        self.assertEqual(a["waiver"]["route"]["impact"], "unknown")
        self.assertEqual(b["waiver"]["route"]["impact"], "lost_last")
        self.assertEqual(b["waiver"]["citations"]["first"]["impact"], "lost_last")
        self.assertNotIn("under", self.read(False))
        self.terms["branches"] = {k: "reject" if v == "accept" else "accept"
                                  for k, v in self.terms["branches"].items()}
        reopened = self.read()["under"]["waiver"]
        self.assertEqual(reopened["citations"]["first"]["impact"], "survives")
        self.assertEqual(reopened["route"]["impact"], "unknown")

    def test_target_must_support_this_citation_in_the_approved_definition(self):
        for binding, eligible in [(dict(observation="second"), False), (dict(source="monitor"), False),
                                  (dict(unknown=True), False), (dict(observation="first"), True),
                                  (dict(source="control"), True)]:
            self.scope["conditions"]["isolation"] = [dict(atom="isolated", **binding)]
            self.terms["definition"] = application.definition(self.scope, self.selector, self.mapping)
            result = self.read()
            self.assertEqual(result["applied"], eligible, binding)
            if not eligible:
                self.assertNotIn("under", result)
                self.assertEqual(result["remaining"], result["gaps"])

    def test_other_dispute_and_wrong_scope(self):
        with patch.dict(self.terms, definition="changed"), self.assertRaises(ValueError):
            self.read()
        with patch.dict(self.terms, use="second-owner"), self.assertRaises(ValueError):
            self.read()
        key = next(iter(self.terms["accounts"]))
        with patch.dict(self.terms["accounts"][key], digest="old"), self.assertRaises(ValueError):
            self.read()
        self.fork("another log")
        other = self.read()
        self.assertFalse(other["applied"])
        self.assertTrue(any("competing successors" in g for g in other["remaining"]))

    def test_source_check_does_not_attest_to_the_conclusion(self):
        answer = basis.handle(self.host, "read", dict(op="focus", **self.policy))
        ref = basis.handle(self.host, "read", dict(op="expand", before=answer["ref"], events=[1],
                           uses=["waiver"], reference=dict(event=1, use="waiver"), **self.policy))["reference"]
        with patch.object(self.host, "read", create=True, return_value=dict(reports=self.host.events[:1])):
            verified = reference.verify(self.host, reference=dict(ref, matches=99))
            self.assertIn("unverified", verified["status"])
            self.assertEqual(verified["passage"], "Drill started at 4.")
            with self.assertRaises(ValueError):
                reference.verify(self.host, reference=dict(ref, original=dict(ref["original"], revision="v2")))


class Exclusion(TestCase):
    def test_disputed_negative_changes_only_the_affected_route(self):
        with TemporaryDirectory() as tmp:
            host = Feed(tmp)
            host.append(upkeep.finding(OBJECTION))
            scope = recovery()
            scope["challenges"] = [dict(atom="backed", observation="early", reason="Check backup time")]
            host.view.update(focus={}, queries={"west": dict(sql="SELECT event FROM events WHERE 0", scope=scope)})
            request = dict(op="focus", query=dict(name="west"))
            result = basis.handle(host, "read", request)
            self.assertEqual(result["rows"], 0)
            self.assertIn("retire", result["brief"]["unknown"]["goal"])
            self.assertIn("waiver", result["brief"]["lost"]["route"])
            self.assertIn(["waiver", "first"], result["brief"]["lost"]["citation"])
            scope["evidence"]["records"]["early"]["claims"]["log"].append("!present")
            restored = basis.handle(host, "read", request)
            self.assertIn("retire", restored["brief"]["lost"]["goal"])
