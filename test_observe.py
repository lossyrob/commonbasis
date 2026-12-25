from copy import deepcopy
import json
import subprocess
import shutil
from pathlib import Path
from unittest.mock import patch
import tempfile
import unittest

import check_reader
import loop
import observe
from experiments.git_fixture import isolate_git


class OperatorTests(unittest.TestCase):
    def setUp(self):
        isolate_git(self)
        self.work = dict(turn=3, limit=1, next_limit=1, scope=["a"], items=[
            dict(id="a", title="A", source="a.md", finish="Check A", evidence="a.md"),
            dict(id="b", title="B", source="b.md", finish="Check B", after=["a"]),
            dict(id="c", title="C", source="c.md", finish="Check C", after=["b"])])
        self.report = {"passages": [], "untriaged": []}

    def test_forecast_and_proposal_come_from_checkpoint(self):
        original = deepcopy(self.work)
        for width in (1, 2, 5):
            work = dict(self.work, next_limit=width)
            state = observe.projection(work, self.report)
            text, _ = loop.render(work, self.report)
            self.assertEqual(observe.recorded_plan(text), state["waves"] or [[]])
            self.assertEqual(state["proposed"], state["ready"][:width])
            self.assertTrue(set(state["ready"]).isdisjoint(state["waiting"] + state["done"]))
        self.assertEqual(self.work, original)

    def test_intake_suspends_the_proposal(self):
        self.report["untriaged"].append("challenge")
        state = observe.projection(self.work, self.report)
        self.assertFalse(state["proposed"])
        self.assertIn("challenge", state["reviews"][0])

    def test_snapshot_is_safe_without_git_and_escapes_document_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            text = "</script><script>alert(1)</script>"
            (root / "REVIEW.md").write_text(text, encoding="utf-8")
            action = loop.render(self.work, self.report)[0]
            page = observe.build(root, self.work, self.report, action)
            self.assertNotIn(text, page)
            data = json.loads(page.split('id="data">')[1].split("</script>")[0])
            self.assertEqual(data["docs"]["REVIEW.md"], text)
            self.assertIsNone(data["sourceStates"])
            self.assertEqual(data["history"], [data["now"]])
            self.assertEqual(data["upkeep"], [])
            self.assertNotIn("{{data}}", page)

    def test_refresh_preserves_crlf_and_skips_identical_content(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "NEXT.md"
            path.write_bytes(b"first\r\n")
            before = path.stat().st_mtime_ns
            loop.save_report(path, "first\n")
            self.assertEqual(before, path.stat().st_mtime_ns)
            loop.save_report(path, "second\n")
            self.assertEqual(path.read_bytes(), b"second\r\n")

    def test_label_and_link_must_agree_in_the_same_observation(self):
        path = "docs/intent/Probe #12.md"
        expected = {path: ("staged", path, "")}
        for label, link, counts in [("Local only", "spurious", (0, 1)),
                                    ("", "", (1, 0)), ("Local only", "", (0, 0))]:
            row = [path, "Example", label, link]
            labels, links, errors = check_reader.check("abc", expected, {path: row})
            self.assertEqual((labels, links), counts)
            self.assertEqual(len(errors), sum(counts))
        for partial in [{}, {path: None}, {path: ["Local only"]},
                        {path: [path, "Example", "Local only", None]}]:
            with self.assertRaises(ValueError):
                check_reader.check("abc", expected, partial)

    def test_local_result_needs_its_path_and_neither_route_may_offer_a_bogus_link(self):
        row = ["Observed", "study", "Local only", "", "research/study.py"]
        note = ["study · Local only · research/study.py"]
        with patch.object(check_reader, "EVIDENCE", {"study": "research/study.py"}):
            check = check_reader.check_evidence
            self.assertFalse(check("rev", [row], [note], saved=False))
            for field, wrong in [(2, ""), (3, "https://example.org/old"), (4, "")]:
                altered = row.copy()
                altered[field] = wrong
                self.assertTrue(check("rev", [altered], [note], saved=False))
            self.assertTrue(check("rev", [row], [note + ["https://example.org/old"]], saved=False))
            with self.assertRaises(ValueError):
                check("rev", [row], [], saved=False)

    def test_reader_keeps_each_requested_width_once_in_both_states(self):
        args = ["check_reader.py", "browser", "--width", "650", "--width", "540",
                "--width", "850", "--width", "850"]
        widths = (1000, 540, 390, 650, 850)
        reports = {w: ({}, [], [], []) for w in widths}
        with patch("sys.argv", args), patch("builtins.print"), \
                patch.object(check_reader, "fixture", return_value=("rev", {})), \
                patch.object(check_reader, "read_browser", return_value=reports) as read, \
                patch.object(check_reader, "check", return_value=(0, 0, [])), \
                patch.object(check_reader, "check_evidence", return_value=[]):
            self.assertEqual(check_reader.main(), 0)
            self.assertEqual([(call.args[0].name, call.args[2]) for call in read.call_args_list],
                             [("pending", widths), ("committed", widths)])
            reports[650] = ({}, [], [], ["clipped path"])
            self.assertEqual(check_reader.main(), 1)

    def test_reader_requires_each_measured_width_and_its_own_result(self):
        def response(width, layout, wait="Only Blue waits."):
            data = [{}, "Before Hold all <orders>", "After Hold only Blue", wait, [], [], width, layout]
            payload = json.dumps(data).replace("<", "&lt;").replace(">", "&gt;")
            return f'<pre class="probe-result">{payload}</pre>'

        first = response(1000, []) + response(390, [])
        last = response(540, ["study: hidden path"])
        views = check_reader.observations(first + last)
        self.assertEqual(views[540][-1], ["study: hidden path"])
        self.assertEqual(views[390][-1], [])
        wider = check_reader.WIDTHS + (650,)
        with self.assertRaisesRegex(ValueError, "650"):
            check_reader.observations(first + last, wider)
        extra = check_reader.observations(first + last + response(650, []), wider)
        self.assertEqual(set(extra), set(wider))
        for incomplete in ("", response(390, []), response(536, []), last + last,
                           response(540, ""), response(540, None), response(540, [], "Old wait")):
            with self.subTest(report=incomplete), self.assertRaises(ValueError):
                check_reader.observations(first + incomplete)

    def test_previous_header_cannot_stand_in_for_a_requested_section(self):
        path = "docs/intent/Probe #12.md"
        key = path + "#detail"
        expected = {key: ("staged", path, "#detail")}
        for shown, title in [(path, "Example"), ("docs/iterations/Probe #12.md", "Detail")]:
            with self.assertRaisesRegex(ValueError, "Requested"):
                check_reader.check("abc", expected, {key: [shown, title, "Local only", ""]})

    def test_saved_header_escapes_the_filename_and_keeps_the_section(self):
        path = "docs/design/Probe #12.md"
        key = path + "#detail"
        expected = {key: ("saved", path, "#detail")}
        link = "https://github.com/lossyrob/commonbasis/blob/abc/docs/design/Probe%20%2312.md#detail"
        row = [path, "Detail", "", link]
        self.assertEqual(check_reader.check("abc", expected, {key: row}), (0, 0, []))
        for bad in [link.replace("%23", "#"), link.split("#")[0], link.replace("/abc/", "/def/")]:
            row = [path, "Detail", "", bad]
            self.assertEqual(check_reader.check("abc", expected, {key: row})[:2], (0, 1))

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_local_notes_stay_readable_without_claiming_a_file_at_head(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                subprocess.run(["git", "-c", "user.name=Example", "-c", "user.email=a@example.org",
                                "-c", "commit.gpgsign=false", "-c", "core.hooksPath=disabled",
                                *args], cwd=root, check=True, capture_output=True)

            git("init")
            folder = root / "docs/design"
            folder.mkdir(parents=True)
            note = folder / "status.md"
            note.write_bytes(b"# Status\n")
            git("add", ".")
            git("commit", "-m", "Save status")
            twin = folder / "PR #12.md"
            twin.write_bytes(note.read_bytes())
            docs = observe.documents(root)
            self.assertEqual(docs["docs/design/status.md"], docs["docs/design/PR #12.md"])
            states = observe.source_states(root, "HEAD", docs)
            self.assertEqual(states["docs/design/status.md"], "saved")
            self.assertEqual(states["docs/design/PR #12.md"], "local")
            git("add", "docs/design/PR #12.md")
            note.write_bytes(b"# Changed locally\n")
            states = observe.source_states(root, "HEAD", docs)
            self.assertEqual(states["docs/design/status.md"], "edited")
            self.assertEqual(states["docs/design/PR #12.md"], "local")
            git("commit", "-m", "Save a second file")
            self.assertEqual(observe.source_states(root, "HEAD", docs)["docs/design/PR #12.md"], "saved")
            self.assertIsNone(observe.source_states(root, "missing-revision", docs))

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_commitment_evidence_states_follow_the_snapshot_revision(self):
        for committed in (False, True):
            with self.subTest(committed=committed), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                revision, _ = check_reader.fixture(root, evidence_saved=committed)
                sources = check_reader.EVIDENCE
                (root / "README.md").write_text(
                    "[Existing](prose-only.py) [Unknown](missing.py) [Outside](../outside.py) "
                    "[Example](invalid%00file) [Long](" + "a" * 300 + ")",
                    encoding="utf-8")
                (root / "other-untracked.py").touch()
                work = dict(project="project.json", items=[check_reader.decision("Hold only Blue")])
                plan = dict(facts={key: dict(source=ref) for key, ref in sources.items()})
                page = observe.build(root, work, dict(self.report, plan=plan), "# Plan")
                data = json.loads(page.split('id="data">')[1].split("</script>")[0])
                self.assertEqual(data["revision"], revision)
                states = data["sourceStates"]
                self.assertEqual(states[sources["study"]], "saved" if committed else "local")
                self.assertEqual(states[sources["readings"]], "saved" if committed else "local")
                self.assertEqual(states["implementation.py"], "saved" if committed else "edited")
                self.assertEqual(states[sources["unchanged"]], "saved")
                self.assertEqual(states["prose-only.py"], "saved")
                for path in ("missing.py", "outside.py", "other-untracked.py", "unrelated.py", sources["external"]):
                    self.assertNotIn(path, states)
                self.assertNotIn(sources["study"], data["docs"])
                self.assertNotIn("Pending evidence", page)
                self.assertNotIn("other-untracked.py", page)

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_merge_retains_checkpoints_from_the_incoming_branch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                subprocess.run(["git", "-c", "user.name=Example", "-c", "user.email=a@example.org",
                                "-c", "commit.gpgsign=false", "-c", "core.hooksPath=disabled",
                                *args], cwd=root, check=True, capture_output=True)

            git("init")
            git("commit", "--allow-empty", "-m", "Start")
            git("branch", "baseline")
            for turn in (3, 4):
                if turn == 4:
                    (root / "feature.txt").write_bytes(b"one\ntwo\n")
                    git("add", "feature.txt")
                work = dict(self.work, turn=turn)
                (root / "work.json").write_text(json.dumps(work), encoding="utf-8")
                (root / "NEXT.md").write_text(loop.render(work, self.report)[0], encoding="utf-8")
                git("add", "work.json", "NEXT.md")
                git("commit", "-m", str(turn))
            git("branch", "incoming")
            git("checkout", "baseline")
            git("merge", "--no-ff", "incoming", "-m", "Merge")
            current = dict(project=True, text="Current")
            entries = observe.history(root, current)
            self.assertEqual([r.get("turn") for r in entries], [3, 4, None])
            self.assertEqual(entries[-1], current)
            row, = observe.upkeep(root)
            self.assertEqual((row["recordsOnly"], row["commits"]), (1, 2))
            self.assertGreater(row["handoff"], 0)
            self.assertGreater(row["state"], 0)
            self.assertEqual(row["other"], 2)
            self.assertEqual(row["total"], row["state"] + row["handoff"] + 2)

            # A records change and reversal disappear from the diff, not from the cost.
            git("checkout", "-b", "revisions")
            (root / "NEXT.md").write_bytes(b"Temporary plan\n")
            git("commit", "-am", "Revise")
            git("revert", "--no-edit", "HEAD")
            git("checkout", "baseline")
            git("merge", "--no-ff", "revisions", "-m", "Merge revisions")
            recent, earlier = observe.upkeep(root)
            self.assertEqual(earlier, row)
            self.assertEqual((recent["recordsOnly"], recent["commits"], recent["total"]), (2, 2, 0))
