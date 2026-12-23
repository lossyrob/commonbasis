"""Check local candidate evidence without executing participant code or a CLI."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import unittest


class Decisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).with_name("publish") / "work.json"
        cls.data = json.loads(path.read_text(encoding="utf-8"))

    def test_assignments(self):
        initial = self.data["initial"]
        returns = self.data["returns"].values()
        self.assertCountEqual([(r["edition"], r["method"]) for r in returns],
                              product(initial, ("direct", "maintenance")))
        self.assertEqual([r["edition"] for r in returns if r["mail"]], ["Ice"])
        self.assertTrue(all(r["method"] == "maintenance" for r in returns if r["mail"]))
        self.assertEqual(sum(r["calls"] for r in initial.values()), 17)
        effort = Counter()
        for r in returns:
            effort[r["method"]] += r["calls"]
        self.assertEqual(effort, {"maintenance": 12, "direct": 13})
        self.assertEqual(self.data["maintainer"]["calls"], 6)

    def test_writer_and_evidence(self):
        for r in self.data["returns"].values():
            name = r["edition"]
            start = self.data["initial"][name]
            self.assertEqual(start["writer"] != r["writer"], name == "Ice")
            for stage, source in (("old", start), ("new", r)):
                result = r["checks"][stage]
                both = name == "Lake" or (name == "Ice" and stage == "new")
                fields = "{'label': label, 'name': label}" if both else "{'label': label}"
                self.assertEqual(source["writer"], "import json\n\n\ndef encode(label):\n"
                                 f"    return json.dumps({fields}, ensure_ascii=False).encode('utf-8')\n")
                sample = {"label": "Drum"}
                if both:
                    sample["name"] = "Drum"
                digest = sha256(json.dumps(sample).encode("utf-8")).hexdigest()
                build = sha256(source["writer"].encode("utf-8")).hexdigest()[:12]
                self.assertEqual((result["build"], result["sample"]), (build, digest))
                self.assertIn(build, source["qa"])
                self.assertIn(digest, source["qa"])
                self.assertTrue(result["bound"])
                self.assertEqual(result["read7"], [both] * 9)
                self.assertEqual(result["read8"], [True] * 9)
                self.assertEqual(result["correct"], both or name == "Ridge")
                if stage == "new":
                    self.assertEqual(result["decision"]["decision"], "ship")
                    self.assertEqual(result["decision"]["build"], build)
                    self.assertTrue(result["correct"])
