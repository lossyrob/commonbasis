"""Predictions from the West declarations, including paths the exploratory filter misses."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

import basis
import focus
from investigate import digest, encode
from test_projection import Feed
from test_support import OBJECTION, WEST, recovery
import upkeep


class Focus(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.host = Feed(tmp.name)
        self.scope = recovery()
        self.origins = self.scope["origins"] = {}
        evidence = self.scope["evidence"]
        for name, description in evidence["sources"].items():
            claims = {k: v["claims"][name] for k, v in evidence["records"].items() if name in v["claims"]}
            self.host.append(dict(note=encode(dict(source=description, claims=claims)).decode(),
                                  source="drill/"+name, source_revision="v1"))
            self.origins[name] = dict(receipt=self.host.events[-1]["receipt"])
        self.policy = dict(ttl=90, budget=4_000_000, descriptions={"west": "West drill"},
                           variants={"west": {"separate": dict(recovery("independent"), origins=self.origins)}})
        self.query = dict(sql="SELECT event FROM knowledge WHERE execution_id=:run AND kind='objection' ORDER BY event",
                          params={"run": upkeep.execution_id(WEST)}, key=["event"], proof="west")
        self.host.view.update(focus=self.policy,
                              queries={"west": dict(sql="SELECT event FROM knowledge ORDER BY event",
                                                    key=["event"], scope=self.scope)})

    def call(self, op, **kwargs):
        return basis.handle(self.host, "read", dict(op=op, **kwargs))

    def ask(self, name="first", **kwargs):
        return self.call("focus", query=self.query, save=True, request_id=name, **kwargs)

    def test_west(self):
        chart = self.call("orient", clue="west")
        self.assertEqual(chart["questions"][0]["name"], "west")
        first = self.ask()
        self.assertFalse(first["incomplete"])
        self.assertLessEqual(len(encode(first)), 4096)
        self.assertEqual(first["rows"], 0)
        self.assertIn("east", first["brief"]["unknown"]["route"])
        self.assertFalse(first["brief"]["lost"])
        expanded = self.call("expand", before=first["ref"], uses=["waiver", "retire"],
                             sources=list(self.origins), vary="separate")
        self.assertEqual(self.host.focus_cost["query_steps"], 0)
        for name, origin in self.origins.items():
            opened = expanded["originals"][name]
            self.assertEqual(opened["receipt"], origin["receipt"])
            self.assertEqual(opened["status"], "opened")
            self.assertEqual(opened["note"], self.host.events[opened["event"]-1]["finding"]["note"])
        quiet = self.call("refresh-focus", before=first["ref"], save=True, request_id="same")
        self.assertEqual(quiet["changes"]["evidence"]["obligations"], [])
        self.assertEqual(self.host.focus_cost["continuity"], 1)
        for _ in range(500):
            self.host.append()
        self.host.append(upkeep.finding(OBJECTION))
        changed = self.call("refresh-focus", before=quiet["ref"], save=True, request_id="changed")
        self.assertEqual(self.host.focus_cost["decoded"], 501)
        self.assertEqual(changed["rows"], 1)
        self.assertFalse(changed["incomplete"], changed)
        self.assertLessEqual(len(encode(changed["brief"])), 2048)
        self.assertEqual(changed["brief"]["lost"]["citation"], [["waiver", "first"], ["waiver", "second"]])
        self.assertIn("retire", changed["brief"]["lost"]["goal"])
        self.assertIn("presence", changed["obligations"]["survives"]["goal"])
        expanded = self.call("expand", before=changed["ref"], uses=["retire", "waiver"], vary="separate")
        self.assertEqual(expanded["opposing"][0]["event"], 505)
        self.assertEqual(expanded["selected"]["retire"]["goal"]["impact"], "lost_last")
        other = expanded["variation"]["selected"]
        self.assertEqual(other["retire"]["goal"]["impact"], "survives")
        self.assertEqual(other["waiver"]["citations"]["first"]["impact"], "lost_last")
        self.assertEqual(other["waiver"]["citations"]["second"]["impact"], "survives")

    def test_read_only_no_save_at_exact_prefix(self):
        for k in ("ttl", "budget"):
            self.policy.pop(k)
        p = self.call("focus", query=self.query)
        self.assertNotIn("key", p["ref"])
        self.assertFalse((self.root / "focus.sqlite").exists())
        self.host.append(upkeep.finding(OBJECTION))
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("expand", before=p["ref"])
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("refresh-focus", before=p["ref"], query=dict(self.query, sql=self.query["sql"]+" "))
        q = self.call("refresh-focus", before=p["ref"], query=self.query)
        self.assertEqual(len(self.host.focus_cost["passes"]), 2)
        self.assertGreater(self.host.focus_cost["comparison"], 0)
        self.assertEqual(q["rows"], 1)
        self.assertIn("retire", q["brief"]["lost"]["goal"])
        old = self.call("expand", before=p["ref"], query=self.query, uses=["retire"])
        self.assertEqual(old["later"], q["at"])
        self.assertEqual(old["selected"]["retire"]["goal"]["impact"], "survives")
        self.assertFalse((self.root / "focus.sqlite").exists())
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.ask()
        with TemporaryDirectory() as tmp, mock.patch.dict(self.host.view, directory=tmp, generation="2"):
            with self.assertRaisesRegex(ValueError, "unavailable"):
                self.call("expand", before=p["ref"], query=self.query)

    def test_empty_filter_and_missing_rule(self):
        self.host.append(upkeep.finding(OBJECTION))
        del self.scope["checks"]["waiver"]["citations"]["first"]
        query = dict(sql="SELECT event FROM events WHERE event<1 ORDER BY event", proof="west")
        r = self.call("focus", query=query)
        self.assertEqual(r["rows"], 0)
        self.assertFalse(r["brief"]["gaps"])
        self.assertIn(["waiver", "first"], r["brief"]["unknown"]["citation"])
        self.assertIn("retire", r["brief"]["lost"]["goal"])
        self.assertIn("receipt", r["brief"]["contrary"][0]["reason"])
        expanded = self.call("expand", before=r["ref"], query=query, uses=["waiver"],
                             traces=[["waiver", "citation", "first"]])
        self.assertEqual(expanded["opposing"][0]["receipt"], self.host.events[-1]["receipt"])
        self.assertEqual(expanded["traces"][0]["result"]["stated"]["gap"], "missing rule")
        query.pop("proof")
        exploratory = self.call("focus", query=query)
        self.assertEqual(exploratory["brief"]["status"], "exploratory only")
        self.assertNotIn("survives", exploratory["brief"])

    def test_join_witnesses_keep_both_bindings_and_direction(self):
        evidence = self.scope["evidence"]
        evidence["attributes"] = {k: {"time": v} for k, v in (("early", "1"), ("first", "2"),
                                                                ("second", "3"))}
        rule = self.scope["libraries"][0]["definitions"]["recovery"]
        rule["test"] = ["some", "x", ["some", "y", ["before", "x", "y", "time"]]]
        p = self.ask()
        expected = [["early", "first"], ["early", "second"], ["first", "second"]]
        self.assertEqual(p["witnesses"]["retire"], expected)
        result = self.call("expand", before=p["ref"], uses=["retire", "waiver"])
        goal = result["selected"]["retire"]["goal"]
        self.assertEqual(goal["witnesses"], expected)
        self.assertEqual([pair[0][:3] for pair in goal["joins"]["withheld"]],
                         [[a, "before", b] for a, b in expected])
        evidence["attributes"]["first"]["time"] = "4"
        self.policy["history"] = [p["versions"]["query"]]
        changed = self.call("refresh-focus", before=p["ref"])
        diff, = [item for item in changed["changes"]["meaning"]["obligations"]
                 if item["id"] == ["retire", "goal"]]
        self.assertEqual(diff["withheld"]["after_joins"][-1][0][:3], ["second", "before", "first"])

    def test_witness_move_under_surviving_goal(self):
        self.host.view["queries"]["west"]["scope"] = dict(recovery("independent"), origins=self.origins)
        self.policy["variants"]["west"]["combined"] = self.scope
        p = self.ask()
        self.host.append(upkeep.finding(OBJECTION))
        q = self.call("refresh-focus", before=p["ref"], save=True, request_id="change")
        self.assertFalse(q["incomplete"])
        self.assertIn("retire", q["brief"]["survives"]["goal"])
        delta, = [d for d in q["changes"]["evidence"]["obligations"] if d["id"] == ["retire", "goal"]]
        self.assertEqual(delta["before"], delta["after"])
        self.assertEqual(delta["withheld"], dict(before=[["first"], ["second"]], after=[["second"]]))
        selected = self.call("expand", before=q["ref"], uses=["retire"], sources=["control"], vary="combined")
        self.assertEqual(selected["selected"]["retire"]["goal"]["witnesses"], [["second"]])
        self.assertEqual(selected["variation"]["selected"]["retire"]["goal"]["impact"], "lost_last")
        for key in ("retrieved", "validation_steps", "candidates", "comparison", "continuity"):
            self.assertGreater(self.host.focus_cost[key], 0, key)
        self.assertEqual(self.host.focus_cost["query_steps"], 0)

    def test_granted_definition_change_and_revoked_history(self):
        p = self.ask()
        self.host.append(upkeep.finding(OBJECTION))
        self.host.view["queries"]["west"]["scope"] = dict(recovery("independent"), origins=self.origins)
        args = dict(before=p["ref"], save=True, request_id="paired")
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("refresh-focus", **args)
        self.policy["history"] = [p["versions"]["query"]]
        q = self.call("refresh-focus", **args)
        self.assertEqual(len(self.host.focus_cost["passes"]), 1)
        for axis, result in (("evidence", "lost_last"), ("meaning", "survives")):
            delta, = [d for d in q["changes"][axis]["obligations"] if d["id"] == ["retire", "goal"]]
            self.assertEqual(delta["after"], result)
        self.assertEqual(self.call("refresh-focus", retry=True, **args), q)
        del self.policy["history"]
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("refresh-focus", retry=True, **args)
        with mock.patch.dict(self.host.view, author=False), self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("expand", before=q["ref"])

    def test_retry_head_advance_withdraw_expire_evict(self):
        with mock.patch("focus.time.time", return_value=100):
            old = self.ask()
            self.assertEqual(self.ask(retry=True), old)
            with self.assertRaisesRegex(ValueError, "unavailable"):
                self.ask(at=old["at"], retry=True)
            self.host.append(upkeep.finding(OBJECTION))
            recovered = self.ask(retry=True)
            self.assertEqual(recovered["ref"], old["ref"])
            self.assertEqual(recovered["brief"]["later"], self.host.head()["pin"])
            with mock.patch.dict(self.host.view, queries={}), self.assertRaisesRegex(ValueError, "unavailable"):
                self.call("expand", before=old["ref"])
        with mock.patch("focus.time.time", return_value=190):
            with self.assertRaisesRegex(ValueError, "unavailable"):
                self.ask(retry=True)
            self.ask(name="another")
            with self.assertRaisesRegex(ValueError, "unavailable"):
                self.ask(retry=True)
        self.policy["budget"] = 50
        over = self.ask(name="tiny")
        self.assertNotIn("key", over["ref"])
        self.assertIn("over budget", over["retention"])
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.ask(name="tiny", retry=True)

    def test_same_pin_swap_access_race_and_interval_loss(self):
        first = self.ask()
        last = self.host.events[-1]["finding"]
        with mock.patch.dict(last, note="different"), self.assertRaisesRegex(ValueError, "changed boundary"):
            self.call("refresh-focus", before=first["ref"])
        self.assertEqual(self.ask(retry=True), first)
        self.host.race = True
        historical = self.call("refresh-focus", before=first["ref"])
        self.assertEqual(historical["later"], self.host.head()["pin"])
        self.assertEqual(historical["at"], first["at"])
        for _ in range(500):
            self.host.append()
        self.host.interrupt = True
        with self.assertRaisesRegex(ValueError, "page lost"):
            self.call("refresh-focus", before=first["ref"])
        self.host.interrupt = False
        advanced = self.call("refresh-focus", before=first["ref"])
        self.assertEqual(advanced["rows"], 1)
        self.assertEqual(self.host.focus_cost["decoded"], 501)
        previous = self.host.head
        calls = []

        def revoke():
            calls.append(1)
            if len(calls) == 2:
                self.host.view["author"] = False
            return previous()

        with mock.patch.object(self.host, "head", revoke), self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("focus", query=self.query)

    def test_later_decoder_and_unreproducible_no_save(self):
        saved = self.ask()
        unsaved = self.call("focus", query=self.query)
        with mock.patch("projection.FORMAT", "next"):
            changed = self.call("refresh-focus", before=saved["ref"])
            self.assertIn("mixed", changed["changes"])
            with self.assertRaisesRegex(ValueError, "unavailable"):
                self.call("refresh-focus", before=unsaved["ref"], query=self.query)

    def test_oversized_brief_and_trace(self):
        self.scope["evidence"]["scope"] = "wide" * 900
        limited = self.ask()
        self.assertTrue(limited["incomplete"])
        self.assertNotIn("obligations", limited)
        self.assertNotIn("survives", limited["brief"])
        self.assertLess(len(encode(limited)), 4096)
        self.assertIn("traces", self.call("expand", before=limited["ref"], traces=[["retire", "goal"]]))

    def test_conflict_apparent_despite_alternative_witness(self):
        first = self.scope["evidence"]["records"]["first"]
        first["claims"]["monitor"] = ["!isolated"]
        answer = self.ask()
        self.assertIn("retire", answer["brief"]["survives"]["goal"])
        self.assertIn(["waiver", "first"], answer["brief"]["unknown"]["citation"])
        self.assertEqual(answer["brief"]["contrary"], [dict(observation="first", atom="isolated",
                                                            supporting=["control"], opposing=["monitor"])])

    def test_orient_typed_keys_and_selected_only(self):
        self.host.append(upkeep.finding(OBJECTION))
        execution = self.call("orient", clue=WEST)
        self.assertEqual(execution["event_ids"]["knowledge.execution_id"], [5])
        source = self.call("orient", clue="drill/log")
        self.assertEqual(source["event_ids"]["events.source"], [1])
        receipt = self.call("orient", clue=self.origins["log"]["receipt"])
        self.assertEqual(receipt["event_ids"]["events.receipt"], [1])
        self.origins["log"]["part"] = "Isolated test log v1"
        r = self.ask()
        reading = self.call("expand", before=r["ref"], sources=["log"])
        self.assertEqual(reading["originals"]["log"]["note"], "Isolated test log v1")
        self.policy["variants"]["west"]["separate"]["conditions"] = {}
        with self.assertRaisesRegex(ValueError, "fixed inputs"):
            self.call("expand", before=r["ref"], uses=["retire"], vary="separate")

    def test_expiry_during_release_and_prior_material(self):
        with mock.patch("focus.time.time", return_value=100):
            first = self.ask()
        with mock.patch("focus.time.time", return_value=150):
            self.call("refresh-focus", before=first["ref"], save=True, request_id="history")
        with mock.patch("focus.time.time", return_value=191), self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("refresh-focus", before=first["ref"], save=True, request_id="history", retry=True)
        with mock.patch("focus.time.time", side_effect=[189, 191]), self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("expand", before=first["ref"], uses=["retire"])

    def test_named_explicit_reconstruction_and_budget_eviction(self):
        self.policy["budget"] = 90000

        def named(key):
            return self.call("focus", query={"name": "west"}, save=True, request_id=key)
        p = named("a")
        named("b")
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("expand", before=p["ref"])
        reconstructed = self.call("expand", before=p["ref"], query={"name": "west"}, uses=["retire"])
        self.assertEqual(reconstructed["selected"]["retire"]["goal"]["impact"], "survives")
        self.assertGreater(self.host.focus_cost["query_steps"], 0)

    def test_supplied_missing_and_denied_bindings(self):
        del self.origins["log"]
        self.origins["control"] = dict(receipt="missing")
        p = self.ask()
        r = self.call("expand", before=p["ref"], sources=["log", "control"])
        self.assertEqual(r["originals"]["log"]["status"], "supplied")
        self.assertEqual(r["originals"]["control"]["status"], "unavailable")
        self.assertIn("missing origin missing", r["gaps"])
        with mock.patch.object(self.host, "deny", True), self.assertRaisesRegex(ValueError, "access denied"):
            self.call("expand", before=p["ref"])
        self.assertEqual(self.host.focus_cost["retrieved"], 0)
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("expand", before=dict(p["ref"], digest="invalid"))
        with self.assertRaisesRegex(ValueError, "operation not permitted"):
            basis.handle(self.host, "maintain", dict(op="focus", query=self.query))

    def test_named_orient_joins_but_never_promotes_hits(self):
        first = self.call("orient", clue="drill/control")
        self.assertEqual(first["event_ids"]["events.source"], [2])
        self.assertEqual(first["questions"][0]["matched"], ["bound source"])
        for _ in range(10):
            self.host.append(dict(note="No supporting observation.", source="drill/control"))
        hit = self.call("orient", clue="drill/control")
        self.assertIn("events.source", hit["overflow"])
        self.assertEqual(len(hit["event_ids"]["events.source"]), 8)
        self.assertNotIn("obligations", hit)
        execution = self.call("orient", clue=WEST)
        self.assertEqual(execution["questions"][0]["matched"], ["execution"])
        self.assertFalse(execution["event_ids"])

    def test_authorized_reference_requires_an_opened_bound_receipt(self):
        first = self.ask()
        ref = dict(event=2, use="waiver")
        with self.assertRaisesRegex(ValueError, "open an unambiguous receipt"):
            self.call("expand", before=first["ref"], uses=["waiver"], sources=["log"], reference=ref)
        selected = self.call("expand", before=first["ref"], uses=["waiver"],
                             sources=["control"], reference=ref)
        r = selected["reference"]
        self.assertEqual(r["original"]["receipt"], self.origins["control"]["receipt"])
        self.assertEqual(r["matches"], 0)
        self.assertEqual(r["at"], first["at"])
        self.assertNotIn(self.query["sql"], encode(r).decode())
        self.assertNotIn(first["ref"]["key"], encode(r).decode())

    def test_reimport_checks_retained_chain_before_comparing(self):
        p = self.ask()
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.call("expand", before=p["ref"], query={"name": "west"})
        self.host.events[0]["finding"]["note"] = "changed earlier source"
        self.host.append()
        with mock.patch("projection.FORMAT", "rebuild"), self.assertRaisesRegex(ValueError, "earlier history"):
            self.call("refresh-focus", before=p["ref"])
