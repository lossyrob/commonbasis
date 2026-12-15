from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import loop
import observe


class OperatorTests(unittest.TestCase):
    def setUp(self):
        self.work = json.loads((loop.ROOT / "work.json").read_bytes())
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
