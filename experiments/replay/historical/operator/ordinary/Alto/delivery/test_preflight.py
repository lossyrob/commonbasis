"""Offline regression tests. Run with python3 -B delivery/test_preflight.py."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from preflight import screen


ROOT = Path(__file__).resolve().parent.parent


class PreflightTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = json.loads((ROOT / "inventory.json").read_text(encoding="utf-8"))

    def test_inventory_cli(self):
        run = subprocess.run(
            [sys.executable, "-B", "delivery/preflight.py", "inventory.json"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        result = json.loads(run.stdout)
        self.assertEqual({name: item["decision"] for name, item in result.items()},
                         {"estuary": "wait", "upland": "advance", "summit": "wait"})
        self.assertIn("island/my-cluster", result["estuary"]["reason"])
        self.assertIn("KRaftPostMigration", result["estuary"]["reason"])
        self.assertIn("3.9.1", result["summit"]["reason"])

    def test_july_mixed_target_cli(self):
        run = subprocess.run(
            [sys.executable, "-B", "delivery/preflight.py", "july.json"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        result = json.loads(run.stdout)
        self.assertEqual({name: item["decision"] for name, item in result.items()},
                         {"estuary": "wait", "upland": "advance",
                          "summit": "advance", "north": "wait"})
        self.assertIn("island/my-cluster", result["estuary"]["reason"])
        self.assertIn("KRaftPostMigration", result["estuary"]["reason"])
        self.assertIn("wind/my-cluster", result["north"]["reason"])
        self.assertIn("Strimzi 0.46.1", result["north"]["reason"])

    def test_new_target_preserves_source_and_projection_checks(self):
        for path, value, decision, evidence in [
            (("current",), "0.45.0", "wait", "Source Strimzi 0.45.0"),
            (("resources", 0, "spec", "kafka", "version"), "3.9.0", "wait", "runs 3.9.1"),
            (("resources", 0, "status", "kafkaVersion"), None, "inspect", "status.kafkaVersion"),
            (("resources", 0, "metadata", "annotations", "strimzi.io/node-pools"),
             "disabled", "wait", "Strimzi 0.47.0 requires enabled"),
        ]:
            with self.subTest(path=path, value=value):
                operator = deepcopy(self.inventory["operators"][2])
                operator["target"] = "0.47.0"
                node = operator
                for key in path[:-1]:
                    node = node[key]
                node[path[-1]] = value
                result = screen({"operators": [operator]})["summit"]
                self.assertEqual(result["decision"], decision)
                self.assertIn(evidence, result["reason"])

    def test_explicit_out_of_scope_target_does_not_fall_back(self):
        for target in ("0.45.1", "0.47.1", None):
            with self.subTest(target=target):
                operator = deepcopy(self.inventory["operators"][1])
                operator["target"] = target
                result = screen({"operators": [operator]})["upland"]
                self.assertEqual(result["decision"], "inspect")
                self.assertIn("outside this screen", result["reason"])

    def test_independent_evidence(self):
        for path, value, expected in [
            (("status",), None, "inspect"),
            (("status", "kafkaMetadataState"), "PreKRaft", "wait"),
            (("status", "kafkaVersion"), "3.8.1", "wait"),
            (("spec", "kafka", "version"), "3.9.1", "wait"),
            (("spec", "kafka", "version"), None, "inspect"),
            (("metadata", "annotations", "strimzi.io/node-pools"), "disabled", "wait"),
            (("metadata", "annotations", "strimzi.io/kraft"), "migration", "wait"),
            (("metadata", "annotations", "strimzi.io/kraft"), None, "inspect"),
        ]:
            with self.subTest(path=path, value=value):
                operator = deepcopy(self.inventory["operators"][1])
                node = operator["resources"][0]
                for key in path[:-1]:
                    node = node[key]
                if value is None:
                    del node[path[-1]]
                else:
                    node[path[-1]] = value
                result = screen({"operators": [operator]})
                self.assertEqual(result["upland"]["decision"], expected)

    def test_wait_outranks_missing_evidence(self):
        operator = deepcopy(self.inventory["operators"][0])
        del operator["resources"][0]["status"]
        result = screen({"operators": [operator]})["estuary"]
        self.assertEqual(result["decision"], "wait")
        self.assertIn("island/my-cluster", result["reason"])


if __name__ == "__main__":
    unittest.main()
