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
        self.assertTrue(all(set(item) == {"decision", "reason"} for item in result.values()))
        self.assertIn("0.46.1", result["upland"]["reason"])
        self.assertIn("0.47.0", result["summit"]["reason"])
        self.assertIn("island/my-cluster", result["estuary"]["reason"])
        self.assertIn("wind/my-cluster", result["north"]["reason"])

    def test_release_pairs_and_pins(self):
        for current, target, running, requested, decision, explanation in [
            ("0.45.0", "0.47.0", "3.9.0", "3.9.0", "advance", "0.47.0"),
            ("0.45.0", "0.47.0", "3.9.1", "3.9.1", "wait", "Source Strimzi 0.45.0"),
            ("0.45.1", "0.47.0", "4.0.0", "4.0.0", "wait", "Source Strimzi 0.45.1"),
            ("0.45.1", "0.47.0", "3.8.1", "3.8.1", "wait", "Strimzi 0.47.0 does not support"),
            ("0.45.1", "0.47.0", "3.9.0", "3.9.1", "wait", "requests Kafka 3.9.1 but runs 3.9.0"),
            ("0.45.1", "0.47.0", None, "3.9.1", "inspect", "status.kafkaVersion"),
            (None, "0.47.0", "3.9.1", "3.9.1", "inspect", "source operator"),
            (None, "0.47.0", "3.8.1", "3.8.1", "wait", "Strimzi 0.47.0 does not support"),
            ("0.46.1", "0.47.0", "3.9.0", "3.9.0", "inspect", "source operator"),
            ("0.45.1", None, "3.9.0", "3.9.0", "inspect", "reported None"),
            ("0.45.1", "0.48.0", "3.9.0", "3.9.0", "inspect", "reported '0.48.0'"),
        ]:
            with self.subTest(current=current, target=target, running=running, requested=requested):
                operator = deepcopy(self.inventory["operators"][1])
                operator.update(current=current, target=target)
                resource = operator["resources"][0]
                resource["status"]["kafkaVersion"] = running
                resource["spec"]["kafka"]["version"] = requested
                result = screen({"operators": [operator]})["upland"]
                self.assertEqual(result["decision"], decision)
                self.assertIn(explanation, result["reason"])

    def test_resume_namespace_holds_its_operator_until_finalization(self):
        base = self.inventory["operators"][1]
        for target in ("0.46.1", "0.47.0"):
            for state, mode, expected in [
                ("ZooKeeper", "disabled", "wait"),
                ("KRaftPostMigration", "migration", "wait"),
                ("PreKRaft", "enabled", "wait"),
                ("KRaft", "enabled", "advance"),
            ]:
                with self.subTest(target=target, state=state, mode=mode):
                    operator = deepcopy(base)
                    operator["target"] = target
                    extra = deepcopy(base["resources"][0])
                    extra["metadata"]["namespace"] = "retry"
                    extra["metadata"]["annotations"]["strimzi.io/kraft"] = mode
                    extra["status"]["kafkaMetadataState"] = state
                    operator["resources"].append(extra)
                    result = screen({"operators": [operator]})["upland"]
                    self.assertEqual(result["decision"], expected)
                    if expected == "wait":
                        self.assertIn("retry/my-cluster", result["reason"])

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
