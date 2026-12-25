"""Check the two distinct remedies against both artifact variants."""
import unittest

from distribution.check import evaluate, load


class DistributionTest(unittest.TestCase):
    def test_dependency_and_code_are_separate(self):
        data = load()
        lab = sorted(data["lab"].values(), key=lambda x: x["timestamp"])
        self.assertEqual(2, len(lab))
        self.assertEqual(lab[0]["commands_sha256"], lab[1]["commands_sha256"])
        self.assertNotEqual(lab[0]["sha256"], lab[1]["sha256"])
        rows = evaluate(data)
        self.assertEqual(4, len(rows))
        for r in rows:
            self.assertTrue(r["index_matches_prediction"])
            self.assertTrue(r["before_cutoff"])
            old_build = r["file"].endswith("_0.conda")
            self.assertEqual(old_build, r["replacement_applies"])
            old_server = r["server"] == "2.25.1"
            self.assertEqual(old_server, r["missing_definition"])
            self.assertEqual(old_build or not old_server, r["original_permits"])
            self.assertEqual(not old_server, r["index_permits"])

    def test_snapshot_cannot_substitute_one_build_for_another(self):
        data = load()
        old, new = sorted(data["lab"].values(), key=lambda x: x["timestamp"])
        old["index_sha256"] = new["index_sha256"]
        with self.assertRaisesRegex(ValueError, "artifact"):
            evaluate(data)

    def test_an_unchanged_original_entry_would_be_detected(self):
        data = load()
        old = min(data["lab"].values(), key=lambda x: x["timestamp"])
        old["indexed"] = old["original"]
        changed = [r for r in evaluate(data) if not r["index_matches_prediction"]]
        self.assertEqual(2, len(changed))
        self.assertTrue(all(r["file"].endswith("_0.conda") for r in changed))
