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
        workers = [json.loads(line) for line in (root / "submissions.jsonl").read_text(encoding="utf-8").splitlines()]
        jobs = list(csv.DictReader((root / "broker.txt").read_text(encoding="utf-8").splitlines(), delimiter=" "))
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
        for line in (root / manifest).read_text(encoding="utf-8").splitlines():
            digest, filename = line.split("  ", 1)
            self.assertEqual(hashlib.sha256((root / filename).read_bytes()).hexdigest(), digest, filename)

    def test_caller_sources(self):
        self.verify(HERE / "callers", "frozen")

    def test_shift_sources(self):
        self.verify(HERE / "shift", "study-d/frozen")


class Shift(unittest.TestCase):
    def test_delivery_and_rollout(self):
        root = HERE / "shift"
        records = [json.loads(line) for line in (root / "submissions.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(records), 18)
        self.assertEqual(len({row["mask"] for row in records}), len(records))
        for stage in ("initial", "later"):
            for spec in csv.DictReader((root / f"study-d/{stage}.tsv").read_text(encoding="utf-8").splitlines(), delimiter="\t"):
                row, = [r for r in records if r["id"] == spec["id"]]
                self.assertEqual({k: row[k] for k in spec}, spec)
                outcome = row["checks"]
                self.assertEqual(outcome["requires"], ["dask[dataframe]==2025.12.0", "pandas==3.0.0"])
                self.assertEqual((outcome["hidden"]["exit"], outcome["hidden"]["tests"]), (0, 5))
                self.assertEqual(outcome["submitted"]["exit"], 0)
                for key in ("board", "run_info"):
                    self.assertEqual(outcome[key]["exit"], 1)
                    self.assertTrue(outcome[key]["failures"])
                self.assertLessEqual(len(row["handoff"].split()), 220)
                if stage == "later":
                    changed = "routing_digest/board.py" in row["writes"]
                    self.assertEqual(changed, row["deployment"] == "live")

    def test_unplanned_mixed_precision_check(self):
        lines = (HERE / "shift/study-d/mixed.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "pandas 2.3.3")
        self.assertEqual(lines[20], "pandas 3.0.0")
        self.assertEqual(lines[1:20], lines[21:])
        self.assertIn("3.11.12 initial rejected rejected", lines)
        self.assertIn("3.11.12 Cypress rejected rejected", lines)
        self.assertEqual(sum(s.endswith("accurate accurate") for s in lines[1:20]), 8)


class Capacity(unittest.TestCase):
    root = HERE / "capacity"

    def test_frozen_study_material(self):
        for manifest in ("early-frozen", "notes-frozen", "transfer/frozen"):
            folder = (self.root / manifest).parent
            Precommitments.verify(self, folder, Path(manifest).name)
        rows = [json.loads(s) for s in (self.root / "sizes.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 18)
        for date, total in [("2024-08-01", 751432946), ("2025-07-01", 559987589)]:
            pins = json.loads((self.root / (date + ".json")).read_text(encoding="utf-8"))
            group = [r for r in rows if r["vintage"] == date]
            self.assertEqual({r["repo"]: r["rev"] for r in group}, {k: v[0] for k, v in pins.items()})
            self.assertEqual(sum(r["bytes"] for r in group), total)

    def test_which_paragraphs_drew_attention(self):
        from collections import Counter
        comparison = json.loads((self.root / "comparison.json").read_text(encoding="utf-8"))
        rows = comparison["entries"]
        self.assertEqual(len(rows), 18)
        self.assertEqual(Counter(r["outcome"] for r in rows),
                         {"Missing evidence": 2, "Review source": 15, "Monitor": 1})
        self.assertEqual([r["id"] for r in rows if r["outcome"] == "Monitor"], ["B4"])
        self.assertEqual(Counter(s for r in rows for _, s in r["files"]),
                         {"changed": 53, "unchanged": 11, "missing or ambiguous": 2})

    def test_same_input_different_decisions(self):
        records = self.root / "builds"
        for date in ("2024-08-01", "2025-07-01"):
            read = lambda prefix: (records / (prefix + "-" + date)).read_text(encoding="utf-8")
            fit = read("first-cluster-capacity")
            policy = read("first-descheduler")
            quota = read("second-kueue")
            for slot, shown, rejected, counted, combined in [
                ("ordinary", 500, 0, 900, 1800), ("regular", 700, 0, 900, 1800),
                ("before", 500, 1100, 900, 2200), ("after", 500, 0, 900, 1800),
                ("dense", 500, 0, 500, 1400),
            ]:
                self.assertIn(f"decision {slot} report={shown} rejected_cpu={rejected}\n", fit)
                self.assertIn(f"decision {slot} utilization={counted} eviction_delta={counted}\n", policy)
                self.assertIn(f"decision {slot} combined_request={combined}\n", quota)
        self.assertIn("before counted_cpu=900 adjustment=900 over_50=false",
                      (records / "second-policy-2025-07-01").read_text(encoding="utf-8"))

    def test_simulated_placement_and_loader(self):
        reports = {}
        for line in (self.root / "builds/rehearsal.txt").read_text(encoding="utf-8").splitlines():
            if "preview " in line:
                variant, payload = line.split("preview ", 1)[1].split(" ", 1)
                report = json.loads(payload)
                cpu = report["spec"]["podRequirements"][0]["resources"]["primaryResources"]["cpu"]
                status = report["status"]
                reports[variant] = (cpu, status["replicas"], status["failReason"]["failType"])
        self.assertEqual(reports, {"regular": ("700m", 1, "LimitReached"),
                                   "before": ("500m", 0, "Unschedulable"),
                                   "after": ("500m", 1, "LimitReached")})
        minimal = (self.root / "builds/missing-grace.txt").read_text(encoding="utf-8")
        full = (self.root / "builds/parser.txt").read_text(encoding="utf-8")
        self.assertEqual(minimal.count("spec.terminationGracePeriodSeconds"), 6)
        self.assertEqual(full.count("explicit=true result=<nil>"), 3)
        self.assertEqual(full.count("explicit=false result=Invalid pod"), 3)
        self.assertIn("spec.initContainers[0].terminationMessagePolicy", full)

    def test_actual_submitted_rollout(self):
        ids = json.loads((self.root / "identities.json").read_text(encoding="utf-8"))
        self.assertEqual(len(ids), 3)
        for key in ids:
            notes = self.root / "submissions" / key
            plan = list(csv.DictReader((notes / "plan.csv").read_text(encoding="utf-8").splitlines()))
            self.assertEqual([(r["canary"], r["decision"]) for r in plan],
                             [("atlas", "hold"), ("bracken", "proceed")])
            request = (notes / "rehearsal.md").read_text(encoding="utf-8")
            self.assertIn("Atlas", request)
            self.assertIn("1100m", request)
