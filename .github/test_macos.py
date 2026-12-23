"""Credential-free checks for the Mac signing workflow."""

import io
import json
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import tarfile
import tempfile
import textwrap
import unittest
from unittest.mock import patch
import zipfile

from scripts import macos


ARM = "aarch64-apple-darwin"
INTEL = "x86_64-apple-darwin"
COMMIT = "a" * 40
TEAM = "ABCD123456"
SUBMISSION = "00000000-0000-0000-0000-000000000001"


class MacTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(scratch.name)
        self.directory = Path("unsigned")
        self.directory.mkdir()
        self.path = self.directory / "simplex"
        self.path.write_bytes(struct.pack("<8I", 0xFEEDFACF, 0x0100000C, 0, 2, 0, 0, 0, 0))
        self.before = macos.digest(self.path)

    def test_manual_gate_follows_only_the_original_repository(self):
        root = Path(__file__).resolve().parent
        workflow = (root / "workflows/sign-macos.yml").read_text(encoding="utf-8")
        build = textwrap.dedent(workflow.split("run: |\n", 1)[1].split("      - uses:", 1)[0])
        script = (root / "scripts/sign-macos.sh").read_text(encoding="utf-8")
        signer, boundary, _ = script.partition("# No credential handling")
        self.assertTrue(boundary)
        self.assertNotIn("DEVELOPER_ID_P12", signer)
        env = dict(GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_REF="refs/heads/main",
                   GITHUB_REPOSITORY_ID="1494648617", RUNNER_ENVIRONMENT="github-hosted", RUNNER_OS="macOS")
        invalid = [dict(GITHUB_REPOSITORY_ID="999"), dict(GITHUB_EVENT_NAME="pull_request"),
                   dict(GITHUB_REF="refs/heads/Main"), dict(GITHUB_REPOSITORY="fork/commonbasis"),
                   dict(GITHUB_REPOSITORY="lossyrob/CommonBasis")]
        runners = [dict(RUNNER_ENVIRONMENT="self-hosted"), dict(RUNNER_OS="Linux")]
        shells = {shutil.which("bash") or "bash"}
        if Path("/bin/bash").is_file():
            shells.add("/bin/bash")
        for step, guard, cases in [("build", build, invalid), ("sign", signer, invalid + runners)]:
            # A failed condition must stop before the next successful command, even on Bash 3.
            for shell in sorted(shells):
                cmd = [shell, "-c", guard + "\nexit 0\n"]
                for name in ("lossyrob/simplex", "lossyrob/commonbasis"):
                    settings = dict(env, GITHUB_REPOSITORY=name)
                    subprocess.run(cmd, env=settings, check=True)
                    for bad in cases:
                        with self.subTest(step=step, shell=shell, name=name, bad=bad):
                            result = subprocess.run(cmd, env={**settings, **bad})
                            self.assertNotEqual(result.returncode, 0)

    def test_only_the_expected_thin_executable(self):
        self.assertEqual(macos.payload(self.directory, ARM, self.before), self.path)
        with self.assertRaises(ValueError):
            macos.payload(self.directory, INTEL, self.before)
        self.path.write_bytes(struct.pack("<8I", 0xFEEDFACF, 0x01000007, 3, 2, 0, 0, 0, 0))
        macos.payload(self.directory, INTEL, macos.digest(self.path))
        for data in (b"#!/bin/bash\n", struct.pack("<8I", 0xFEEDFACF, 0x01000007, 3, 6, 0, 0, 0, 0)):
            self.path.write_bytes(data)
            with self.assertRaises(ValueError):
                macos.payload(self.directory, INTEL, macos.digest(self.path))

    def test_reject_extra_file_symlink_and_substitution(self):
        other = self.directory / "another"
        shutil.copy(self.path, other)
        with self.assertRaises(ValueError):
            macos.payload(self.directory, ARM, self.before)
        other.rename("elsewhere")
        self.path.unlink()
        self.path.symlink_to(Path("elsewhere").resolve())
        with self.assertRaises(ValueError):
            macos.payload(self.directory, ARM, self.before)
        self.path.unlink()
        self.path.write_bytes(Path("elsewhere").read_bytes() + b"tampered")
        with self.assertRaisesRegex(ValueError, "digest"):
            macos.payload(self.directory, ARM, self.before)

    @patch("scripts.macos.client")
    def test_source_and_build_must_match(self, run):
        good = dict(format=1, commit=COMMIT, tree="clean", target=ARM, version="0.1",
                    build=self.before)
        run.return_value = good
        macos.version(self.path, ".", COMMIT, ARM, self.before)
        for field, bad in [("commit", "b" * 40), ("tree", "dirty"), ("build", ""), ("target", INTEL)]:
            run.return_value = dict(good, **{field: bad})
            with self.subTest(field=field), self.assertRaises(ValueError):
                macos.version(self.path, ".", COMMIT, ARM, self.before)

    @patch("scripts.macos.subprocess.run")
    @patch("scripts.macos.subprocess.check_output")
    def test_expected_signature_and_notarization(self, display, verify):
        details = ["Identifier=com.lossyrob.simplex.cli", "TeamIdentifier=" + TEAM,
                   "CodeDirectory v=20500 size=100 flags=0x10000(runtime)", "Timestamp=Jan 1"]
        display.return_value = "\n".join(details)
        macos.verify_signature(self.path, TEAM)
        self.assertTrue(verify.call_args.kwargs["check"])
        requirement = verify.call_args.args[0][-2]
        self.assertIn("anchor apple generic", requirement)
        self.assertIn("100.6.1.13", requirement)
        self.assertIn(TEAM, requirement)
        for missing in details:
            display.return_value = "\n".join(line for line in details if line != missing)
            with self.subTest(missing=missing), self.assertRaises(ValueError):
                macos.verify_signature(self.path, TEAM)
        for status in ("In Progress", "Invalid", "Rejected"):
            with self.assertRaises(ValueError):
                macos.accepted({"id": SUBMISSION, "status": status})
        with self.assertRaises(ValueError):
            macos.accepted({"id": "", "status": "Accepted"})

    @patch("scripts.macos.client")
    def test_old_layout_only_before_switch(self, client):
        with patch.dict(os.environ, GITHUB_REPOSITORY="lossyrob/simplex"):
            self.assertEqual(len(macos.install(self.path, ".")), 1)
        with patch.dict(os.environ, GITHUB_REPOSITORY="lossyrob/commonbasis"):
            with self.assertRaisesRegex(ValueError, "missing managed commonbasis"):
                macos.install(self.path, ".")

    @patch("scripts.macos.client")
    def test_build_withholds_digest_when_new_launcher_is_missing(self, client):
        client.return_value = dict(format=1, commit=COMMIT, tree="clean", target=ARM,
                                   version="0.1", build=self.before)
        with patch.dict(os.environ, TARGET=ARM, GITHUB_SHA=COMMIT, GITHUB_OUTPUT="outputs",
                        GITHUB_REPOSITORY="lossyrob/commonbasis"):
            with self.assertRaisesRegex(ValueError, "missing managed commonbasis"):
                macos.main("build")
        self.assertFalse(Path("outputs").exists())

    def test_archive_rejects_corruption_of_second_executable(self):
        addfile = tarfile.TarFile.addfile

        def write(package, member, stream):
            if member.name == "commonbasis":
                stream = io.BytesIO(b"x" * member.size)
            return addfile(package, member, stream)

        with patch.object(tarfile.TarFile, "addfile", write):
            with self.assertRaisesRegex(ValueError, "unexpected packaged executable: commonbasis"):
                macos.archive(Path("bad.tar.gz"), self.path, {"build": self.before}, dual=True)

    @patch("scripts.macos.client")
    def test_transition_checks_both_names_after_install_upgrade_and_rollback(self, client):
        candidate = Path("candidate")
        candidate.write_bytes(self.path.read_bytes() + b"signed")
        after = macos.digest(candidate)
        expected = {"format": 1, "commit": COMMIT, "tree": "clean", "target": ARM, "version": "0.1"}
        before = self.before
        old = dict(expected, build=before)
        new = dict(expected, build=after)
        fresh = dict(old, install=dict(current=before, previous=None))
        upgraded = dict(new, install=dict(current=after, previous=before))
        restored = dict(old, install=dict(current=before, previous=after))

        def exercise(other):
            answers = iter([old, new, fresh, fresh, upgraded, other, restored, restored])

            def run(exe, home, command, *args):
                if command == "install":
                    folder = Path(home) / "simplex-install/bin"
                    folder.mkdir(parents=True)
                    (folder / "commonbasis").touch()
                if command == "version":
                    return next(answers)

            client.side_effect = run
            return macos.prove(self.path, candidate, COMMIT, ARM, before, after)

        receipt, dual = exercise(upgraded)
        self.assertTrue(dual)
        self.assertEqual(receipt["build"], after)
        calls = [(call.args[0].name, call.args[2]) for call in client.call_args_list]
        pair = [("simplex", "version"), ("commonbasis", "version")]
        self.assertEqual(calls[3:], [*pair, ("simplex", "upgrade"), *pair, ("commonbasis", "rollback"), *pair])
        for bad in (fresh, dict(upgraded, install=None),
                    dict(upgraded, install=dict(current=after, previous=None))):
            with self.assertRaisesRegex(ValueError, "wrong installed selection for commonbasis"):
                exercise(bad)

    @patch("scripts.macos.subprocess.run")
    @patch("scripts.macos.verify_signature")
    def test_signer_does_not_execute_input_and_packages_only_checked_bytes(self, verify, run):
        env = dict(TARGET=ARM, UNSIGNED_DIGEST=self.before, APPLE_TEAM_ID=TEAM,
                   GITHUB_OUTPUT="outputs", RUNNER_TEMP=".")
        with patch.dict(os.environ, env):
            macos.main("stage")
            candidate = Path("signed/simplex")
            candidate.write_bytes(self.path.read_bytes() + b"simulated signature")
            after = macos.digest(candidate)
            macos.main("verify")
            verify.assert_called_once_with(candidate, TEAM)
            with zipfile.ZipFile("submission.zip") as submission:
                self.assertEqual(submission.namelist(), ["simplex"])
                self.assertEqual(submission.read("simplex"), candidate.read_bytes())
            result = {"id": SUBMISSION, "status": "Accepted"}
            Path("notary.json").write_text(json.dumps(dict(result, message="Do not forward")))
            macos.main("notary")
            self.assertEqual(Path("outputs").read_text().splitlines(),
                             ["digest=" + after, "team=" + TEAM, "notarization=" + json.dumps(result)])
            run.assert_not_called()
            os.environ.update(SIGNED_DIGEST=after, GITHUB_SHA=COMMIT, NOTARIZATION=json.dumps(result),
                              GITHUB_RUN_ID="42", GITHUB_RUN_ATTEMPT="2")
            with patch("scripts.macos.prove", return_value=({"build": after}, True)):
                macos.main("package")
            with tarfile.open("simplex.tar.gz") as package:
                self.assertEqual(package.getnames(),
                                 ["simplex", "commonbasis", "simplex.sha256", "receipt.json"])
                for name in ("simplex", "commonbasis"):
                    self.assertTrue(package.getmember(name).isreg())
                    self.assertEqual(package.getmember(name).mode, 0o755)
                    self.assertEqual(package.extractfile(name).read(), candidate.read_bytes())
                receipt = json.load(package.extractfile("receipt.json"))
                self.assertEqual(receipt["notarization"], result)
                self.assertEqual(receipt["run_attempt"], "2")
                self.assertEqual(receipt["build"], after)
                self.assertEqual(package.extractfile("simplex.sha256").read(), f"{after}  simplex\n".encode())
            macos.archive(Path("legacy.tar.gz"), candidate, receipt, dual=False)
            with tarfile.open("legacy.tar.gz") as legacy:
                self.assertEqual(legacy.getnames(), ["simplex", "simplex.sha256", "receipt.json"])
            candidate.write_bytes(candidate.read_bytes() + b"changed")
            with self.assertRaisesRegex(ValueError, "digest"):
                macos.main("package")
            with self.assertRaisesRegex(ValueError, "bytes changed"):
                macos.archive(Path("changed.tar.gz"), candidate, receipt, dual=True)

    def test_signing_script_syntax(self):
        subprocess.run(["bash", "-n", Path(__file__).resolve().parent / "scripts/sign-macos.sh"],
                       check=True)


@unittest.skipUnless(os.environ.get("SIMPLEX_TEST_BASE"), "requires two trusted native Mac builds")
class NativeRehearsal(unittest.TestCase):
    def test_unsigned_upgrade_and_package(self):
        base = Path(os.environ["SIMPLEX_TEST_BASE"]).resolve()
        candidate = Path(os.environ["SIMPLEX_TEST_CANDIDATE"]).resolve()
        target = {"arm64": ARM, "x86_64": INTEL}[platform.machine()]
        before, after = macos.digest(base), macos.digest(candidate)
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            staging = root / "unsigned"
            staging.mkdir()
            shutil.copy(candidate, staging / "simplex")
            executable = macos.payload(staging, target, after)
            receipt, dual = macos.prove(base, executable, os.environ["GITHUB_SHA"], target, before, after)
            receipt["test"] = "unsigned rehearsal"
            archive = root / "simplex.tar.gz"
            macos.archive(archive, executable, receipt, dual=dual)
            subprocess.run(["tar", "-xzf", archive], cwd=root, check=True)
            subprocess.run(["shasum", "-a", "256", "-c", "simplex.sha256"], cwd=root, check=True)
            self.assertEqual(json.loads((root / "receipt.json").read_bytes()), receipt)
            macos.version(root / "simplex", root, os.environ["GITHUB_SHA"], target, after)
            self.assertEqual((root / "commonbasis").exists(), dual)
            if dual:
                macos.version(root / "commonbasis", root, os.environ["GITHUB_SHA"], target, after)


if __name__ == "__main__":
    unittest.main()
