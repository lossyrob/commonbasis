"""Hand expectations for one fixed inventory, including work spared."""

from copy import deepcopy
from pathlib import Path
import unittest

from compare import load
from geometry import project, walk
from reason import select
from relations import Relations

ROOT = Path(__file__).resolve().parent / "tools"
B8 = "52483285344/1/162363137091/8/verify"
W8 = "52483285344/1/162363137023/8/verify"
B10 = B8.replace("/8/", "/10/")
A8 = "52475526738/1/162337371624/8/verify"


def example(key):
    return load(ROOT / "derivation" / (key + ".json"))[0]


class Reading(unittest.TestCase):
    def setUp(self):
        self.lib = example("launcher")
        self.data = load(ROOT / "investigation" / "p13.json")[0]
        self.model = example("guide")
        self.policy = example("material")
        proposal = example("proposal")
        statuses = {c["id"]: dict(reported=None, reports=[], reconsider=[]) for c in proposal["checks"]}
        self.page = dict(entries=[dict(event=5, basis="basis", source="source", receipt="proposal",
                                       entry=dict(action=proposal))],
                         checks={"5": statuses}, matched=[5], pin="return")

    def read(self, earlier=None):
        return project(self.page, 5, self.model, self.data, [self.lib], self.policy, earlier)[0]

    def test_specific_objection_and_return(self):
        original = self.read()
        self.assertEqual(len(original["either"]["goal"]["proofs"]), 2)
        self.assertEqual(select(original, "docs/comparison.md#what-to-cite"), ["guide", "handoff"])
        self.model.update(example("objection"))
        changed = self.read(original)
        self.assertEqual(changed["guide"]["goal"]["state"], "supported")
        self.assertEqual(changed["guide"]["citation"]["state"], "conditional")
        self.assertEqual(changed["both"]["goal"]["state"], "conditional")
        diff = changed["either"]["changes"]["goal"]
        self.assertIn(B8 + " installed", diff["lost"][0])
        self.assertIn(W8 + " installed", diff["retained"][0])
        for key in ("either", "windows"):
            self.assertEqual(changed[key]["priority"]["attention"], "keep")
        for key in ("guide", "both", "handoff"):
            self.assertEqual(changed[key]["priority"]["attention"], "inspect")
        self.model.pop("challenges")
        self.assertEqual(self.read(), original)

    def test_unknown_opposition_and_exclusion(self):
        row = self.data["records"][B8]
        local = row["claims"]["98b62d9-local"]
        local.remove("installed")
        self.assertEqual(self.read()["guide"]["citation"]["state"], "unknown")
        local.append("installed")
        self.data["sources"]["other"] = "independent reviewer"
        row["claims"]["other"] = ["installed"]
        self.assertEqual(len(self.read()["either"]["goal"]["proofs"]), 2)
        row["claims"]["other"] = ["!installed"]
        result = self.read()
        self.assertEqual(result["guide"]["citation"]["state"], "conflict")
        self.assertEqual(result["windows"]["priority"]["attention"], "keep")
        row["objections"] = {"windows": "Which runner?"}
        self.assertIn("disputed_exclusion", self.read()["windows"]["signals"])

    def test_shared_inference_and_scope(self):
        self.model["challenges"] = [dict(source="98b62d9-local", atom="installed", reason="wrapper")]
        result = self.read()
        for name in ("either", "windows", "both"):
            self.assertEqual(result[name]["goal"]["state"], "conditional")
        self.model["challenges"] = [dict(unknown=True, atom="installed", reason="which invocation?")]
        self.assertIn("applicability", self.read()["windows"]["signals"])
        self.model["challenges"] = [dict(source="bad ref", atom="installed", reason="typo")]
        with self.assertRaises(ValueError):
            self.read()

    def test_exclusions_require_coverage(self):
        joint = self.read()["joint"]["goal"]
        self.assertEqual(joint["state"], "excluded")
        excluded = {(n["observation"], n["literal"]) for n in walk(joint)
                    if n.get("opposing") and n["state"] == "excluded"}
        self.assertIn((B10, "installed"), excluded)
        self.assertIn((B8, "tls"), excluded)
        self.data["records"].pop(B10)
        self.assertEqual(self.read()["joint"]["goal"]["state"], "unknown")
        self.data["inventory"].pop(B10)
        with self.assertRaisesRegex(ValueError, "membership"):
            self.read()
        self.model.pop("complete")
        result = self.read()
        self.assertEqual(result["joint"]["goal"]["state"], "unknown")
        self.assertEqual(result["guide"]["citation"]["state"], "supported")

    def test_moved_use_stable_verdict_and_intent(self):
        before = self.read()
        guide = self.model["checks"]["guide"]
        guide.update(source="elsewhere", revision="v2")
        after = self.read(before)
        self.assertEqual(select(after, "docs/comparison.md#what-to-cite"), [])
        self.assertEqual(select(after, "elsewhere"), ["guide", "handoff"])
        self.assertIn("moved", after["guide"]["signals"])
        self.assertNotIn("verdict_changed", after["guide"]["signals"])
        self.model.update(example("objection"))
        self.assertEqual(self.read()["guide"]["goal"]["state"], "supported")
        guide["goal"] = "both-v1"
        self.assertEqual(self.read()["guide"]["goal"]["state"], "conditional")
        self.model["target"] = "8b16f39"
        moved = self.read(before)
        self.assertIn("identity_unknown", moved["guide"]["signals"])
        guide["cite"] = A8
        fresh = self.read(before)["guide"]
        self.assertEqual(fresh["route"]["state"], "supported")
        self.assertIn("citation_changed", fresh["signals"])
        self.assertIn(A8 + " installed", fresh["changes"]["goal"]["gained"][0])

    def test_imports_and_termination(self):
        key = self.model["checks"]["either"]
        key["goal"] = "linux-any-v1"
        self.assertEqual(len(self.read()["either"]["goal"]["proofs"]), 2)
        key["goal"] = "linux-v1"
        self.assertEqual(len(self.read()["either"]["goal"]["proofs"]), 1)
        key["goal"] = "missing-v2"
        self.assertEqual(self.read()["either"]["route"]["state"], "untranslated")
        with self.assertRaisesRegex(ValueError, "competing"):
            Relations(self.data, self.model, [self.lib, deepcopy(self.lib)])
        engine = Relations(self.data, self.model, [self.lib])
        engine.left = 6
        with self.assertRaisesRegex(ValueError, "incomplete derivation"):
            engine.rule("joint-v1")
        self.lib["definitions"]["linux-v1"]["test"] = ["use", "linux-v1"]
        with self.assertRaisesRegex(ValueError, "recursive"):
            self.read()

    def test_meaning_and_attribution_reversal(self):
        # A peer with no dependency on installed should stay quiet.
        self.model["checks"]["both"]["goal"] = "linux-any-v1"
        initial, plan = project(self.page, 5, self.model, self.data, [self.lib], self.policy)
        meaning = self.lib["atoms"]["installed"]
        self.lib["atoms"]["installed"] = "Installed from a signed local package"
        new, revised = project(self.page, 5, self.model, self.data, [self.lib], self.policy, initial)
        self.assertNotEqual(plan["results"][1]["revision"], revised["results"][1]["revision"])
        self.assertEqual(plan["results"][3], revised["results"][3])
        self.lib["atoms"]["installed"] = meaning
        for reading in (new, self.read(new)):
            self.assertIn("requirement_changed", reading["guide"]["signals"])
            self.assertEqual(reading["guide"]["priority"]["attention"], "inspect")
            self.assertEqual(reading["both"]["priority"]["attention"], "keep")

        # Change only the attribution of one retained premise. Keep !tls at its source.
        row = self.data["records"][B8]["claims"]
        before = deepcopy(self.data)
        row["98b62d9-local"].remove("installed")
        row["new"] = ["installed"]
        self.data["sources"]["new"] = "Independent inspection"
        changed = self.read(initial)
        self.data = before
        for reading in (changed, self.read(changed)):
            guide = reading["guide"]
            self.assertIn("origins_changed", guide["signals"])
            self.assertEqual(guide["changes"]["reattributed"], [B8 + " installed"])
            self.assertEqual(guide["priority"]["attention"], "inspect")
            self.assertEqual(guide["goal"]["proofs"], initial["guide"]["goal"]["proofs"])
            self.assertEqual(reading["windows"]["priority"]["attention"], "keep")
        self.assertEqual(initial, self.read())

    def test_joint_identity(self):
        self.lib["definitions"]["pair-v1"] = dict(
            slots=["a", "b"], author="test", why="compare two distinct exercises in order",
            test=["all", ["distinct", "a", "b"], ["same", "a", "b", "job"],
                  ["before", "a", "b", "step"]])
        self.data["attributes"] = {B8: {"step": "8"}, B10: {"step": "10"}}

        def pair(a, b):
            return Relations(self.data, self.model, [self.lib]).rule("pair-v1", a, b)["state"]

        self.assertEqual(pair(B8, B10), "unknown")
        for row in self.data["attributes"].values():
            row["job"] = "162363137091"
        self.assertEqual(pair(B8, B10), "supported")
        self.assertEqual(pair(B10, B8), "excluded")
        self.assertEqual(pair(B8, B8), "excluded")
