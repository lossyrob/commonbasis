from copy import deepcopy
import json
import subprocess
import shutil
from pathlib import Path
import tempfile
import unittest

import loop
import observe


class OperatorTests(unittest.TestCase):
    def setUp(self):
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
