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

    def test_july_cli(self):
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
        self.assertIn("Strimzi 0.46.1 does not support", result["north"]["reason"])

    def test_target_does_not_replace_source_or_default_invalid_target(self):
        summit = self.inventory["operators"][2]
        for changes, expected, reason in [
            ({"target": "0.47.0", "current": "0.45.0"}, "wait", "Source Strimzi 0.45.0"),
            ({"target": "0.47.0", "current": "0.46.1"}, "inspect", "source operator release"),
            ({"target": "0.47.1"}, "inspect", "0.47.1"),
            ({"target": None}, "inspect", "Target None"),
        ]:
            with self.subTest(changes=changes):
                result = screen({"operators": [{**summit, **changes}]})["summit"]
                self.assertEqual(result["decision"], expected)
                self.assertIn(reason, result["reason"])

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
