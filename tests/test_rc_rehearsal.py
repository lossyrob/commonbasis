"""Exercise the local rehearsal guards without installing any binaries."""

import argparse
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rc_rehearsal as rehearsal


class RehearsalTests(unittest.TestCase):
    def test_reject_bad_inputs_before_running_either_file(self):
        with tempfile.TemporaryDirectory() as directory, patch("subprocess.run") as run:
            home = Path(directory).resolve()
            previous = home / "old.exe"
            previous.write_bytes(b"previous")
            candidate = home / "new.exe"
            candidate.write_bytes(b"candidate")
            payload = home / "simplex-install" / "versions" / "unused" / "simplex.exe"
            payload.parent.mkdir(parents=True)
            payload.write_bytes(candidate.read_bytes())
            args = dict(previous=previous, previous_commit="a" * 40,
                        previous_sha256=hashlib.sha256(previous.read_bytes()).hexdigest(),
                        candidate=candidate, candidate_commit="b" * 40,
                        candidate_sha256=hashlib.sha256(candidate.read_bytes()).hexdigest())
            for change, error in [
                (dict(previous=Path(previous.name)), "absolute"),
                (dict(candidate_commit="abc123"), "full commit"),
                (dict(candidate_sha256="0" * 64), "SHA-256 mismatch"),
                (dict(candidate=payload), "outside simplex-install"),
                (dict(candidate=previous, candidate_sha256=args["previous_sha256"]), "distinct"),
            ]:
                with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                    rehearsal.rehearse(home, argparse.Namespace(**{**args, **change}))
            run.assert_not_called()

    def test_private_environment(self):
        with patch.dict(os.environ, SIMPLEX_BACKEND="elsewhere", SIMPLEX_PROJECT="existing",
                        SIMPLEX_HOME="outside", COMMONBASIS_ACTIVITY="off", EXTRA="hidden"):
            env = rehearsal.environment(Path("temporary"))
        self.assertEqual(env["SIMPLEX_BACKEND"], "local")
        self.assertEqual(env["HOME"], env["SIMPLEX_HOME"])
        self.assertEqual(env["SIMPLEX_HOME"], "temporary")
        self.assertTrue({"SIMPLEX_PROJECT", "COMMONBASIS_ACTIVITY", "EXTRA"}.isdisjoint(env))

    @patch("sys.platform", "darwin")
    @patch("platform.machine", return_value="arm64")
    def test_standalone_identity(self, machine):
        good = dict(install=None, version="0.1.0-dev", target="aarch64-apple-darwin",
                    schema=4, tree="clean", commit="a" * 40, build="b" * 64)
        expected = good["commit"], good["build"]
        self.assertEqual(rehearsal.identity(good, *expected)["build"], good["build"])
        for key, value in dict(channel="development", install={}, schema=3, tree="dirty",
                               commit="c" * 40, build="d" * 64, target="x86_64-apple-darwin").items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                rehearsal.identity({**good, key: value}, *expected)

    def test_rollback_needs_both_the_old_build_and_the_reverse_selection(self):
        expected = dict(build="old", commit="a")
        selection = dict(launcher="old", current="old", previous="new")
        good = dict(expected, install=selection)
        rehearsal.check_selection(good, expected, selection, "simplex")
        for wrong in [dict(good, install=dict(selection, previous=None)),
                      dict(good, build="new"), dict(good, commit="b")]:
            with self.assertRaises(ValueError):
                rehearsal.check_selection(wrong, expected, selection, "simplex")


if __name__ == "__main__":
    unittest.main()
