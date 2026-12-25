"""Exercise the ordinary test entry points with an unrelated disposable caller."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import test_kafka_instance
import test_observe
import test_project
from experiments.factory.ongoing.intake import git_env


@unittest.skipUnless(shutil.which("git"), "requires Git")
class FixtureIsolation(unittest.TestCase):
    def test_parent_repository_is_unchanged(self):
        cases = [
            test_kafka_instance.ForkStatus(
                "test_recheck_only_the_affected_proposal_and_respect_withdrawal"),
            test_observe.OperatorTests(
                "test_local_notes_stay_readable_without_claiming_a_file_at_head"),
            test_project.ProjectTests(
                "test_against_keeps_old_dependencies_visible_after_local_review"),
        ]
        for case in cases:
            with self.subTest(case=case.id()):
                self.check_caller(case)

    def check_caller(self, case):
        # A broken fixture must not make the next one appear broken too.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            subprocess.run(["git", "init", "-q"], cwd=root, check=True, env=git_env())
            (root / "marker").write_bytes(b"caller\n")

            def contents():
                return {f.relative_to(root): f.read_bytes()
                        for f in root.rglob("*") if f.is_file()}

            before = contents()
            env = dict(git_env(), GIT_DIR=str(root / ".git"), GIT_WORK_TREE=str(root),
                       GIT_INDEX_FILE=str(root / "other-index"))
            with patch.dict(os.environ, env, clear=True):
                result = case.run()
                self.assertEqual(contents(), before)
                self.assertEqual(os.environ.get("GIT_DIR"), str(root / ".git"))
                self.assertTrue(result.wasSuccessful(), result.errors + result.failures)
                self.assertFalse(result.skipped)
