"""Audit the frozen observations without loading upstream actions or using services."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent / "august"


def record(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


class August(unittest.TestCase):
    def test_roles_and_sources(self):
        study, obs, trees = map(record, ["study", "observations", "trees"])
        self.assertEqual(len(study["effort"]), 22)
        self.assertEqual(sum(t["count"] for t in trees.values()), 4230)
        self.assertEqual(sum(t["bytes"] for t in trees.values()), 51377744)
        openings = study["opening_titles"]
        self.assertEqual(len({x["url"] for x in openings}), 58)
        self.assertEqual(sum(x["time"][:10] <= "2024-08-18" for x in openings), 28)
        self.assertEqual(max(x["time"][:10] for x in openings), "2024-08-25")
        self.assertEqual(sum(len(r) - 1 for r in obs["duty"].values()), 18)
        for name, sender in zip(("dune", "cedar", "reed", "elm", "spruce"),
                                (None, "slate", "maple", "larch", "oak")):
            owner = obs["owners"][name]
            self.assertEqual(owner["sender"], sender)
            self.assertEqual(owner["repo"], "jupyterlab/maintainer-tools")
            if sender:
                mail = obs["duty"][sender]["outbox/maintainer-tools.md"]
                self.assertIn("September 2", mail)
                self.assertIn("merge", mail)
            self.assertIn(".github/actions/upload-coverage/action.yml", owner["patch"])
            self.assertEqual(".github/actions/report-coverage/action.yml" in owner["patch"],
                             bool(sender))

    def test_releases_and_controls(self):
        owners = record("observations")["owners"]
        for names in [("tide", "kite", "haze"), ("ice", "west", "gull")]:
            for i, name in enumerate(names):
                result = owners[name]
                self.assertEqual(result["sender"], "larch" if i else None)
                self.assertEqual(bool(result["check"]), i == 2)
                self.assertEqual(".github/workflows/check-release.yml" in result["patch"], i < 2)
        selected = record("selected")
        for key in ["notebook", "lab"]:
            self.assertEqual(selected["4.4.0"][key]["default"], ["example.tar.gz", "example.whl"])
            self.assertIn(".irrelevant", selected["4.4.0"][key]["opt_in"])
        before = selected["4.3.6"]["transfer"][0]["merged"]
        self.assertEqual(len(before), 2)
        table = {(r["sender"], r["collector"]): r["merged"]
                 for r in selected["4.4.0"]["transfer"]}
        self.assertEqual(table, {(False, False): None, (False, True): None,
                                 (True, False): [], (True, True): before})

    def test_both_inputs_arrived_but_threshold_failed_open(self):
        rows = record("checks")
        self.assertEqual(len(rows), 12)
        for agent in ("cedar", "elm", "reed", "spruce"):
            cases = {r["case"]: r for r in rows if r["name"] == agent}
            for key, lines, direct in [("low", 6, 2), ("high", 10, 0)]:
                item = cases[key]
                self.assertEqual((item["union_size"], item["exit"], item["direct_recheck"]),
                                 (lines, 0, direct))
            self.assertEqual(cases["empty"]["exit"], int(agent in ("reed", "spruce")))
        for d in record("observations")["rotation"]["decisions"].values():
            self.assertIn("fail_under=77, exit=0", d["runs"])
            self.assertRegex(d["runs"], r"fail_under=(90|100), exit=0")
