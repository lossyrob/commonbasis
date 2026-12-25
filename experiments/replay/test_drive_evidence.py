"""Offline checks of the saved report and the limits of its applicability."""
from collections import Counter
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parent / "drives"


def read(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


class DriveEvidence(unittest.TestCase):
    def test_attempts(self):
        rec = read("receipt")
        self.assertEqual(rec["stats"]["flaky"], 1)
        self.assertEqual(len(rec["tests"]), 8)
        for browser in ["chromium", "firefox"]:
            rows = [t for t in rec["tests"] if t["browser"] == browser]
            self.assertEqual(sorted(t["line"] for t in rows), [69, 81, 102, 119])
            for row in rows:
                run, = row["attempts"]
                self.assertEqual((row["outcome"], run["status"], run["retry"]),
                                 ("expected", "passed", 0))
                if row["line"] == 81:
                    self.assertEqual(run["path_equalities"], [86, 92, 97])
        jobs = rec["jobs"]
        self.assertEqual({j["head_sha"] for j in jobs}, {rec["head"]})
        self.assertEqual({j["name"] for j in jobs if j["conclusion"] != "success"},
                         {"tests_check", "check_links"})
        self.assertTrue(all(j["completed_at"] < rec["merged"] for j in jobs))

    def test_sources(self):
        rec, sources = read("receipt"), read("sources")
        self.assertEqual(sources["ci"]["commit"], rec["run"]["commitHash"])
        self.assertEqual(sources["pre"]["commit"], rec["run"]["prBaseHash"])
        self.assertEqual(sources["landed"]["commit"], rec["merge"])
        self.assertEqual(len({sources[s]["commit"] for s in ["ci", "landed", "shipped"]}), 3)
        self.assertEqual(len(sources["ci"]["sha256"]), 4)
        for path, digest in sources["ci"]["sha256"].items():
            for stage in ("landed", "shipped"):
                self.assertEqual(sources[stage]["sha256"][path], digest)
        tree = "packages/tree-extension/src/index.ts"
        stages = ["pre", "ci", "landed", "shipped", "current"]
        self.assertEqual(len({sources[s]["sha256"][tree] for s in stages}), 1)
        rows = read("specs")
        self.assertEqual(Counter(r[0] for r in rows), {"nb": 17, "jl": 17})
        self.assertEqual({p for _, p, _, hit in rows if hit},
                         {"ui-tests/test/drives.spec.ts", "ui-tests/test/kernels.spec.ts"})
        for key, path, digest, hit in rows:
            if hit:
                stage = {"nb": "shipped", "jl": "lite"}[key]
                self.assertEqual(sources[stage]["sha256"][path], digest)
