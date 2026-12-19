"""Check the research receipts offline. No network, package installs or service startup."""
import csv
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent / "pilot"


class Freshness(unittest.TestCase):
    def test_runner_inputs_and_observed_plans(self):
        data = (HERE / "freshness/run-4.csv").read_text(encoding="utf-8").splitlines()
        rows = list(csv.DictReader(line for line in data if not line.startswith("#")))
        expected = {"fresh": 17, "note": 2, "source": 5, "source-and-binary": 6}
        self.assertEqual(len(rows), 68)
        for key, builds in expected.items():
            group = [r for r in rows if r["strategy"] == key]
            self.assertEqual(len(set(r["case"] for r in group)), 17)
            self.assertEqual(sum(r["compiled"] == "True" for r in group), builds)
            self.assertEqual(sum(r["case"].startswith("warm timing ") for r in group), 9)
            for row in group:
                changed = row["case"] == "exact mutation" and key != "note"
                replaced = row["case"] == "after-source-read replacement" and key in ("note", "source")
                absent = "remove" if changed or replaced else "keep"
                self.assertEqual(row["plans"], f"absent={absent} present=remove")

    def test_jvm_warm_then_stale_and_repaired(self):
        reports = json.loads((HERE / "freshness/evidence/results.json").read_text(encoding="utf-8"))
        self.assertEqual([row["run"] for row in reports], [
            "01-warm-baseline", "02-advisory-unfollowed", "03-fresh", "04-keyed-repair", "05-keyed-restore"])
        for i, row in enumerate(reports):
            failure = i in (2, 3)
            self.assertEqual([row[k] for k in ("tests", "skipped", "failures", "errors")],
                             [3, 0, int(failure), 0])
            self.assertEqual(row["cases"]["testPolicyOnlyMismatchIsReported()"], "passed")
            self.assertEqual(row["cases"]["stored override: true"], "passed")
            absent = row["cases"]["stored override: false"]
            if failure:
                self.assertIn("MISMATCH stored override=false", absent)
            else:
                self.assertEqual(absent, "passed")


class Callers(unittest.TestCase):
    def test_allocation_and_external_state(self):
        root = HERE / "callers"
        workers = [json.loads(line) for line in (root / "submissions.jsonl").read_text().splitlines()]
        jobs = list(csv.DictReader((root / "broker.txt").read_text().splitlines(), delimiter=" "))
        self.assertEqual(len(workers), 12)
        self.assertEqual(len({worker["id"] for worker in workers}), 12)
        self.assertEqual(len(jobs), 48)
        for pack in ("X", "Y"):
            for arm in "snv":
                group = [worker for worker in workers if (worker["pack"], worker["arm"]) == (pack, arm)]
                self.assertEqual(len(group), 2)
                fault = "implicit" if pack == "X" else "explicit"
                for worker in group:
                    results = [j for j in jobs if j["id"] == worker["id"]]
                    self.assertCountEqual([j["build"] for j in results], ["implicit", "explicit", "stock", "refactor"])
                    for job in results:
                        self.assertEqual((job["resets"], job["describes"], job["before"]), ("1", "2", "2"))
                        self.assertEqual(job["exit"], "1" if job["build"] == fault else "0")
                        self.assertEqual(job["after"] != job["before"], job["build"] == fault)


class Precommitments(unittest.TestCase):
    def verify(self, root, manifest):
        import hashlib
        for line in (root / manifest).read_text().splitlines():
            digest, filename = line.split("  ", 1)
            self.assertEqual(hashlib.sha256((root / filename).read_bytes()).hexdigest(), digest, filename)

    def test_caller_sources(self):
        self.verify(HERE / "callers", "frozen")
