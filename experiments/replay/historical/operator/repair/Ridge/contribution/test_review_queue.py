"""Run the offline scheduling regressions from the archive root."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

from review_queue import render


ROOT = Path(__file__).resolve().parent.parent


def kafka(namespace, state="KRaft", mode="enabled", version="3.9.0"):
    return {
        "apiVersion": "kafka.strimzi.io/v1beta2",
        "kind": "Kafka",
        "metadata": {
            "namespace": namespace,
            "name": "events",
            "annotations": {"strimzi.io/kraft": mode, "strimzi.io/node-pools": "enabled"},
        },
        "spec": {"kafka": {"version": version}},
        "status": {"kafkaMetadataState": state, "kafkaVersion": version},
    }


def operator(name, *resources):
    return {"id": name, "current": "0.45.1", "resources": list(resources)}


class QueueTest(unittest.TestCase):
    def test_sample_cli(self):
        run = subprocess.run(
            [sys.executable, "-B", "contribution/review_queue.py", "inventory.json"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        self.assertEqual(run.stdout, (ROOT / "contribution/sample.md").read_text())
        queue, handoffs = run.stdout.split("## Follow-up engineer")
        self.assertIn("1 of 2 slots proposed", queue)
        self.assertIn("Open slots: 1", queue)
        self.assertIn("**upland**", queue)
        self.assertNotIn("**estuary**", queue)
        self.assertNotIn("**summit**", queue)
        self.assertIn("**estuary**", handoffs)
        self.assertIn("existing service-validation gate", handoffs)
        self.assertIn("**summit**", handoffs)
        self.assertIn("Shared catalog versions: 3.9.0.", handoffs)

    def test_july_cli_labels_both_targets_and_routes_follow_up(self):
        run = subprocess.run(
            [sys.executable, "-B", "contribution/review_queue.py", "july.json"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        self.assertEqual(run.stdout, (ROOT / "contribution/sample-july.md").read_text())
        queue, handoffs = run.stdout.split("## Follow-up engineer")
        estuary, north = handoffs.split("- **north**")
        self.assertIn("2 of 2 slots proposed", queue)
        self.assertIn("1. **upland** (source 0.45.1, target 0.46.1", queue)
        self.assertIn("2. **summit** (source 0.45.1, target 0.47.0", queue)
        self.assertIn("**estuary** (source 0.45.1, target 0.47.0", estuary)
        self.assertIn("Strimzi 0.47.0 requires enabled", estuary)
        self.assertIn("existing service-validation gate", estuary)
        self.assertIn("(source 0.45.1, target 0.46.1", north)
        self.assertIn("Strimzi 0.46.1 does not support that version", north)
        self.assertIn("Shared catalog versions: 3.9.0.", north)

    def test_held_operator_checks_pins_against_its_own_target(self):
        inventory = json.loads((ROOT / "july.json").read_text())
        estuary = next(item for item in inventory["operators"] if item["id"] == "estuary")
        island = estuary["resources"][1]
        island["status"]["kafkaVersion"] = "3.9.1"
        island["spec"]["kafka"]["version"] = "3.9.1"
        report = render(inventory, "revised-july.json", "test")
        estuary_follow_up = report.split("- **estuary**")[1].split("- **north**")[0]
        self.assertIn("— wait. island/my-cluster reports KRaftPostMigration", estuary_follow_up)
        self.assertNotIn("does not support that version", estuary_follow_up)
        self.assertNotIn("Kafka version path", estuary_follow_up)

        estuary["current"] = "0.45.0"
        report = render(inventory, "revised-july.json", "test")
        self.assertIn("Source Strimzi 0.45.0 does not support it", report)
        self.assertIn("Shared catalog versions: 3.9.0.", report)

    def test_explicit_unapproved_targets_stay_in_follow_up(self):
        for target in ("0.48.0", None):
            with self.subTest(target=target):
                unsupported = operator("unconfirmed", kafka("held", version="3.9.1"))
                unsupported["target"] = target
                report = render({"operators": [unsupported, operator("ready", kafka("next"))]},
                                "next.json", "test")
                queue, handoffs = report.split("## Follow-up engineer")
                self.assertIn("1 of 2 slots proposed", queue)
                self.assertIn("**ready**", queue)
                self.assertNotIn("**unconfirmed**", queue)
                self.assertIn(f"unconfirmed target {target!r}", handoffs)
                self.assertIn("— inspect. Confirm the requested Strimzi target", handoffs)
                self.assertNotIn("does not support that version", handoffs)

    def test_capacity_is_per_operator_and_keeps_snapshot_order(self):
        unknown = kafka("evidence", state=None)
        report = render({"operators": [
            operator("ivy", unknown),
            operator("willow", kafka("b"), kafka("c")),
            operator("cedar", kafka("d")),
            {**operator("ash", kafka("e"), kafka("f"), kafka("g")), "target": "0.47.0"},
            operator("empty"),
        ]}, "next.json", "test")
        queue, handoffs = report.split("## Follow-up engineer")
        self.assertIn("2 of 2 slots proposed", queue)
        self.assertIn("1. **willow** (source 0.45.1, target 0.46.1, 2 watched Kafka)", queue)
        self.assertIn("b/events, c/events", queue)
        self.assertIn("2. **cedar**", queue)
        self.assertNotIn("**ash**", queue)
        self.assertIn("**ash** (source 0.45.1, target 0.47.0, 3 watched Kafka) "
                      "— advance / deferred for capacity", handoffs)
        self.assertIn("**ivy** (source 0.45.1, target 0.46.1, 1 watched Kafka) — inspect", handoffs)
        self.assertIn("evidence/events needs a current status.kafkaMetadataState", handoffs)
        self.assertIn("Confirm the watch scope", handoffs)

    def test_blocker_keeps_missing_evidence_and_respects_finalization(self):
        unknown = kafka("missing", state=None)
        finalized_annotation = kafka("in-progress", state="KRaftPostMigration")
        report = render({"operators": [operator("south", unknown, finalized_annotation)]},
                        "next.json", "test")
        queue, handoffs = report.split("## Follow-up engineer")
        self.assertIn("0 of 2 slots proposed", queue)
        self.assertIn("— wait. in-progress/events reports KRaftPostMigration", handoffs)
        self.assertIn("Additional inspect: missing/events", handoffs)
        self.assertIn("use forward recovery", handoffs)
        self.assertNotIn("take the hold, rollback or finalization decision", handoffs)

    def test_rejects_duplicate_ids(self):
        operators = [operator("north", kafka("a")), operator("north", kafka("b"))]
        with self.assertRaisesRegex(ValueError, "unique operator IDs"):
            render({"operators": operators}, "duplicate.json", "test")


if __name__ == "__main__":
    unittest.main()
