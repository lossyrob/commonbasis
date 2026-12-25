"""Cross-repository handoffs on synthetic Git histories. No external packages."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import caller_review
import intake
from test_keywords import GitHistory


URL = "https://example.org/app"
ID = "upgrade"
CALL = "def test_call():\n    launch(old=True)\n"
FALLBACK = """def test_call():
    try:
        launch(old=True)
    except TypeError:
        launch()
"""
READING = dict(finding="The old invocation fails.", counterevidence="The floor still needs it.",
               next_check="Reviewer checks both versions at integration.")


class HandOff(GitHistory):
    def setUp(self):
        super().setUp()
        before = self.commit("def launch(old): pass", "")
        after = self.commit("def launch(): pass", "")
        self.lib = self.repo
        self.repo = self.lib / "app"
        self.repo.mkdir()
        self.git("init", "-q")
        (self.repo / "pkg").mkdir()
        self.state = self.lib / "private"
        self.plan = dict(id=ID, consumer=URL, provider="https://example.org/library",
                         package="pkg", distribution="lib", before=before, after=after,
                         decision="Drop old?", owner="Reviewer", when="Before integration")
        self.manifest = self.repo / "requirements.txt"
        self.manifest.write_text("lib==1\nlib-extra==2\n# lib\n", encoding="utf-8")
        self.git("add", "requirements.txt")
        self.original = self.commit("", CALL)

    def old(self):
        path = self.state / "reviewed.json"
        return intake.read(path) if path.exists() else {}

    def scan(self, n, commit, *, details=False):
        snapshot = dict(checked=f"2025-03-{n:02}T11:00:00Z",
                        items={"default " + URL: ["main", commit, None], "heads main": commit})
        return intake.scan(self.state, self.old(), snapshot, self.repo, self.original, None, URL,
                           with_reviews=details)

    def draft(self, resume=False):
        return caller_review.draft(self.state, self.repo, self.lib,
                                   **({"resume": ID} if resume else {"start": self.plan}))

    def accept(self, draft):
        caller_review.record(self.state, draft, dict(draft, assessment=READING), "Read entire batch")

    def test_guarded_return_moved_constraint_and_explicit_close(self):
        self.scan(1, self.original)
        self.accept(self.draft())
        repaired = self.commit("", FALLBACK)
        scan = self.scan(2, repaired)
        self.assertEqual(scan["still_owed"][ID], READING["next_check"])
        later = self.draft(resume=True)
        info = later["evidence"]
        self.assertEqual(later["previous"]["assessment"], READING)
        self.assertEqual(later["previous"]["changed_paths"], ["test_app.py"])
        self.assertEqual(info["tests"][0]["handlers"], [4])
        self.assertTrue(info["tests"][0]["syntax_changed"])
        self.assertEqual(len(info["sites"]), len(info["later_sites"]))
        self.assertEqual(info["constraints"][self.original]["hits"], {"requirements.txt": [1]})
        # Assessing something else does not move the last caller assessment.
        intake.record(self.state, scan["token"], "Other review", {"other": "Wait"}, {})
        self.git("mv", "requirements.txt", "pyproject.toml")
        moved = self.commit("", "def test_call(): launch()")
        self.git("replace", moved, self.original)
        self.scan(3, moved)
        latest = self.draft(resume=True)
        self.assertEqual(latest["previous"]["at"], self.original)
        self.assertEqual(latest["previous"]["changed_paths"],
                         ["pyproject.toml", "requirements.txt", "test_app.py"])
        self.assertEqual(latest["evidence"]["later_sites"], [])
        self.assertEqual(latest["evidence"]["constraints"][moved]["hits"], {"pyproject.toml": [1]})
        self.accept(latest)
        self.assertEqual(self.old()["reviews"][ID]["original"], self.original)
        self.assertEqual(self.old()["reviews"][ID]["at"], moved)
        quiet = self.scan(4, moved)
        self.assertFalse(quiet["changed"])
        self.assertIn(ID, quiet["still_owed"])
        intake.record(self.state, quiet["token"], "Verified", {}, {ID: "Both tested"})
        self.assertNotIn("reviews", self.old())
        self.assertIn(ID, self.old()["recent"][-2]["reviews"])
        self.assertEqual(self.old()["followups"], {"other": "Wait"})

    def test_scan_points_to_review_after_unrelated_change_and_new_reminder(self):
        self.assertNotIn("resume_caller_reviews", self.scan(1, self.original))
        self.accept(self.draft())
        (self.repo / "README.md").write_text("Unrelated change", encoding="utf-8")
        other = self.commit("", CALL)
        batch = self.scan(2, other)
        self.assertEqual(batch["resume_caller_reviews"], [ID])
        self.assertNotIn(READING["counterevidence"], json.dumps(batch))
        reminder = "Check both versions in the next CI run"
        intake.record(self.state, batch["token"], "Read", {ID: reminder, "other": "Wait"}, {})
        quiet = self.scan(3, other)
        self.assertFalse(quiet["changed"])
        self.assertEqual(quiet["resume_caller_reviews"], [ID])
        self.assertEqual(quiet["still_owed"], {ID: reminder, "other": "Wait"})
        previous = self.draft(resume=True)["previous"]
        self.assertEqual(previous["current_reminder"], reminder)
        self.assertEqual(previous["assessment"], READING)
        status = [sys.executable, "-B", intake.__file__, "--state", str(self.state),
                  "status", "--followup"]
        item = json.loads(subprocess.check_output([*status, ID]))
        self.assertEqual(item["current_reminder"], reminder)
        self.assertEqual(item["saved_review"]["assessment"], READING)
        self.assertEqual(item["saved_review"]["at"], self.original)
        intake.record(self.state, quiet["token"], "Verified", {}, {ID: "Both tested"})
        closed = self.scan(4, other, details=True)
        self.assertNotIn("resume_caller_reviews", closed)
        self.assertNotIn("caller_review_context", closed)
        self.assertEqual(closed["still_owed"], {"other": "Wait"})
        self.assertEqual(subprocess.run([*status, ID], capture_output=True).returncode, 2)
        self.assertEqual(json.loads(subprocess.check_output([*status, "other"]))["current_reminder"], "Wait")

        # Reusing an ID must not revive a closed assessment from recent history.
        intake.record(self.state, closed["token"], "New work", {ID: "Different decision"}, {})
        self.assertIn(ID, self.old()["recent"][0]["reviews"])
        self.assertEqual(json.loads(subprocess.check_output([*status, ID])),
                         dict(id=ID, current_reminder="Different decision", saved_review=None))

    def test_review_context_uses_oldest_batch_and_distinguishes_saved_reviews(self):
        self.scan(1, self.original)
        self.accept(self.draft())

        (self.repo / "requirements-dev.txt").write_text("tool==1\n", encoding="utf-8")
        second = self.commit("", CALL)
        self.scan(2, second)
        other_plan = dict(self.plan, id="dev-tool", distribution="tool", owner="Build reviewer",
                          decision="When can we update the tool?", when="Before the build change")
        other = caller_review.draft(self.state, self.repo, self.lib, start=other_plan)
        self.accept(other)

        (self.repo / "README.md").write_text("Unrelated change", encoding="utf-8")
        unrelated = self.commit("", CALL)
        first_batch = self.scan(3, unrelated)
        self.manifest.write_text("lib==2\n", encoding="utf-8")
        touched = self.commit("", CALL)
        self.assertNotIn("caller_review_context", first_batch)
        queued = self.scan(4, touched, details=True)
        self.assertTrue(queued["rescan_after_review"])
        self.assertEqual(queued["token"], first_batch["token"])
        self.assertEqual(queued["resume_caller_reviews"], ["dev-tool", ID])
        context = queued["caller_review_context"]
        self.assertEqual(context[ID], dict(owner=self.plan["owner"], decision=self.plan["decision"],
                                          when=self.plan["when"], reviewed_at=self.original,
                                          touched_in_batch=[], changed_since_review=[]))
        self.assertEqual(context["dev-tool"], dict(owner=other_plan["owner"],
                                                  decision=other_plan["decision"],
                                                  when=other_plan["when"], reviewed_at=second,
                                                  touched_in_batch=[], changed_since_review=[]))
        self.assertNotIn("caller_review_context", intake.read(self.state / "candidate.json")["report"])

        intake.record(self.state, queued["token"], "Reviewed unrelated work", {}, {})
        context = self.scan(4, touched, details=True)["caller_review_context"]
        self.assertEqual(context[ID]["touched_in_batch"], ["requirements.txt"])
        self.assertEqual(context["dev-tool"]["touched_in_batch"], [])

        # Recording the other review advances intake without revisiting ID.
        self.accept(caller_review.draft(self.state, self.repo, self.lib, resume="dev-tool"))
        quiet = self.scan(5, touched, details=True)
        self.assertFalse(quiet["changed"])
        context = quiet["caller_review_context"]
        self.assertEqual(context[ID]["touched_in_batch"], [])
        self.assertEqual(context[ID]["changed_since_review"], ["requirements.txt"])
        self.assertEqual(context["dev-tool"]["changed_since_review"], [])
        self.assertEqual(self.draft(resume=True)["previous"]["changed_paths"], ["requirements.txt"])
        self.accept(self.draft(resume=True))
        current = self.scan(6, touched, details=True)
        self.assertEqual(current["caller_review_context"][ID]["changed_since_review"], [])

    def test_review_context_points_to_old_path_and_resume_finds_replacement(self):
        self.scan(1, self.original)
        self.accept(self.draft())
        self.scan(2, self.original)
        self.accept(caller_review.draft(self.state, self.repo, self.lib,
                                        start=dict(self.plan, id="build", distribution="tool")))
        self.git("mv", "requirements.txt", "requirements-prod.txt")
        moved = self.commit("", CALL)
        batch = self.scan(3, moved)
        intake.record(self.state, batch["token"], "Check before release",
                      {ID: "Revisit the release check"}, {})
        quiet = self.scan(4, moved, details=True)
        self.assertFalse(quiet["changed"])
        context = quiet["caller_review_context"]
        self.assertEqual(context["build"]["changed_since_review"], [])
        self.assertEqual(context[ID]["changed_since_review"], ["requirements.txt"])
        intake.record(self.state, quiet["token"], "Verified build", {}, {"build": "Unaffected"})
        remaining = self.scan(5, moved, details=True)
        self.assertEqual(list(remaining["caller_review_context"]), [ID])
        prior = self.draft(resume=True)["previous"]
        self.assertEqual(prior["changed_paths"], ["requirements-prod.txt", "requirements.txt"])
        self.assertEqual(prior["current_reminder"], "Revisit the release check")
        self.assertEqual(prior["assessment"], READING)

    def test_review_paths_use_the_same_encoding_as_the_saved_tree(self):
        # Use the index so the host filesystem need not support this name.
        name = "requirements-東京.txt"

        def version(data):
            git = ["git", "-C", str(self.repo)]
            oid = subprocess.check_output(git + ["hash-object", "-w", "--stdin"],
                                          env=intake.git_env(), input=data).strip()
            subprocess.run(git + ["update-index", "-z", "--index-info"], check=True,
                           env=intake.git_env(), input=b"100644 " + oid + b"\t" + name.encode() + b"\0")
            self.git("commit", "-qm", "Change pin")
            return self.git("rev-parse", "HEAD")

        first = version(b"lib==1\n")
        self.scan(1, first)
        self.accept(self.draft())
        later = version(b"lib==2\n")
        decode = intake.os.fsdecode

        def ascii_host(value):
            if isinstance(value, bytes):
                return value.decode("ascii", "surrogateescape")
            return decode(value)

        with patch.object(intake.os, "fsdecode", ascii_host):
            batch = self.scan(2, later, details=True)
            context = batch["caller_review_context"][ID]
            resumed = self.draft(resume=True)
        for paths in (batch["commits"][0]["paths"], context["touched_in_batch"],
                      context["changed_since_review"], resumed["previous"]["changed_paths"]):
            with self.subTest(paths=paths):
                self.assertEqual(paths, [name])

    def test_trail_preserves_non_utf8_bytes_in_unrelated_paths(self):
        with patch.object(intake, "git_output", return_value=b"one-\xff\0two-\xfe\0"):
            paths = intake.diff_paths(self.repo, self.original, self.original)
        self.assertEqual([p.encode("utf-8", "surrogateescape") for p in paths],
                         [b"one-\xff", b"two-\xfe"])

    def test_review_context_keeps_paths_touched_only_in_an_earlier_commit(self):
        self.scan(1, self.original)
        self.accept(self.draft())
        self.manifest.write_text("lib==2\n", encoding="utf-8")
        self.commit("", CALL)
        last = self.commit("", FALLBACK)
        batch = self.scan(2, last, details=True)
        self.assertEqual([c["paths"] for c in batch["commits"]], [["requirements.txt"], ["test_app.py"]])
        self.assertEqual(batch["caller_review_context"][ID]["touched_in_batch"],
                         ["requirements.txt", "test_app.py"])

    def test_review_context_separates_reverts_from_missing_history(self):
        self.scan(1, self.original)
        self.accept(self.draft())
        self.commit("", FALLBACK)
        reverted = self.commit("", CALL)
        batch = self.scan(2, reverted, details=True)
        item = batch["caller_review_context"][ID]
        self.assertEqual(item["touched_in_batch"], ["test_app.py"])
        self.assertEqual(item["changed_since_review"], [])
        saved = self.old()["reviews"]
        saved[ID]["at"] = "1" * 40
        self.assertIsNone(intake.review_context(self.repo, batch, saved)[ID]["changed_since_review"])

    def test_queued_head_and_stale_or_edited_draft(self):
        self.scan(1, self.original)
        first = self.draft()
        second = self.commit("", FALLBACK)
        self.scan(2, second)
        pending = self.draft()
        self.assertTrue(pending["newer_waiting"])
        self.assertEqual(pending["at"], self.original)
        for wrong in (first, dict(pending, token="elsewhere"), dict(pending, evidence={})):
            with self.assertRaisesRegex(ValueError, "superseded"):
                caller_review.record(self.state, pending, dict(wrong, assessment=READING), "no")
        with self.assertRaisesRegex(ValueError, "nonempty"):
            caller_review.record(self.state, pending, pending, "no")
        self.assertEqual(self.old(), {})
        self.accept(pending)
        with self.assertRaisesRegex(ValueError, "Already"):
            self.draft(resume=True)
        self.scan(3, second)
        with self.assertRaisesRegex(ValueError, "already open"):
            self.draft()
        self.assertEqual(self.draft(resume=True)["at"], second)
        with self.assertRaisesRegex(ValueError, "newer scan"):
            self.accept(first)
        self.assertEqual(self.old()["snapshot"]["head"], self.original)

    def test_different_repository_and_absent_pin_stop(self):
        self.scan(1, self.original)
        with self.assertRaisesRegex(ValueError, "nonempty"):
            caller_review.draft(self.state, self.repo, self.lib, start=dict(self.plan, extra="ignored"))
        with self.assertRaisesRegex(ValueError, "receiving repository"):
            caller_review.draft(self.state, self.repo, self.lib, start=dict(self.plan, consumer="other"))
        with self.assertRaises(subprocess.CalledProcessError):
            caller_review.draft(self.state, self.repo, self.repo, start=self.plan)
        self.assertEqual(self.old(), {})

    def test_ambiguous_receiver_stops_even_at_same_commit(self):
        self.scan(1, self.original)
        path = self.state / "candidate.json"
        batch = intake.read(path)
        items = batch["snapshot"]["items"]
        items["default https://example.org/fork"] = items["default " + URL]
        intake.save(path, batch)
        with self.assertRaisesRegex(ValueError, "receiving repository"):
            self.draft()
        self.assertEqual(self.old(), {})

    def test_new_id_must_be_usable_with_close(self):
        self.scan(1, self.original)
        for name in ("--flag", "-v"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "hyphen"):
                caller_review.draft(self.state, self.repo, self.lib, start=dict(self.plan, id=name))
        self.assertEqual(self.old(), {})

    def test_command_round_trip_and_replace_ref(self):
        newer = self.commit("", FALLBACK)
        self.git("replace", newer, self.original)
        self.assertEqual(self.scan(1, newer)["commits"][0]["paths"], ["test_app.py"])
        plan = self.lib / "plan.json"
        plan.write_text(json.dumps(self.plan), encoding="utf-8")
        cmd = [sys.executable, "-B", str(Path(caller_review.__file__)), "--state", str(self.state),
               "--repo", str(self.repo), "--library", str(self.lib), "--start", str(plan)]
        draft = json.loads(subprocess.check_output(cmd))
        self.assertEqual(draft["evidence"]["tests"][0]["handlers"], [4])
        self.assertFalse(self.old())
        reply = self.lib / "read.json"
        edited = deepcopy(draft)
        edited["assessment"] = READING
        reply.write_text(json.dumps(edited), encoding="utf-8")
        result = subprocess.check_output(cmd + ["--record", str(reply), "--summary", "Read"])
        self.assertEqual(json.loads(result), {"kept": ID, "rescan": False})
        self.assertEqual(self.old()["reviews"][ID]["assessment"], READING)
        quiet = self.scan(2, newer)
        activity = self.lib / "activity.json"
        snapshot = intake.read(self.state / "candidate.json")["snapshot"]
        intake.save(activity, dict(checked=quiet["activity_at"], items=snapshot["items"]))
        details = json.loads(subprocess.check_output([
            sys.executable, "-B", str(Path(intake.__file__)), "--state", str(self.state), "scan",
            "--repo", str(self.repo), "--repository", URL, "--activity", str(activity), "--review-context"]))
        self.assertEqual(details["token"], quiet["token"])
        self.assertEqual(details.pop("caller_review_context")[ID]["changed_since_review"], [])
        self.assertEqual(details, quiet)
        subprocess.check_call([sys.executable, "-B", str(Path(intake.__file__)),
                               "--state", str(self.state), "record", quiet["token"], "Checked",
                               "--close", ID, "Both versions pass"])
        self.assertNotIn("reviews", self.old())
        self.assertEqual(self.old()["followups"], {})
