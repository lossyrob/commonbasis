"""Offline checks of the recorded comparison. The external Go run is separate."""

import json
import os
import subprocess
import sys
import unittest

from skiff import observe, restore


class Skiff(unittest.TestCase):
    def setUp(self):
        self.table = json.loads((restore.ROOT / "observed.json").read_text(encoding="utf-8"))

    def test_reader_output_is_utf8_with_lf_even_on_cp1252(self):
        command = "import restore; restore.emit({'evidence': 'record — changed'})"
        result = subprocess.check_output(
            [sys.executable, "-B", "-c", command], cwd=restore.ROOT,
            env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        self.assertEqual(result, '{\n  "evidence": "record — changed"\n}\n'.encode("utf-8"))

    def test_two_versions_of_off(self):
        old, first, end = [self.table[k] for k in ("before", "proposal", "merged")]
        self.assertEqual(old["stock"], [True, 1])
        self.assertEqual(first["stock"], [False, 3])
        self.assertEqual(first["stock"], end["stock"])
        self.assertEqual(first["beta"], [True, 1])
        self.assertEqual(end["beta"], [False, 3])

    def test_probe_discriminates_gate_and_effect(self):
        for row in self.table.values():
            self.assertEqual(set(row), set(observe.MODES))
            self.assertEqual(row["alpha"], "rejected")
            self.assertEqual(row["job"], [True, 3])
            self.assertEqual(row["job_no_cpg"], [True, 1])
            self.assertEqual(row["on"], [True, 1])
            self.assertEqual(row["off"], [False, 3])

    def test_summary_does_not_hide_wrong_pod_or_failed_mode(self):
        observations = {k: [True, ["pod1_ns1"]] for k in observe.MODES}
        observations["alpha"] = {"rejected": "missing GenericWorkload"}
        self.assertEqual(observe.summary(observations)["alpha"], "rejected")
        observations["beta"] = [True, ["pod2_ns1"]]
        with self.assertRaises(ValueError):
            observe.summary(observations)
        observations["beta"] = observations["alpha"]
        with self.assertRaises(ValueError):
            observe.summary(observations)
        del observations["beta"]
        with self.assertRaises(ValueError):
            observe.summary(observations)
