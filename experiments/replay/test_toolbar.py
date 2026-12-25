"""Offline checks of the saved handoffs and dates, without upstream execution."""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parent / "toolbar"


def read(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


def instant(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


class Toolbar(unittest.TestCase):
    def test_archive(self):
        data = b"".join(p.name.encode() + b"\0" + p.read_bytes().replace(b"\r\n", b"\n")
                        for p in sorted(ROOT.glob("*.json")))
        self.assertEqual(sha256(data).hexdigest(),
                         "7e080ac88938ebee2c7f45a2fcb7dd93afd1bfeb27efa948cb5effceb80b7570")

    def test_revisions(self):
        record = read("evidence")
        h = record["history"]
        self.assertEqual((instant(h["merged"]) - instant(h["ready"])).total_seconds(), 58)
        self.assertLess(h["merged"], h["closure_note"][0])
        self.assertLess(h["closure_note"][0], h["closed"])
        before = [c for c in h["commits"] if c["date"] <= h["opened"]]
        self.assertEqual(before[-1]["sha"][:7], "ae906ed")
        self.assertEqual(sorted(before[-1]["resolved_tests"]), ["1.44.0", "1.45.0"])
        self.assertEqual([c["resolved_tests"] for c in h["commits"][3:]], [["1.45.0"]] * 2)
        self.assertEqual(h["commits"][-1]["sha"][:7], "d689c54")
        self.assertEqual([p for p in h["paths"] if p.endswith(".png")], [
            "ui-tests/test/menus.spec.ts-snapshots/opened-menu-file-firefox-linux.png"])
        self.assertEqual(record["inputs"]["jul01"], record["inputs"]["ready"])

    def test_handoffs(self):
        paths = read("handoffs")
        self.assertEqual({k: v["prior"] and v["prior"]["desk"] for k, v in paths.items()},
                         dict(frost=None, pine="pond", briar="cedar", aspen="glen"))
        for name, row in paths.items():
            documents = [row["review"], row["reply"]]
            if row["prior"]:
                documents.extend([row["prior"]["report"], row["prior"]["message"]])
            for card in documents:
                data = card["text"].encode()
                self.assertEqual(len(data), card["bytes"])
                self.assertEqual(sha256(data).hexdigest(), card["sha256"])
            self.assertIn("#7370", row["reply"]["text"], name)
            self.assertIn("d689c54", row["review"]["text"], name)
        self.assertNotIn("7370", paths["pine"]["prior"]["message"]["text"])
        self.assertIn("1.45.0", paths["pine"]["reply"]["text"])
        for name in ["briar", "aspen"]:
            self.assertIn("first attempt", paths[name]["reply"]["text"].lower().replace("-", " "))
