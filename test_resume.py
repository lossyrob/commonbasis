"""Return comparisons at an unchanged pin, on new arrivals and after interrupted refreshes."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import basis
import inquiry
from investigate import digest
import participate
import resume
import test_participate
from test_support import OBJECTION
import upkeep


class Returns(unittest.TestCase):
    def setUp(self):
        p = self.p = test_participate.Participant()
        p.setUp()
        self.addCleanup(p.doCleanups)
        self.host = p.feed
        self.query = dict(name="west", use="waiver")
        self.host.view["queries"]["west"]["sql"] = (
            "SELECT event FROM knowledge WHERE kind='objection' ORDER BY event")
        self.host.append()

    def read(self, **args):
        return basis.handle(self.host, "read", dict(op="resume", **args))

    def call(self, **args):
        return participate.handle(self.p.guard(view=True), args)

    def prepare(self, **args):
        return self.call(op="prepare-return", query=self.query, **args)

    @staticmethod
    def token(result):
        return dict(op="check-return", answer=result["answer"], prepared=result["prepared"])

    def archive(self):
        view = self.host.view
        view["queries"]["old"] = deepcopy(view["queries"]["west"])
        view["focus"]["history"] = [digest(inquiry.recipe(view, "west"))]

    def test_changed_coverage_and_new_match_even_when_route_is_unchanged(self):
        old = self.read(query=self.query)
        self.assertEqual(self.read(before=old["ref"]), dict(at=old["at"], unchanged=True))
        self.host.append()
        self.assertTrue(self.read(before=old["ref"])["unchanged"])
        changed = dict(old["ref"], at=self.host.head()["pin"])
        self.assertTrue(self.read(before=changed)["answer"]["baseline_gap"])
        self.archive()
        scope = self.host.view["queries"]["west"]["scope"]
        scope["evidence"]["scope"] = "Amended qualifying text elsewhere in the source."
        now = self.read(before=old["ref"])["answer"]
        self.assertIn("coverage", now["changed"])
        self.assertEqual(now["work"], old["answer"]["work"])
        self.host.append(upkeep.finding(dict(OBJECTION, subjects=["other-name"])))
        disputed = self.read(before=old["ref"])["answer"]
        self.assertEqual((disputed["previous_rows"], disputed["rows"]), (0, 1))
        self.assertIn("search", disputed["changed"])
        self.assertIn("cite:first", disputed["previous"])
        self.host.view["focus"].pop("history")
        self.assertTrue(self.read(before=old["ref"])["answer"]["baseline_gap"])

    def test_short_request_requires_exact_reconstruction(self):
        old = self.read(query=self.query)
        short = old["probe"]
        self.assertTrue(self.read(probe=short)["unchanged"])
        self.assertTrue(self.read(probe=dict(short, version="0" * 64))["incomplete"])
        with self.assertRaises(ValueError):
            self.call(op="prepare-return", probe=short)
        self.assertNotIn("probe", self.prepare())
        self.host.append()
        self.assertTrue(self.read(probe=short)["unchanged"])
        self.host.append(upkeep.finding(OBJECTION))
        self.assertEqual(self.read(probe=short)["answer"], self.read(before=old["ref"])["answer"])
        self.host.view["focus"]["descriptions"] = {"west": "Other purpose."}
        self.assertIn("retry", self.read(probe=short))
        self.assertIn("description", self.read(before=old["ref"])["answer"]["changed"])
        self.host.view["focus"]["descriptions"].clear()
        self.archive()
        self.host.view["queries"]["west"]["scope"]["checks"]["waiver"]["goal"] = "presence"
        self.assertIn("retry", self.read(probe=short))
        self.assertIn("rule", self.read(before=old["ref"])["answer"]["changed"])

    def test_description_rule_and_display(self):
        first = self.prepare()
        token = self.token(first)
        self.assertFalse(self.call(**token)["hold"])
        self.archive()
        # Change an unused definition. The authority must still bind the full rule set.
        lib = self.host.view["queries"]["west"]["scope"]["libraries"][0]
        lib["definitions"]["east"]["why"] = "New rule context."
        self.assertTrue(self.call(**token)["hold"])
        current = self.prepare()
        self.assertEqual(first["answer"]["work"], current["answer"]["work"])
        self.assertFalse(self.call(**self.token(current))["hold"])
        swapped = dict(self.token(current), answer=first["answer"])
        self.assertEqual(self.call(**swapped)["reasons"], ["display"])
        self.host.view["focus"]["descriptions"] = {"west": "Different purpose."}
        self.assertTrue(self.call(**self.token(current))["hold"])

    def test_owner_return_after_description_change(self):
        descriptions = self.host.view["focus"]["descriptions"] = {"west": "Earlier purpose."}
        first = self.prepare()
        choice = dict(date=upkeep.clock(), position="provisional", grounds="Check again",
                      source="issue/12", revision="2", passage="Verify original")
        self.call(**dict(self.token(first), op="record-return", choice=choice))
        descriptions["west"] = "Amended purpose."
        self.assertTrue(self.call(**self.token(first))["hold"])
        fresh = self.prepare()
        self.assertEqual(fresh["answer"]["changed"], ["description"])
        self.assertFalse(self.call(**self.token(fresh))["hold"])
        tampered = dict(first["ref"], description="Altered")
        self.assertIn("baseline_gap", self.read(before=tampered)["answer"])

    def test_full_prefix_authority_and_recording(self):
        with self.assertRaises(ValueError):
            participate.handle(self.p.guard(), dict(op="resume", query=self.query))
        guard = self.p.guard(view=True)
        with patch.object(guard, "can", side_effect=lambda k: k == "full-prefix"):
            with self.assertRaises(ValueError):
                participate.handle(guard, dict(op="prepare-return", query=self.query))
        with patch.object(guard, "can", side_effect=lambda k: k != "record"):
            checked = participate.handle(guard, dict(op="prepare-return", query=self.query))
            with self.assertRaises(ValueError):
                participate.handle(guard, dict(self.token(checked), op="record-return", choice={}))
        self.p.given["until"] = "2020-01-01T00:00:00Z"
        self.assertEqual(self.prepare()["reasons"], ["expired"])

    def test_unavailable_input_and_size_never_give_advice(self):
        first = self.prepare()
        self.host.append(dict(note="Independent challenge", source="checklist/waiver"))
        now = self.prepare(before=first["ref"])
        self.assertTrue(now["hold"])
        self.assertEqual(now["answer"]["review"], [2])
        self.assertNotIn("prepared", now)
        self.host.view["focus"]["descriptions"] = {"west": "x" * resume.LIMIT}
        large = self.prepare()
        self.assertTrue(large["answer"]["incomplete"])
        self.assertNotIn("work", large["answer"])
        self.assertNotIn("prepared", large)
        challenge = basis.handle(self.host, "read", dict(op="expand-return", cell="sources", offset=1))
        self.assertEqual(challenge["events"][0]["finding"]["note"], "Independent challenge")
        earlier = basis.handle(self.host, "read", dict(op="expand-return", cell="sources", at=first["at"]))
        self.assertEqual(earlier["total"], 1)
        self.assertNotIn("answer", earlier)

    def test_stopped_refresh_keeps_owner_assessment_and_authoritative_history(self):
        first = self.prepare()
        choice = dict(date=upkeep.clock(), position="provisional", grounds="Check again",
                      source="issue/12", revision="2", passage="Verify original")
        record = self.call(**dict(self.token(first), op="record-return", choice=choice))
        for _ in range(501):
            self.host.append()
        self.host.interrupt = True
        with self.assertRaisesRegex(ValueError, "page lost"):
            self.prepare()
        self.host.interrupt = False
        self.host.append(upkeep.finding(OBJECTION))
        for _ in range(2):
            current = self.prepare()
            self.assertEqual(current["answer"]["assessment"]["recorded"], record["recorded"])
            self.assertEqual(current["answer"]["since"], first["at"])
            self.assertIn("search", current["answer"]["changed"])
            self.assertFalse(self.call(**self.token(current))["hold"])
        # The warm projection's final event alone would still agree.
        self.host.events[0]["finding"]["note"] = "Replaced origin."
        with self.assertRaisesRegex(ValueError, "history|boundary"):
            self.call(**self.token(current))

    def test_all_four_cells_and_separate_rules(self):
        first = self.read(query=self.query)
        self.archive()
        self.host.append(upkeep.finding(OBJECTION))
        current = self.host.view["queries"]["west"]["scope"]
        current["checks"]["waiver"]["goal"] = "presence"
        for name in resume.CELLS:
            with self.subTest(cell=name):
                cell = basis.handle(self.host, "read", dict(op="expand-return", query=self.query,
                                                          before=first["ref"], cell=name))
                self.assertEqual(bool(cell["reading"]["matches"]), name.startswith("new/"))
                check = cell["premises"]["checks"]["waiver"]
                self.assertEqual(check["goal"], "presence" if name.endswith("new") else "recovery")
                selected = cell["selected"]["waiver"]
                self.assertEqual(selected["goal"]["withheld"] == "supported", name != "new/old")
                self.assertEqual(selected["citations"]["first"]["withheld"] == "supported",
                                 name.startswith("old/"))
                self.assertNotIn("sql", cell)

    def test_external_context_at_unchanged_store(self):
        source = dict(source="docs/history", revision="v1", digest=digest("original"))
        self.p.given["returning"] = inputs = dict(format=1, objective="Verify the startup condition",
            scope="West", why="Deadline tomorrow", rule="r1", artifact="v1", sources=[source])
        first = self.prepare()
        self.assertFalse(self.call(**self.token(first))["hold"])
        source["digest"] = digest("new text beyond unchanged excerpt")
        self.assertEqual(self.call(**self.token(first))["reasons"], ["mandate"])
        current = self.prepare(before=first["ref"])
        self.assertIn("sources", current["answer"]["changed"])
        self.assertEqual(first["answer"]["work"], current["answer"]["work"])
        tampered = deepcopy(first["ref"])
        tampered["inputs"].update(current["ref"]["inputs"])
        with self.assertRaises(ValueError):
            self.prepare(before=tampered)
        with self.assertRaises(ValueError):
            self.call(op="prepare", query=dict(name="west"))
        inputs["format"] = True
        with self.assertRaises(ValueError):
            self.prepare()


if __name__ == "__main__":
    unittest.main()
