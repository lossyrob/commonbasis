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

    def test_july_inventory_cli(self):
        run = subprocess.run(
            [sys.executable, "-B", "delivery/preflight.py", "july.json"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        result = json.loads(run.stdout)
        self.assertEqual({name: item["decision"] for name, item in result.items()},
                         {"estuary": "wait", "upland": "advance",
                          "summit": "advance", "north": "wait"})
        self.assertIn("island/my-cluster", result["estuary"]["reason"])
        self.assertIn("0.47.0", result["summit"]["reason"])
        self.assertIn("wind/my-cluster", result["north"]["reason"])
        self.assertIn("0.46.1", result["north"]["reason"])

    def test_new_target_keeps_source_and_evidence_checks(self):
        operator = deepcopy(self.inventory["operators"][2])
        operator["target"] = "0.47.0"
        operator["current"] = "0.45.0"
        result = screen({"operators": [operator]})["summit"]
        self.assertEqual(result["decision"], "wait")
        self.assertIn("Source Strimzi 0.45.0", result["reason"])

        operator["current"] = "0.45.1"
        del operator["resources"][0]["status"]["kafkaVersion"]
        result = screen({"operators": [operator]})["summit"]
        self.assertEqual(result["decision"], "inspect")
        self.assertIn("status.kafkaVersion", result["reason"])

    def test_explicit_unsupported_target_does_not_fall_back(self):
        for target in ("0.45.1", "0.48.0", None, ""):
            with self.subTest(target=target):
                inventory = deepcopy(self.inventory)
                inventory["operators"][0]["target"] = target
                result = screen(inventory)
                self.assertEqual(result["estuary"]["decision"], "inspect")
                self.assertIn("requested target", result["estuary"]["reason"])
                self.assertEqual(result["upland"]["decision"], "advance")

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
