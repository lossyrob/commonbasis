"""Run the offline scheduling regressions from the archive root."""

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
            [sys.executable, "-B", "contribution/review_queue.py", "july.json"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
        self.assertEqual(run.stdout, (ROOT / "contribution/sample.md").read_text())
        queue, handoffs = run.stdout.split("## Follow-up engineer")
        self.assertIn("2 of 2 slots proposed", queue)
        self.assertIn("1. **upland** (source 0.45.1, target 0.46.1 by default", queue)
        self.assertIn("2. **summit** (source 0.45.1, target 0.47.0", queue)
        self.assertNotIn("**estuary**", queue)
        self.assertNotIn("**north**", queue)
        self.assertIn("**estuary**", handoffs)
        self.assertIn("existing service-validation gate", handoffs)
        self.assertIn("**north**", handoffs)
        self.assertIn("Shared catalog versions: 3.9.0.", handoffs)

    def test_explicit_targets_drive_actions_without_fallback(self):
        unsupported = operator("cedar", kafka("other"))
        unsupported["target"] = "0.48.0"
        held = operator("birch", kafka("winter", version="3.8.1"))
        held["target"] = "0.47.0"
        report = render({"operators": [unsupported, held]}, "variants.json", "test")
        queue, handoffs = report.split("## Follow-up engineer")
        self.assertIn("0 of 2 slots proposed", queue)
        self.assertIn("target '0.48.0', 1 watched Kafka) — inspect", handoffs)
        self.assertIn("Resolve the requested target", handoffs)
        self.assertIn("Strimzi 0.47.0 does not support that version", handoffs)
        self.assertIn("Shared catalog versions: 3.9.0, 3.9.1.", handoffs)

    def test_capacity_is_per_operator_and_keeps_snapshot_order(self):
        unknown = kafka("evidence", state=None)
        report = render({"operators": [
            operator("ivy", unknown),
            operator("willow", kafka("b"), kafka("c")),
            operator("cedar", kafka("d")),
            operator("ash", kafka("e"), kafka("f"), kafka("g")),
            operator("empty"),
        ]}, "next.json", "test")
        queue, handoffs = report.split("## Follow-up engineer")
        self.assertIn("2 of 2 slots proposed", queue)
        self.assertIn("1. **willow** (source 0.45.1, target 0.46.1 by default, 2 watched Kafka)", queue)
        self.assertIn("b/events, c/events", queue)
        self.assertIn("2. **cedar**", queue)
        self.assertNotIn("**ash**", queue)
        self.assertIn("advance / deferred for capacity", handoffs)
        self.assertIn("**ivy** (source 0.45.1, target 0.46.1 by default, 1 watched Kafka) — inspect", handoffs)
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
