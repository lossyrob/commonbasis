"""Exercise the watcher handoff without GitHub, a CLI profile or a deployment."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import intake


URL = "https://github.com/example/project"
ISSUE = URL + "/issues/4"


def claim(*sources, links=()):
    return {"change": {"claim": {"links": links}, "evidence": [{"source": s} for s in sources]}}


class FollowupStatus(unittest.TestCase):
    def test_offline_status_for_one_open_followup(self):
        saved = dict(plan={"id": "caller", "owner": "maintainer"}, original="a" * 40,
                     at="b" * 40, paths=["pkg/api.py"],
                     assessment={"next_check": "Recheck when the patch lands"})
        state = dict(snapshot={"head": "c" * 40},
                     followups={"caller": "Recheck before the upgrade", "guide": "Read the guide"},
                     reviews={"caller": saved}, recent=[{"closed": {"old": "Checked"}}])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reviewed.json"
            command = [sys.executable, "-B", intake.__file__, "--state", directory, "status"]
            missing = subprocess.run([*command, "--followup", "caller"], cwd=directory,
                                     capture_output=True, text=True)
            self.assertEqual(missing.returncode, 2)
            self.assertEqual(missing.stdout, "")
            self.assertIn("No reviewed.json", missing.stderr)
            self.assertEqual(json.loads(subprocess.check_output(command, cwd=directory)), {})
            self.assertEqual(list(Path(directory).iterdir()), [])

            path.write_text(json.dumps(state), encoding="utf-8")
            before = path.read_bytes()

            for name, reminder, review in (("caller", "Recheck before the upgrade", saved),
                                           ("guide", "Read the guide", None)):
                with self.subTest(name=name):
                    result = subprocess.check_output([*command, "--followup", name], cwd=directory)
                    self.assertEqual(json.loads(result),
                                     dict(id=name, current_reminder=reminder, saved_review=review))

            for name in ("old", "call", "CALLER", "caller ", " caller", ""):
                with self.subTest(name=name):
                    result = subprocess.run([*command, "--followup", name], cwd=directory,
                                            capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(f"Unknown open follow-up {name!r}", result.stderr)

            status = subprocess.check_output(command, cwd=directory)
            self.assertEqual(json.loads(status), {key: value for key, value in state.items()
                                                  if key != "snapshot"})
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(Path(directory).iterdir()), [path])


class Trial(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.state = self.root / "private"
        self.git("init", "-q")
        self.git("checkout", "-q", "-b", "trial")
        self.start = self.commit("first")
        self.view = {"project": "example", "pin": "at:example:1:2", "through": 2,
                     "claims": {"a": claim(URL + "/blob/" + self.start + "/PLAN.md#scope",
                                           URL + "/blob/main/PLAN.md", ISSUE),
                                "b": claim(links=[{"target": "a", "kind": "depends_on"}]),
                                "other": claim("https://other.invalid/blob/main/PLAN.md")}}

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), "-c", "user.name=Test",
                                        "-c", "user.email=test@example.invalid",
                                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
                                        *args], env=intake.git_env()).decode().strip()

    def commit(self, text):
        (self.root / "PLAN.md").write_text(text)
        self.git("add", "PLAN.md")
        self.git("commit", "-qm", text)
        return self.git("rev-parse", "HEAD")

    def observation(self, day=1, **extra):
        head = self.git("rev-parse", "HEAD")
        return {"checked": "2026-12-%02dT00:00:00Z" % day,
                "items": {"default " + URL: ["main", head, None], "heads main": head, **extra}}

    def scan(self, current):
        path = self.state / "reviewed.json"
        old = intake.read(path) if path.exists() else {}
        return intake.scan(self.state, old, current, self.root, self.start, self.view, URL)

    def test_saved_evidence_can_use_either_repository_name(self):
        old, new = intake.ORIGINAL, intake.RENAMED
        for observed, cited in ((old, new), (new, old)):
            ref = cited + "/issues/4"
            view = {"claims": {"a": claim(cited + "/blob/main/PLAN.md", ref + "#comment"),
                               "other": claim(cited + "-fork/blob/main/PLAN.md")}}
            changes = {observed + "/issues/4"}
            actual = intake.candidates(view, {"PLAN.md"}, changes, observed)
            self.assertEqual(actual, {"a": {"matched": ["PLAN.md", ref], "linked_from": []}})
            self.assertEqual(intake.candidates(view, {"PLAN.md"}, changes, URL), {})

    def test_direct_push_and_reversion(self):
        first = self.commit("new scope")
        last = self.commit("first")
        batch = self.scan(self.observation())
        self.assertEqual([c["commit"] for c in batch["commits"]], [first, last])
        self.assertEqual(batch["evidence_candidates"], {
            "a": {"matched": ["PLAN.md"], "linked_from": [["b", "depends_on"]]}})
        self.assertTrue(batch["initial_inventory_only"])

    def test_unassessed_change_survives_replacement_and_restarts(self):
        before = self.scan(self.observation())
        intake.record(self.state, before["token"], "read", {}, {})
        reply = self.scan(self.observation(2, **{"comment " + ISSUE + "#reply": ["new"]}))
        self.assertEqual(reply["evidence_candidates"]["a"]["matched"], [ISSUE])
        latest = self.observation(3)
        preserved = self.scan(latest)
        self.assertTrue(preserved["rescan_after_review"])
        self.assertEqual(preserved["token"], reply["token"])
        with self.assertRaises(ValueError):
            intake.record(self.state, before["token"], "late", {}, {})
        intake.record(self.state, reply["token"], "verify the comment", {"check": ISSUE}, {})
        self.assertEqual(self.scan(latest)["metadata"], ["comment " + ISSUE + "#reply"])

    def test_quiet_interval_is_not_closure(self):
        current = self.observation()
        batch = self.scan(current)
        owed = {"action": "Recheck the link on merge"}
        intake.record(self.state, batch["token"], "review done", owed, {}, sweep=True)
        quiet = self.scan(current)
        self.assertFalse(quiet["changed"])
        self.assertEqual(quiet["still_owed"], owed)
        self.assertTrue(quiet["last_sweep"])
        status = subprocess.check_output([sys.executable, "-B", intake.__file__,
                                          "--state", str(self.state), "status"])
        self.assertEqual(json.loads(status)["followups"], owed)
        with self.assertRaises(ValueError):
            intake.record(self.state, quiet["token"], "close", {}, {"action": ""})
        intake.record(self.state, quiet["token"], "checked", {}, {"action": ISSUE})
        self.assertEqual(self.scan(current)["still_owed"], {})

    def test_later_quiet_poll_does_not_mask_activity(self):
        first = self.scan(self.observation())
        intake.record(self.state, first["token"], "seen", {}, {})
        for day in (2, 3):
            quiet = self.scan(self.observation(day))
            self.assertFalse(quiet["changed"])
            self.assertFalse(quiet["rescan_after_review"])

        comment = {"comment " + ISSUE + "#reply": ["new"]}
        changed = self.scan(self.observation(4, **comment))
        self.assertTrue(changed["changed"])
        self.assertEqual(changed["metadata"], list(comment))
        self.assertFalse(changed["rescan_after_review"])
        repeated = self.scan(self.observation(5, **comment))
        self.assertEqual(repeated["token"], changed["token"])
        self.assertFalse(repeated["rescan_after_review"])
        later = self.scan(self.observation(6))
        self.assertEqual(later["token"], changed["token"])
        self.assertTrue(later["rescan_after_review"])

    def test_quiet_polls_still_enforce_capture_order(self):
        first = self.scan(self.observation())
        intake.record(self.state, first["token"], "read", {}, {})
        self.assertFalse(self.scan(self.observation(4))["changed"])
        comment = {"comment " + ISSUE + "#reply": ["new"]}
        with self.assertRaisesRegex(ValueError, "Older"):
            self.scan(self.observation(3, **comment))
        with self.assertRaisesRegex(ValueError, "conflicting"):
            self.scan(self.observation(4, **comment))
        pending = self.scan(self.observation(5, **comment))
        self.assertEqual(self.scan(self.observation(8, **comment))["token"], pending["token"])
        intake.record(self.state, pending["token"], "read comment", {}, {})
        with self.assertRaisesRegex(ValueError, "Older"):
            self.scan(self.observation(7))
        self.assertTrue(self.scan(self.observation(9))["changed"])

    def test_missing_or_inconsistent_evidence(self):
        initial = self.scan(self.observation(2))
        intake.record(self.state, initial["token"], "read", {}, {})
        with self.assertRaisesRegex(ValueError, "Older"):
            self.scan(self.observation())
        with self.assertRaisesRegex(ValueError, "head"):
            self.scan(self.observation(3, **{"heads main": "other"}))
        self.view["pin"] = "changed"
        with self.assertRaisesRegex(ValueError, "pin"):
            self.scan(self.observation(3))
        self.view = None
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.scan(self.observation(3))

    def test_observed_comment_survives_removal_before_rescan(self):
        first = self.scan(self.observation())
        comment = "comment " + ISSUE + "#reply"
        transient = self.scan(self.observation(2, **{comment: ["new"]}))
        self.assertTrue(transient["rescan_after_review"])
        intake.record(self.state, first["token"], "read", {"check": ISSUE}, {})
        # The watcher has already replaced its input when the next process starts.
        back = self.observation(3)
        added = self.scan(back)
        self.assertEqual(added["activity_at"], self.observation(2)["checked"])
        self.assertEqual(added["metadata"], [comment])
        self.assertEqual(added["still_owed"], {"check": ISSUE})
        self.assertTrue(added["rescan_after_review"])
        intake.record(self.state, added["token"], "saw reply", {}, {})
        removed = self.scan(back)
        self.assertEqual(removed["metadata"], [comment])
        self.assertEqual(removed["activity_at"], back["checked"])
        self.assertFalse(removed["rescan_after_review"])
        intake.record(self.state, removed["token"], "saw removal", {}, {})
        self.assertFalse(self.scan(back)["changed"])

    def test_git_isolated_from_callers_staged_files(self):
        (self.root / "staged.txt").write_text("preserve me")
        self.git("add", "staged.txt")
        def state():
            return (self.git("symbolic-ref", "HEAD"), self.git("rev-parse", "HEAD"),
                    self.git("ls-files", "--stage"))

        before = state()
        env = {"GIT_DIR": str(self.root / ".git"), "GIT_WORK_TREE": str(self.root),
               "GIT_INDEX_FILE": str(self.root / ".git" / "index")}
        with patch.dict(os.environ, env):
            nested = Trial("test_without_a_project_view")
            try:
                nested.setUp()
                nested.test_without_a_project_view()
            finally:
                nested.doCleanups()
        self.assertEqual(state(), before)

    def test_missing_promisor_object_stays_missing(self):
        with tempfile.TemporaryDirectory() as d:
            # Only a disposable file remote can supply this commit. No network.
            self.git("-C", d, "init", "-q")
            self.git("-C", d, "remote", "add", "origin", self.root.as_uri())
            self.git("-C", d, "config", "remote.origin.promisor", "true")
            self.git("-C", d, "config", "remote.origin.partialclonefilter", "blob:none")
            before = self.git("-C", d, "count-objects", "-v")
            with self.assertRaises(subprocess.CalledProcessError):
                intake.commits(Path(d), self.start, self.start)
            self.assertEqual(self.git("-C", d, "count-objects", "-v"), before)
            self.assertEqual(intake.git_env()["GIT_ALLOW_PROTOCOL"], "")

    def test_diverged_history(self):
        self.commit("on main")
        batch = self.scan(self.observation())
        intake.record(self.state, batch["token"], "read", {}, {})
        self.git("checkout", "-q", "--detach", self.start)
        self.commit("rewritten")
        with self.assertRaisesRegex(ValueError, "diverged"):
            self.scan(self.observation(2))

    def test_without_a_project_view(self):
        self.view = None
        self.commit("unlinked design")
        batch = self.scan(self.observation())
        self.assertEqual(batch["commits"][0]["paths"], ["PLAN.md"])
        self.assertEqual(batch["evidence_candidates"], {})
        self.assertIsNone(batch["saved_reading_only"])
