from pathlib import Path
import tempfile
import unittest

from loop import compare, next_action


class CheckpointTests(unittest.TestCase):
    def test_checkout_can_use_crlf_but_writer_must_preserve_utf8_and_lf(self):
        with tempfile.TemporaryDirectory() as tmp:
            reference = Path(tmp) / "example"
            reference.write_bytes("Yes → open\r\n".encode())
            compare("Yes → open\n".encode(), reference)
            for changed in (b"Yes ? open\n", b"Yes \x97 open\n", reference.read_bytes()):
                with self.assertRaises(ValueError):
                    compare(changed, reference)

    def test_evidence_takes_priority_without_consuming_the_plan(self):
        report = dict(passages=[], untriaged=[])
        plan = "Test independent support."
        self.assertEqual(next_action(report, plan), plan)
        report["untriaged"].append("new")
        self.assertIn("pending receipts", next_action(report, plan))
        report["passages"].append(dict(claim="summary", state="review",
                                       reason="Reassess", challenges={"new": "old"}))
        for _ in range(2):
            action = next_action(report, plan)
            self.assertIn("summary (new challenges old)", action)
            self.assertNotIn(plan, action)

    def test_no_implicit_follow_up(self):
        with self.assertRaises(ValueError):
            next_action(dict(passages=[], untriaged=[]), " ")
