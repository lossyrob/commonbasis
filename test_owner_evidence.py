"""An owner can check a host-authorized question without manufacturing a ruling."""

from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import application
import basis
import stewardship
import support
from test_evidence import RUN, attempt, capture, declaration, pair, rule_change
from test_projection import Feed
from test_upkeep import MSG, OPEN, Store
import upkeep


class OwnerFeed(Feed):
    use_id = "guide"
    read = Store.read

    def head(self, at=None):
        result = super().head()
        return dict(result, pin=at) if at else result

    def append(self, finding=None):
        super().append(finding)
        self.events[-1].update(request="fixture", received_at="fixture", run="specialist")
        self.rows = self.events

    def dispatch(self, note, *, actor=None):
        self.append(note)
        row = self.events[-1]
        return dict(delivery="received", receipt=row["receipt"], event=row["event"])


class Owner(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        h = self.host = OwnerFeed(folder.name)
        for key in "ABC":
            h.append(capture(key, RUN if key != "C" else dict(RUN, attempt="2")))
        self.scope = declaration(h.events)
        h.view.update(queries=dict(guide=dict(sql="SELECT event FROM events WHERE 0", scope=self.scope)))
        reg = dict(OPEN, reader="catalog", conditions=["startup"], use="guide", question="guide",
                   source="guide", revision="r1", deadline="2099-01-01T00:00:00Z")
        receipt = upkeep.record_use(h, record=reg)
        self.grant = dict(binding=upkeep.binding(reg), registration=receipt["receipt"],
                          mandates=[], audience=h.view["audience"])
        h.stewardship = dict({k: h.view[k] for k in ("actor", "project", "destination", "generation", "audience")},
                             uses=dict(guide=self.grant))
        self.authorize()

    def authorize(self):
        self.grant["questions"] = dict(guide=application.baseline_definition(self.scope, "guide"))

    def baseline(self, **args):
        return basis.handle(self.host, "read", dict(op="checked-baseline", name="guide", **args))

    def owner(self, op="return-use", **args):
        return basis.handle(self.host, "use", dict(op=op, use="guide", current=self.grant["binding"],
                                                   name="guide", **args))

    def test_granted_read_no_claim_and_quiet_return(self):
        before = self.host.head()
        result = self.baseline()
        self.assertFalse(result["applied"])
        self.assertIsNone(result["review"])
        self.assertEqual(len(result["overlap"]["required"]), 3)
        self.assertEqual(attempt(result["original"])["state"], "supported")
        query = basis.handle(self.host, "read", dict(op="query", name="guide"))
        self.assertEqual(result["accounts"], query["support"]["accounts"])
        self.assertEqual(query["matches"], [])
        draft = self.owner()
        self.assertEqual(draft["checked"], result)
        self.assertEqual(before, self.host.head())
        report = dict(date=OPEN["date"], authority=OPEN["authority"], source="receipt/1",
                      revision="r2", passage="Simulated delivery")
        self.owner("log-return", previous=draft["previous"], draft=draft["draft"], message=MSG, report=report)
        repeat = self.owner()
        self.assertTrue(repeat["hold"] and repeat["repeat"])
        self.assertEqual(repeat["changed"], [])
        boundary = self.host.head()
        rule_change(self.scope)
        with self.assertRaisesRegex(ValueError, "question grant"):
            self.owner()
        self.authorize()
        changed = self.owner()
        self.assertEqual(self.host.head(), boundary)
        self.assertFalse(changed["hold"] or changed["repeat"])
        self.assertEqual(attempt(changed["checked"]["original"])["failed"], ["execution"])
        self.assertIn(dict(kind="policy", field="account.rule"), changed["changes"]["inputs"])
        self.assertNotIn("account.evidence", changed["changed"])
        self.assertEqual(changed["checked"]["original"]["guide"]["goal"]["impact"], "survives")

    def test_required_account_hidden_from_either_traversal(self):
        host = self.host
        actual = host.read

        def omit(at, keys, **kwargs):
            page = actual(at, keys, **kwargs)
            page["reports"] = [r for r in page["reports"] if r["event"] != 2]
            return page

        with patch.object(host, "read", omit), self.assertRaisesRegex(ValueError, "absent from catalog"):
            self.baseline()
        collect = support.Candidates.collect

        def hide(reader, scope):
            collect(reader, scope)
            reader.receipts.pop(2)

        with patch.object(support.Candidates, "collect", hide), self.assertRaisesRegex(ValueError, "absent from proof"):
            self.baseline()
        normalize = support.normalize

        def mismatch(*a, **kw):
            rows = normalize(*a, **kw)
            rows[host.events[1]["receipt"]]["identity"]["actor"] = "replacement"
            return rows

        with patch.object(support, "normalize", mismatch), self.assertRaisesRegex(ValueError, "different identities"):
            self.baseline()

    def test_mismatched_origin_unsettled_then_withdrawn(self):
        b = self.scope["accounts"]["bindings"]["B"][0]
        with patch.dict(b, finding="f" * 64):
            self.authorize()
            result = self.baseline()["original"]
            self.assertIn("mismatch", attempt(result)["unresolved"])
            self.assertEqual(pair(result)["work"], "investigate")
        b["status"] = "withdrawn"
        self.authorize()
        self.assertEqual(attempt(self.baseline()["original"])["failed"], ["withdrawn"])

    def test_wrong_assignment_actor_selector_or_release(self):
        h = self.host
        with patch.dict(self.grant, registration="moved"), self.assertRaises(ValueError):
            self.baseline()
        with patch.dict(h.view, actor="another"), self.assertRaises(ValueError):
            self.baseline()
        with patch.object(h, "use_id", None), self.assertRaises(ValueError):
            self.baseline()
        with patch.object(upkeep, "clock", return_value="2099-01-01T00:00:01Z"), self.assertRaises(ValueError):
            self.baseline()
        with self.assertRaises(TypeError):
            self.baseline(review=1)
        for key in ("_log", "snapshot"):
            with self.assertRaises((ValueError, TypeError)):
                self.owner(**{key: {}})
        # Arrival during the proof refresh after the assignment was checked.
        h.race = True
        with self.assertRaisesRegex(ValueError, "new arrivals"):
            self.baseline()

    def test_interval_only_reuses_a_checked_suffix_of_the_same_revision(self):
        h = self.host
        before = h.head()["pin"]
        for _ in range(501):
            h.append(capture("filler"))
        pin = h.head()["pin"]
        seen = set()
        h.interrupt = True
        with self.assertRaises(ValueError):
            upkeep.interval(h, before, pin, boundaries=seen)
        self.assertFalse(seen)
        h.interrupt = False
        self.assertEqual(upkeep.interval(h, before, pin, boundaries=seen), 501)
        read = stewardship.Current(h, h.head(), h.use_id, (), dict(at=pin), stewardship.access(h), seen)
        with patch.object(upkeep, "interval", side_effect=ValueError("fresh interval")):
            read.interval(h, f"at:{h.project}:0:6", pin)
            with self.assertRaisesRegex(ValueError, "fresh interval"):
                read.interval(h, f"at:{h.project}:1:6", pin)
        with patch.dict(h.stewardship, audience="different"), self.assertRaises(ValueError):
            read.interval(h, before, pin)
