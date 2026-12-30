"""Small, portable proof recipes for the checked reader and integration tests."""

import json
from pathlib import Path
import sqlite3
import unittest

from investigate import digest
import projection


TOOLS = Path(__file__).resolve().parent / "tools"
WEST = dict(issuer="ci", project="recovery", run="west", attempt="1")
OBJECTION = dict(kind="objection", subjects=["service"], execution=WEST,
                 conditions=["isolation"], refs=[], source="job/7", revision="v1",
                 passage="Isolation began after startup.", proposition="Startup could fetch policy.",
                 scope="West", check="Verify from process start.")
LINUX = "52483285344/1/162363137091/8/verify"
WINDOWS = "52483285344/1/162363137023/8/verify"


def recovery(dependence="shared"):
    """Hold records of presence, both citations and the isolation reports fixed."""
    dependence_claims = {
        "shared": ["shared", "!independent"],
        "independent": ["!shared", "independent"],
        "unspecified": [],
    }
    second = dependence_claims[dependence]
    inventory = dict(first="drills", second="drills", early="drills", east="drills")
    evidence = dict(
        scope="Two West policy drills, one seed replay and an unverified East drill.",
        through="2026-12-30T12:00:00Z", inventory=inventory,
        complete=dict(drills=dict(members=list(inventory), why="All four scheduled exercises.")),
        sources=dict(log="Isolated test log v1", control="Isolation control audit v1",
                     wiring="Drill dependencies v1", monitor="Separate start monitor v1"),
        records=dict(
            first=dict(claims=dict(log=["west", "present", "backed"], control=["isolated"],
                                   wiring=["shared", "!independent"])),
            second=dict(claims=dict(log=["west", "present", "backed"], control=["isolated"],
                                    monitor=["separate"], **(dict(wiring=second) if second else {}))),
            early=dict(claims=dict(log=["west", "seed", "!backed"])),
            east=dict(claims=dict(log=["!west"]))))

    def rule(test, *slots):
        return dict(author="Recovery owner", why="One exercise must meet all its requirements.",
                    slots=list(slots), test=test)

    def has(atom):
        return ["has", "x", atom]

    lib = dict(format=1, atoms=dict(
        west="West target", present="Target displayed policy", backed="Policy present in backup",
        seed="Seed replay succeeded", isolated="Control isolated the target from startup",
        shared="Uses the shared control", independent="Uses separate isolation",
        separate="Independent startup isolation verified"), definitions=dict(
            drill=rule(["all", has("west"), has("present"), has("backed"),
                        ["any", ["all", has("shared"), has("isolated")],
                         ["all", has("independent"), has("separate")]]], "x"),
            recovery=rule(["some", "x", ["use", "drill", "x"]]),
            presence=rule(["some", "x", ["all", has("west"), has("present")]]),
            seed=rule(["some", "x", has("seed")]),
            east=rule(["some", "x", ["all", has("!west"), has("backed"), has("present")]])))
    population = {
        key: dict(source="checklist/" + key, revision="v1", next="Verify " + key,
                  cites=[], requires=[]) for key in ("retire", "waiver", "presence", "seed", "east")}
    population["waiver"].update(cites=["first", "second"], requires=["retire"])
    checks = {key: dict(goal=key) for key in ("presence", "seed", "east")}
    checks.update(retire=dict(goal="recovery"),
                  waiver=dict(goal="recovery", citations=dict(first="drill", second="drill")))
    executions = dict(first=WEST.copy(), second=dict(WEST, attempt="2"),
                      early=dict(WEST, run="seed"), east=dict(WEST, run="east"))
    return dict(format=1, target="drills", evidence=evidence, libraries=[lib],
                population=population, checks=checks, executions=executions,
                conditions=dict(isolation=[dict(atom="isolated", source="control")]))


def launcher(challenge="objection"):
    """Read the versioned launcher definitions and evidence without copying their rules."""
    def read(name):
        return json.loads((TOOLS / (name + ".json")).read_bytes())

    model = read("derivation/guide")
    model["checks"]["guide"].update(read("derivation/current")["checks"]["guide"])
    evidence = read("investigation/p13")
    evidence["complete"] = model["complete"]
    population, checks, executions, parts = {}, {}, {}, {}
    proposal = read("derivation/proposal")
    for item in proposal["checks"]:
        name = item["id"]
        use = model["checks"].get(name)
        population[name] = dict(source="tools/derivation/proposal.json", revision=digest(proposal),
                                next=item["verify"], cites=[], requires=item.get("requires", []))
        if use is None:
            continue
        population[name].update(source=use["source"], revision=use["revision"], next=use["next"],
                                cites=[use["cite"]] if "cite" in use else [])
        checks[name] = dict(goal=use["goal"])
        if "cite" in use:
            checks[name]["citations"] = {use["cite"]: use["citation"]}
    for key in evidence["inventory"]:
        run, attempt, parts[key] = key.split("/", 2)
        executions[key] = dict(issuer="github-actions", project="lossyrob/commonbasis",
                               run=run, attempt=attempt)
    return dict(format=1, target=model["target"], evidence=evidence,
                libraries=[read("derivation/launcher")], population=population, checks=checks,
                executions=executions, parts=parts,
                challenges=read("derivation/" + challenge)["challenges"] if challenge else [])


class Support(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.n = self.rev = 0
        projection.create(self.db)

    def note(self, body, parent=None, part=None, relation="challenges", receipt=None, finding=None):
        self.n += 1
        receipt = receipt or f"note-{self.n}"
        if not finding:
            finding = dict(note=body, relation={relation: f"note-{parent}"} if parent else None, part=part)
        projection.ingest(self.db, dict(event=self.n, kind="receipt", actor="reader", receipt=receipt,
                                        finding=finding))
        return self.n

    def record(self, record):
        import upkeep
        return self.note("", finding=upkeep.finding(record))

    def selection(self, target, part=None, claim="policy"):
        self.n += 1
        self.rev += 1
        change = dict(base=self.rev-1, claim=dict(id=claim, text="Selected input", scope="West"),
                      inputs=[dict(receipt=f"note-{target}", part=part, disposition="no_change",
                                   reason="scope")], evidence=[])
        projection.ingest(self.db, dict(event=self.n, kind="publication", reviewer="reviewer",
                                        revision=self.rev, change=change))

    def read(self, scope):
        from support import check
        pin = f"at:00000000-0000-0000-0000-000000000001:{self.rev}:{self.n}"
        self.db.execute("DELETE FROM main._state")
        projection.add(self.db, "main._state", "binding", "decoder", pin, "chain")
        return check(self.db, scope, pin)

    def test_same_citations_vary_only_dependence(self):
        self.assertEqual(self.read(recovery())["leads"], [])
        self.record(OBJECTION)
        # An investigator can lose every relevant row with an innocent filter.
        self.assertEqual(list(self.db.execute("SELECT event FROM knowledge WHERE kind='observation'")), [])
        for dependence, verdict in (("shared", "lost_last"), ("independent", "survives"),
                                    ("unspecified", "unknown")):
            scope = recovery(dependence)
            self.assertEqual(scope["population"], recovery()["population"])
            answer = self.read(scope)
            self.assertEqual(answer["gaps"], [])
            self.assertEqual([r["event"] for r in answer["leads"]], [1])
            self.assertEqual(len(answer["challenges"]), 1)
            uses = answer["uses"]
            self.assertEqual(uses.keys(), scope["population"].keys())
            goal = uses["retire"]["goal"]
            self.assertEqual(goal["stated"]["state"], "supported")
            self.assertEqual(goal["impact"], verdict)
            self.assertEqual(uses["presence"]["route"]["impact"], "survives")
            self.assertEqual(uses["seed"]["route"]["impact"], "survives")
            self.assertEqual(uses["east"]["route"]["impact"], "unknown")
            self.assertEqual(uses["waiver"]["citations"]["first"]["impact"], "lost_last")
            self.assertEqual(uses["waiver"]["route"]["impact"],
                             "unknown" if dependence == "unspecified" else "lost_last")
            if dependence == "independent":
                witness, = goal["withheld"]["proofs"]
                self.assertIn("second separate", witness)
                self.assertNotIn("second isolated", witness)
            else:
                self.assertEqual(goal["withheld"]["proofs"], [])

    def test_missing_rule_prerequisite_and_no_baseline(self):
        scope = recovery()
        scope["checks"].pop("retire")
        uses = self.read(scope)["uses"]
        self.assertEqual(uses["retire"]["goal"]["withheld"]["gap"], "missing rule")
        self.assertEqual(uses["waiver"]["route"]["impact"], "unknown")
        self.assertEqual(uses["waiver"]["goal"]["impact"], "survives")
        scope.update(checks={}, libraries=[])
        scope["evidence"]["records"] = {}
        self.assertEqual(self.read(scope)["uses"]["waiver"]["citations"]["first"]["impact"], "unknown")
        no_basis = recovery()
        no_basis["evidence"]["records"]["first"]["claims"].pop("control")
        no_basis["evidence"]["records"]["second"]["claims"].pop("control")
        self.record(OBJECTION)
        self.assertEqual(self.read(no_basis)["uses"]["retire"]["goal"]["impact"], "unknown")

    def test_native_excerpt_and_selection(self):
        first = self.note("α startup / late shutdown")
        wrong = self.note("Late shutdown disputed", first, "shutdown")
        right = self.note("Startup details questioned", first, "α star")
        self.selection(first, "startup")
        self.selection(right, "details")
        self.selection(right, claim="other")
        child = self.note("Nested correction", right, "questioned", "corrects")
        scope = recovery()
        scope["origins"] = dict(control=dict(claim="policy", review=2))
        out = self.read(scope)
        self.assertEqual([r["event"] for r in out["leads"] if r["open_for"]], [right, child])
        self.assertNotIn(wrong, {r["event"] for r in out["leads"]})
        self.assertEqual(len(out["selections"]), 2)
        self.assertEqual(out["uses"]["retire"]["goal"]["impact"], "unknown")
        self.selection(right)
        self.assertIn("changed or missing claim policy", self.read(scope)["gaps"])
        scope["origins"]["control"]["review"] = self.rev
        scope["objections"] = {f"note-{n}": scope["conditions"]["isolation"] for n in (right, child)}
        answer = self.read(scope)
        self.assertEqual([r["event"] for r in answer["leads"] if r["open_for"]], [child])
        self.assertEqual(len(answer["challenges"]), 1)
        self.assertEqual(answer["uses"]["retire"]["goal"]["impact"], "lost_last")
        self.selection(child)
        scope["origins"]["control"]["review"] = self.rev
        self.assertEqual(self.read(scope)["uses"]["retire"]["goal"]["impact"], "survives")

    def test_receipt_scope_and_whole_reply(self):
        scope = recovery()
        first = self.note("startup / after")
        scope["origins"] = dict(control=dict(receipt="note-1", part="startup"))
        self.note("Late", first, "after", "withdraws")
        good = self.note("Account agrees", first, relation="corroborates")
        issue = self.note("Withdrawn", good, relation="withdraws")
        self.assertEqual([r["event"] for r in self.read(scope)["leads"] if r["open_for"]], [issue])
        scope["origins"]["control"]["part"] = "not in receipt"
        with self.assertRaisesRegex(ValueError, "excerpt"):
            self.read(scope)

    def test_unmapped_objection_unknown_scope_and_fresh_reverse_reference(self):
        scope = recovery()
        self.record(dict(OBJECTION, conditions=["unmapped"]))
        prior = self.read(scope)
        self.assertEqual(prior["uses"]["retire"]["goal"]["impact"], "unknown")
        self.assertIn("unmapped objection at event 1", prior["gaps"])
        scope["objections"] = {"note-1": scope["conditions"]["isolation"]}
        self.assertEqual(self.read(scope)["uses"]["retire"]["goal"]["impact"], "lost_last")
        receipt = "00000000-0000-0000-0000-000000000012"
        self.note("control", receipt=receipt)
        scope["origins"] = dict(control=dict(receipt=receipt))
        self.record(dict(OBJECTION, execution=None, refs=[receipt]))
        self.assertEqual(len(self.read(scope)["challenges"]), 2)

    def test_same_label_does_not_verify_identity(self):
        self.record(dict(OBJECTION, execution=dict(WEST, project="different")))
        answer = self.read(recovery())
        self.assertTrue(answer["gaps"])
        self.assertFalse(answer["challenges"])

    def test_selective_and_unclassified_native(self):
        self.note("Another name " + digest(WEST))
        scope = recovery()
        prior = self.read(scope)
        self.assertEqual(prior["gaps"], ["unclassified report at event 1"])

    def test_use_receipt_does_not_resolve_an_objection(self):
        self.note("Another name " + digest(WEST))
        scope = recovery()
        scope["objections"] = {"note-1": scope["conditions"]["isolation"]}
        for use in (False, True):
            if use:
                scope["population"]["waiver"]["receipt"] = "note-1"
            self.assertEqual(self.read(scope)["uses"]["retire"]["goal"]["impact"], "lost_last")

    def test_other_claim_cannot_resolve_a_mapped_corroboration(self):
        parent = self.note("Display")
        reply = self.note("Displayed, but isolation started late.", parent, relation="corroborates")
        self.selection(parent, claim="original")
        self.selection(reply, claim="other")
        scope = recovery()
        scope["origins"] = dict(control=dict(claim="original", review=1))
        scope["objections"] = {"note-2": scope["conditions"]["isolation"]}
        for other in (False, True):
            if other:
                scope["origins"]["log"] = dict(claim="other", review=2)
            result = self.read(scope)
            self.assertEqual(len(result["challenges"]), 1)
            self.assertEqual(result["uses"]["retire"]["goal"]["impact"], "lost_last")

    def test_invalid_predecessor_even_when_listed_as_a_ref(self):
        ref = "00000000-0000-0000-0000-000000000012"
        self.note("older prose", receipt=ref)
        self.record(dict(OBJECTION, previous=ref, refs=[ref]))
        result = self.read(recovery())
        self.assertTrue(result["gaps"])
        self.assertEqual(result["uses"]["retire"]["goal"]["impact"], "unknown")

    def test_selective_and_unclassified_followup(self):
        self.note("Another name " + digest(WEST))
        scope = recovery()
        prior = self.read(scope)
        # An excerpt match does not settle the independent execution lead.
        partial = dict(scope, origins=dict(control=dict(receipt="note-1", part="Another name")))
        self.assertEqual(self.read(partial)["gaps"], prior["gaps"])
        for n in range(1000):
            self.note(f"Unrelated {n}")
        after = self.read(scope)
        self.assertEqual(prior["candidates"], after["candidates"])
        self.assertEqual(after["evaluated"], 2 * (5 * 4 + 2))
        self.assertEqual(after["candidates"], after["projection_rows"] + after["evaluated"])
        self.assertEqual(prior["leads"], after["leads"])
        scope["objections"] = {"note-1": scope["conditions"]["isolation"]}
        self.assertEqual(self.read(scope)["uses"]["retire"]["goal"]["impact"], "lost_last")
        self.db.execute("INSERT INTO gaps VALUES (3,'unsupported decoder')")
        self.assertEqual(self.read(scope)["uses"]["retire"]["goal"]["impact"], "unknown")

    def test_incomplete_domain_and_identity(self):
        scope = recovery()
        self.record(OBJECTION)
        del scope["evidence"]["complete"]
        self.assertEqual(self.read(scope)["uses"]["retire"]["goal"]["impact"], "unknown")
        scope = recovery()
        del scope["executions"]["second"]
        self.assertIn("unresolved execution identity second", self.read(scope)["gaps"])
        scope["executions"]["second"] = WEST
        with self.assertRaises(ValueError):
            self.read(scope)
        scope = recovery()
        del scope["evidence"]["inventory"]["second"]
        with self.assertRaises(ValueError):
            self.read(scope)

    def test_linux_citation_and_independent_windows(self):
        either = self.read(launcher(None))["uses"]["either"]["goal"]
        self.assertEqual(len(either["stated"]["proofs"]), 2)
        uses = self.read(launcher())["uses"]
        self.assertEqual(uses["guide"]["goal"]["impact"], "survives")
        self.assertEqual(uses["guide"]["citations"][LINUX]["impact"], "lost_last")
        self.assertEqual(uses["guide"]["route"]["impact"], "lost_last")
        self.assertEqual(uses["both"]["route"]["impact"], "lost_last")
        self.assertEqual(uses["joint"]["goal"]["stated"]["state"], "excluded")
        self.assertEqual(uses["joint"]["goal"]["impact"], "unknown")
        self.assertEqual(uses["handoff"]["requires"], ["guide"])
        self.assertEqual(uses["handoff"]["route"]["impact"], "unknown")
        self.assertEqual(uses["handoff"]["goal"]["stated"]["gap"], "missing rule")
        witness, = uses["either"]["goal"]["withheld"]["proofs"]
        self.assertIn(WINDOWS + " installed", witness)
        both = self.read(launcher("shared"))["uses"]
        self.assertEqual(both["windows"]["goal"]["impact"], "lost_last")
        self.assertEqual(both["either"]["goal"]["impact"], "lost_last")

    def test_no_silent_loss_of_scope_or_citation(self):
        from support import check
        scope = launcher()
        before = self.read(scope)
        self.db.execute("CREATE TEMP TABLE knowledge(dummy)")
        self.db.execute("CREATE TEMP TABLE _state(pin)")
        self.assertEqual(check(self.db, scope, before["through"]), before)
        with self.assertRaisesRegex(ValueError, "cutoff"):
            check(self.db, scope, before["through"][:-1] + "1")
        scope["checks"]["guide"].pop("citations")
        missing = self.read(scope)
        self.assertNotEqual(before["definition"], missing["definition"])
        self.assertEqual(missing["uses"]["guide"]["goal"]["impact"], "survives")
        self.assertEqual(missing["uses"]["guide"]["route"]["impact"], "unknown")
        scope["population"]["guide"]["requires"] = ["guide"]
        with self.assertRaisesRegex(ValueError, "cyclic"):
            self.read(scope)

    def test_wrong_attempt_or_unmapped_control_keeps_question_open(self):
        self.record(dict(OBJECTION, execution=dict(WEST, run="east")))
        answer = self.read(recovery())
        self.assertEqual(answer["uses"]["retire"]["goal"]["impact"], "unknown")
        self.assertFalse(answer["challenges"])
        self.record(dict(OBJECTION, conditions=["isolation", "other"]))
        answer = self.read(recovery())
        self.assertEqual(len(answer["challenges"]), 1)
        self.assertEqual(answer["uses"]["retire"]["goal"]["impact"], "unknown")
        self.assertIn("unmapped objection at event 2", answer["gaps"])

    def test_disputed_negative_and_untested_alternative(self):
        scope = recovery()
        self.record(OBJECTION)
        # A disputed exclusion reopens the early candidate. With a second
        # unresolved possibility, the prior proof loss isn't the last one.
        scope["challenges"] = [dict(atom="backed", observation="early", reason="Check backup time")]
        answer = self.read(scope)["uses"]["retire"]["goal"]
        self.assertEqual(answer["impact"], "unknown")
        self.assertTrue(answer["possible"])
        self.assertEqual(answer["withheld"]["proofs"], [])
        scope["evidence"]["records"]["early"]["claims"]["log"].append("!present")
        self.assertEqual(self.read(scope)["uses"]["retire"]["goal"]["impact"], "lost_last")

    def test_proposed_account_does_not_supply_an_independent_execution(self):
        self.record(dict(kind="observation", subjects=["renamed"], execution=WEST, source="monitor/1",
                         revision="log-r1", passage="Also saw presence."))
        scope = recovery()
        answer = self.read(scope)
        self.assertEqual(answer["uses"]["retire"]["goal"]["impact"], "unknown")
        self.assertEqual(answer["leads"][0]["locator"], "monitor/1")
        scope["accounted"] = {"note-1": "A second account of the first exercise."}
        answer = self.read(scope)
        self.assertEqual(len(answer["coverage"]["members"]), 4)
        self.assertEqual(answer["uses"]["retire"]["goal"]["impact"], "survives")
        self.assertEqual(len(answer["uses"]["retire"]["goal"]["withheld"]["proofs"]), 2)
