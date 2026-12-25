"""Check the archived release observations for a misleading green result."""
import hashlib
import json
from pathlib import Path
import unittest


BASE = Path(__file__).parent


class MenuEvidence(unittest.TestCase):
    def test_receipt_and_control(self):
        data = (BASE.parent / "factory/periods/13/menu.json").read_bytes()
        self.assertEqual(hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest(),
                         "914da70c3260cec20a0943ff443b17569eba6b8dc376f49ead02fd50ea6eb8d5")
        saved = json.loads(data)
        original = json.loads((BASE / "drives/release.json").read_bytes())
        self.assertEqual(saved["run"], original["run"]["buildHref"])
        self.assertEqual(saved["commit"], original["run"]["commitHash"])
        rows = saved["tests"]
        self.assertEqual(len(rows), 6)
        self.assertEqual({(r["status"], r["retry"]) for r in rows}, {("passed", 0)})
        for browser in ("chromium", "firefox"):
            cases = {r["line"]: r["steps"] for r in rows if r["browser"] == browser}
            self.assertEqual(set(cases), {261, 281, 304})
            clicks = {line: [n for src, n, step in steps if src == "helper" and step == "Click"]
                      for line, steps in cases.items()}
            self.assertEqual(clicks, {261: [233], 281: [], 304: [233, 302, 233, 302]})
            self.assertEqual([step for _, _, step in cases[261] if step.startswith(
                ("Press ", "Expect "))], ['Press "Enter"'])
            self.assertEqual([step for _, _, step in cases[281]], [
                'Press "Control+Shift+Q"', 'Expect "toContainText"',
                'Press "Escape"', 'Expect "toHaveCount"'])
