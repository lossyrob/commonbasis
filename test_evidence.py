"""Conditional witness predictions from three originals, exercised through ordinary reads."""
from contextlib import closing
from copy import deepcopy
from tempfile import TemporaryDirectory
from unittest import TestCase

import basis
import evidence
import focus_brief
import inquiry
from investigate import digest
import projection
import support
from test_projection import Feed
import upkeep


RUN = dict(issuer="ci", project="west", run="21", attempt="1")
DATE = "2026-12-30T12:00:00Z"


def capture(name, execution=RUN, **extra):
    return upkeep.finding(dict(kind="observation", subjects=["West"], conditions=["startup"],
                               source="report/" + name, revision="r1", execution=execution,
                               passage="Recorded startup from " + name, **extra))


def declaration(events):
    """A and B recorded the same run. C is an independent account of the same opportunity."""
    sources = dict(A="First capture", B="Second capture", C="Independent monitor")
    accounts = dict(format=1, bindings={}, lineage={})
    origins = {}
    for name, row in zip(sources, events):
        origins[name] = dict(receipt=row["receipt"])
        accounts["lineage"][name] = dict(roots=["log" + name], parents=[], complete=True)
        accounts["bindings"][name] = [
            dict(at=row["event"], finding=digest(row["finding"]), by="reviewer", status="inspected",
                 date=DATE, grounds="Compared the original capture", limits="This exercise only",
                 scope="West startup", origins=dict(capture=name))]
    inventory = dict(drill="West")
    facts = dict(through=DATE, inventory=inventory, scope="West startup", sources=sources,
                 complete=dict(West=dict(members=["drill"], why="One declared event")),
                 records=dict(drill=dict(claims={k: ["ready"] for k in sources})))

    def rule(test, *slots):
        return dict(test=test, slots=list(slots), author="owner", why="Compare distinct reports")

    def check(**kw):
        return ["witnesses", "x", "ready", dict(format=1, separate=["capture"], **kw)]

    definitions = dict(pair=rule(check(named=["A", "B"]), "x"),
                       any_two=rule(["some", "x", check(count=2)]))
    library = dict(format=1, atoms=dict(ready="Startup recorded"), definitions=definitions)
    use = dict(source="guide", revision="r1", next="Verify named pair", requires=[], cites=["drill"])
    return dict(format=1, target="West", evidence=facts, libraries=[library], executions=dict(drill=RUN),
                population=dict(guide=use), checks=dict(guide=dict(goal="any_two", citations=dict(drill="pair"))),
                conditions=dict(startup=[dict(atom="ready", observation="drill")]),
                origins=origins, accounts=accounts)


def rule_change(scope):
    library = scope["libraries"][0]["definitions"]
    library["pair"]["test"][-1]["separate"].append("execution")
    library["any_two"]["test"][-1][-1]["separate"].append("execution")


def pair(selection):
    return selection["guide"]["citations"]["drill"]


def attempt(selection):
    return pair(selection)["trials"]["withheld"][0]["attempts"][0]


class Accounts(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.host = Feed(temp.name)
        for k in ("A", "B", "C"):
            self.host.append(capture(k, dict(RUN, attempt="2") if k == "C" else RUN))
        self.scope = declaration(self.host.events)
        self.cfg = self.scope["accounts"]
        self.b = self.cfg["bindings"]["B"][0]
        self.b_node = self.cfg["lineage"]["B"]
        self.host.view.update(focus=dict(ttl=120, budget=4000000),
                              queries=dict(guide=dict(scope=self.scope, key=["event"],
                                                      sql="SELECT event FROM events WHERE 0")))

    def call(self, op, **kwargs):
        return basis.handle(self.host, "read", dict(op=op, **kwargs))

    def read(self, at=None):
        with projection.locked(self.host) as context:
            at = at or context[2]
            path, *_ = projection.refresh(self.host, *context, at)
            with closing(projection.store(path)) as db:
                return support.check(db, self.scope, at, context=self.host.view)

    def select(self):
        return focus_brief.select(self.read(), ["guide"])

    def copied(self):
        row = self.host.events[1]
        self.host.append(capture("corrected", previous=row["receipt"]))
        new = self.host.events[-1]
        self.scope["accounted"] = {new["receipt"]: "Inspected correction to B"}
        self.cfg["bindings"]["B"].append(dict(self.b, at=new["event"], correction=new["receipt"],
                                               correction_finding=digest(new["finding"]),
                                               grounds="Followed B to A", origins=dict(capture="copy")))
        self.cfg["lineage"].update(copy=dict(roots=[], parents=["via"], complete=True),
                                   via=dict(roots=[], parents=["A"], complete=True))

    def test_four_cells_and_history(self):
        h = self.host
        key = digest(inquiry.recipe(h.view, name="guide"))
        original = self.call("query", name="guide", save=True)
        self.assertEqual(original["matches"], [])
        self.assertEqual(original["versions"]["evaluator"], evidence.READER)
        first = self.call("focus", query=dict(name="guide"), save=True, request_id="first")
        expand = self.call("expand", before=first["ref"], uses=["guide"], sources=["A", "B"])
        self.assertEqual(expand["accounts"], original["support"]["accounts"])
        self.assertEqual(attempt(expand["selected"])["state"], "supported")
        for i, label in enumerate(("A", "B")):
            self.assertEqual(expand["originals"][label]["receipt"], h.events[i]["receipt"])
        self.copied()
        rule_change(self.scope)
        with self.assertRaises(ValueError):
            self.call("replay", reading=original["reading"])
        with self.assertRaises(ValueError):
            self.call("refresh-focus", before=first["ref"])
        h.view["focus"]["history"] = [key]
        replay = self.call("replay", reading=original["reading"])
        self.assertEqual(replay["support"], original["support"])
        self.assertTrue(replay["historical"])
        later = self.call("query", name="guide", before=original["reading"])
        refresh = self.call("refresh-focus", before=first["ref"])
        self.assertEqual(refresh["changes"]["matrix"], later["changes"]["matrix"])
        self.assertEqual(refresh["changes"]["accounts"], later["changes"]["accounts"])
        matrix = later["changes"]["matrix"]
        for key, failures in dict(original=[], evidence=["capture"], rule=["execution"],
                                  current=["capture", "execution"]).items():
            uses = matrix[key]["uses"]
            self.assertEqual(attempt(uses)["failed"], failures)
            self.assertEqual(pair(uses)["work"], "repair" if failures else "none_under_premises")
            self.assertEqual(uses["guide"]["goal"]["impact"], "survives")
        self.assertEqual(set(later["changes"]["accounts"]["versions"]),
                         {"binding", "evidence", "rule", "treatment"})
        for k in ("binding", "evidence", "pin"):
            self.assertEqual(matrix["original"]["versions"][k], matrix["rule"]["versions"][k])
            self.assertEqual(matrix["current"]["versions"][k], matrix["evidence"]["versions"][k])
        self.assertEqual(matrix["original"]["versions"]["rule"], matrix["evidence"]["versions"]["rule"])
        self.assertEqual(matrix["current"]["versions"]["rule"], matrix["rule"]["versions"]["rule"])

    def test_attribution_and_meaning_change_without_an_arrival(self):
        old = self.read()["accounts"]
        self.b_node.update(complete=False, roots=[])
        opened = self.read()["accounts"]
        self.assertEqual(evidence.changes(old, opened)["versions"], ["binding"])
        self.assertEqual(attempt(self.select())["unresolved"], ["capture"])
        self.b_node.update(roots=["logA"])
        copied = self.select()
        self.assertEqual(attempt(copied)["failed"], ["capture"])
        self.assertFalse(attempt(copied)["unresolved"])
        self.assertEqual(pair(copied)["work"], "repair")
        before = self.read()["accounts"]
        rule_change(self.scope)
        after = self.read()["accounts"]
        self.assertEqual(evidence.changes(before, after)["versions"], ["rule"])
        self.assertEqual(attempt(self.select())["failed"], ["capture", "execution"])
        self.b_node.update(roots=[])
        row = attempt(self.select())
        self.assertEqual(row["failed"], ["execution"])
        self.assertEqual(row["unresolved"], ["capture"])

    def test_unknown_then_copy_and_different_attempt(self):
        self.b_node.update(roots=["composite"], parents=["A"], complete=False)
        self.assertEqual(attempt(self.select())["failed"], ["capture"])
        self.b_node.update(roots=["separate"], parents=[])
        self.assertEqual(attempt(self.select())["state"], "unknown")
        self.scope["libraries"][0]["definitions"]["pair"]["test"][-1]["named"] = ["A", "C"]
        self.cfg["lineage"]["C"].update(parents=["A"])
        rule_change(self.scope)
        row = attempt(self.select())
        self.assertEqual(row["dimensions"]["execution"]["state"], "separate")
        self.assertEqual(row["dimensions"]["capture"]["overlap"], ["logA"])
        self.assertEqual(row["failed"], ["capture"])

    def test_changed_execution_on_correction_cannot_certify_independence(self):
        self.scope["libraries"][0]["definitions"]["pair"]["test"][-1]["named"] = ["A", "C"]
        rule_change(self.scope)
        old = self.call("query", name="guide", save=True)
        self.assertEqual(attempt(self.select())["state"], "supported")
        original = self.host.events[2]
        self.host.append(capture("same attempt", previous=original["receipt"]))
        fix = self.host.events[-1]
        self.scope["accounted"] = {fix["receipt"]: "C ran on attempt one"}
        history = self.cfg["bindings"]["C"]
        history.append(dict(history[0], at=fix["event"], correction=fix["receipt"],
                            correction_finding=digest(fix["finding"])))
        for _ in range(2):
            trial = attempt(self.select())
            self.assertEqual(trial["state"], "unknown")
            self.assertEqual(trial["unresolved"], ["execution"])
            self.assertEqual(trial["dimensions"]["capture"]["state"], "separate")
            self.assertEqual(trial["dimensions"]["execution"]["origins"]["C"]["correction"],
                             fix["receipt"])
        self.assertEqual(attempt(focus_brief.select(self.read(old["at"]), ["guide"]))["state"],
                         "supported")
        self.cfg["lineage"]["C"].update(parents=["A"])
        self.assertEqual(attempt(self.select())["failed"], ["capture"])

    def test_ambiguous_missing_stale_or_withdrawn(self):
        self.b["status"] = "withdrawn"
        selected = self.select()
        self.assertEqual(attempt(selected)["failed"], ["withdrawn"])
        self.assertEqual(selected["guide"]["goal"]["impact"], "survives")
        self.b["status"] = "disputed"
        self.assertIn("disputed", attempt(self.select())["unresolved"])
        self.cfg["bindings"]["B"].append(dict(self.b, status="supplied"))
        self.assertIn("conflicting", attempt(self.select())["unresolved"])
        self.cfg["bindings"]["B"] = [dict(self.b, status="reviewed", finding="f"*64)]
        self.assertIn("mismatch", attempt(self.select())["unresolved"])
        del self.cfg["bindings"]["B"]
        self.assertIn("missing", attempt(self.select())["unresolved"])
        self.assertEqual(pair(self.select())["work"], "investigate")

    def test_same_receipt_twice_and_future_or_unverified_correction(self):
        original = self.host.head()["pin"]
        self.copied()
        self.assertEqual(self.read(original)["uses"]["guide"]["route"]["impact"], "survives")
        amendment = self.cfg["bindings"]["B"][-1]
        amendment["correction_finding"] = "a"*64
        self.assertIn("unverified_correction", attempt(self.select())["unresolved"])
        amendment.pop("correction")
        amendment.pop("correction_finding")
        amendment["finding"] = self.cfg["bindings"]["A"][0]["finding"]
        self.scope["origins"]["B"] = self.scope["origins"]["A"]
        self.assertIn("same_account", attempt(self.select())["failed"])

    def test_unsupported_or_broken_declarations(self):
        self.b_node["parents"] = ["B"]
        with self.assertRaisesRegex(ValueError, "cyclic"):
            self.read()
        self.b_node["parents"] = []
        spec = self.scope["libraries"][0]["definitions"]["pair"]["test"][-1]
        for invalid in (dict(count=2), dict(format=True), dict(named=["A", "A"]), dict(separate=[])):
            old = deepcopy(spec)
            spec.update(invalid)
            with self.assertRaises(ValueError):
                self.read()
            spec.clear()
            spec.update(old)
        self.scope.pop("accounts")
        with self.assertRaisesRegex(ValueError, "accounts declaration"):
            self.read()

    def test_challenge_leaves_unrelated_pair_and_unclassified_arrival(self):
        self.scope["challenges"] = [dict(atom="ready", source="A", reason="Check A")]
        uses = self.select()
        self.assertEqual(pair(uses)["impact"], "lost_last")
        self.assertEqual(attempt(uses)["withheld"], ["A"])
        self.assertEqual(uses["guide"]["goal"]["impact"], "survives")
        self.host.append(capture("new"))
        proof = self.read()
        self.assertIn("unclassified report at event 4", proof["gaps"])
        self.assertEqual(proof["uses"]["guide"]["goal"]["impact"], "unknown")
        row = self.host.events[-1]
        found = proof["accounts"]["reached"][row["receipt"]]
        self.assertIn(dict(kind="unclassified"), found["reasons"])
        identity = evidence.normalize(self.host.view, self.host.head()["pin"],
                                      dict(row, value=upkeep.decode(row), digest=digest(row["finding"])))
        self.assertEqual(found["identity"], identity["identity"])

    def test_unrelated_receipt_changes_only_the_pin_and_open_coverage_stays_visible(self):
        before = self.read()
        self.host.append(dict(note="Edited a separate handbook", source="manual", source_revision="v2"))
        after = self.read()
        self.assertEqual(inquiry.stable(before), inquiry.stable(after))
        self.assertFalse(evidence.changes(before["accounts"], after["accounts"])["reasons"])
        del self.scope["evidence"]["complete"]
        self.assertEqual(pair(self.select())["work"], "verify_coverage")

    def test_disagreement_and_unavailable_attribution_remain_open(self):
        claims = self.scope["evidence"]["records"]["drill"]["claims"]
        claims["C"] = ["!ready"]
        self.assertIn("opposed_or_ambiguous", attempt(self.select())["unresolved"])
        self.assertEqual(pair(self.select())["work"], "investigate")
        self.b["at"] = 999
        self.assertIn("missing", attempt(self.select())["unresolved"])

    def test_search_budget_never_grants_partial_success(self):
        with self.assertRaisesRegex(ValueError, "incomplete witness search"):
            evidence.trials(dict(bindings={}), "x", "ready",
                            dict(count=2, separate=["capture"]),
                            dict(supporting=[str(i) for i in range(46)], opposing=[],
                                 challenges=[], state="supported"), lambda n: None)
