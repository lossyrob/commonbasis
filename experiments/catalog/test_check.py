import os
from pathlib import Path
import subprocess
import sys
import unittest

from check import check, formula, load


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.model = load()
        self.cases = {c["id"]: c for c in self.model["checks"]}

    def result(self, name):
        return check(self.model, self.cases[name])

    def test_redirected_markdown_matches_utf8_report(self):
        folder = Path(__file__).resolve().parent
        output = subprocess.check_output(
            [sys.executable, "-B", "check.py"], cwd=folder,
            env=dict(os.environ, PYTHONIOENCODING="cp1252"),
        )
        self.assertEqual(output.decode("utf-8"), (folder / "results.md").read_text(encoding="utf-8"))

    def test_binding_scope_changes_possibility(self):
        self.assertEqual(self.result("registration")["status"], "ruled out")
        self.assertEqual(self.result("local")["status"], "open")
        self.cases["registration"]["use"].remove("one_principal")
        self.assertEqual(self.result("registration")["status"], "open")

    def test_all_children_hold_but_parent_fails(self):
        witness = self.result("weak")["samples"][False]
        self.assertEqual(witness, {"serve_A": True, "serve_B": True, "approved": False})
        self.assertEqual(self.result("strong")["status"], "entailed")

    def test_design_promises_cannot_substitute_for_evidence(self):
        self.cases["today"]["use"].append("activate_B")
        with self.assertRaises(ValueError):
            self.result("today")

    def test_sibling_failure_prompts_investigation(self):
        r = self.result("credential")
        self.assertEqual(r["status"], "open")
        self.assertIn("workload", r["skipped"]["api_rejection"])

    def test_prior_build_cannot_close_pair(self):
        r = self.result("today")
        self.assertIn("build", r["skipped"]["older_B"])
        self.assertEqual(r["status"], "open")
        self.assertIn("No split", r["questions"]["retest_A"])
        self.assertEqual(r["questions"]["test_B"], "Yes → entailed. No → ruled out.")

    def test_scope_is_its_own_claim(self):
        self.assertEqual(self.result("pair")["status"], "entailed")
        self.assertEqual(self.result("fleet")["status"], "open")
        self.assertTrue(self.result("fleet")["samples"][False]["extra"])
        self.assertEqual(self.result("closed")["status"], "entailed")

    def test_new_snapshot_reopens_goal(self):
        self.model["scopes"]["preview"]["snapshot"] = "s2"
        r = self.result("closed")
        self.assertEqual(r["status"], "open")
        self.assertIn("inventory", r["skipped"])

    def test_inconsistency_cannot_prove_anything(self):
        self.cases["registration"]["use"].append("local_binding")
        r = self.result("registration")
        self.assertEqual(r["status"], "conflict")
        self.assertEqual(r["samples"], {})

    def test_unknown_terms_and_calls_rejected(self):
        for text in ["misspelled", "f(serve_A)"]:
            with self.assertRaises(ValueError):
                formula(text, self.model["atoms"])


if __name__ == "__main__":
    unittest.main()
