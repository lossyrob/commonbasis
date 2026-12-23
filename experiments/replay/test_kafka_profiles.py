"""Verify the handoff against the wider JVM measurement without building Kafka."""
from hashlib import sha256
import json
import unittest
from unittest.mock import Mock

from kafka.fork.profiles import compare


class ProfileEvidence(unittest.TestCase):
    def test_handoff_is_only_the_three_named_runs_on_the_original_sources(self):
        root = compare.HERE
        evidence = json.loads((root / "evidence.json").read_text(encoding="utf-8"))
        for file, source in [("append.rs", root.parent / "instance/submissions/fir.rs"),
                             ("subtract.rs", root / "subtract.rs")]:
            self.assertEqual(evidence["rust"][file], sha256(compare.archived_source(source)).hexdigest())
        oracle = compare.read_oracle(root / "oracle.tsv")
        expected = {}
        for (profile, current), (default, values) in oracle.items():
            if profile == "compact":
                continue  # Held out of the handoff
            state = "absent" if current == "null" else current
            standard = oracle["standard", current][1]
            for op, jvm, rust in zip(compare.OPS, values, standard):
                expected[profile, state, op] = default, jvm, rust, jvm == rust
        for row in evidence["rows"]:
            key = row["profile"], row["stored"], row["operation"]
            self.assertEqual(expected.pop(key),
                             (row["default"], row["java"], row["rust"], row["equal"]))
        self.assertFalse(expected)

    def test_recover_recorded_line_endings_without_normalizing_other_bytes(self):
        source = Mock()
        source.read_bytes.return_value = b"one \r\ntwo\nthree\r"
        self.assertEqual(compare.archived_source(source), b"one \ntwo\nthree\r")

    def test_selected_pair_can_match_even_if_the_runner_omits_the_default(self):
        selected = "delete,compact"
        compare.check_trace(b"delete,compact\tnull\tcompact\tdelete,compact\n", selected, "null")
        for trace in (b"delete\tnull\tcompact\tdelete\n",
                      b"delete,compact\tdelete,compact\tcompact\tdelete,compact\n",
                      b"delete,compact\tnull\tcompact\tdelete\n"):
            with self.assertRaisesRegex(ValueError, "planner inputs"):
                compare.check_trace(trace, selected, "null")

    def test_held_out_default_distinguishes_both_absent_cases_only(self):
        oracle = compare.read_oracle(compare.HERE / "oracle.tsv")
        for current in ("null", "compact"):
            source = oracle["standard", current][1]
            self.assertEqual(oracle["delete,compact", current][1], source)
            probe = oracle["compact", current][1]
            for a, b in zip(source, probe):
                self.assertEqual(a == b, current == "compact")
