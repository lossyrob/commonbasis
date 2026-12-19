"""Check the recorded comparisons offline. No model, Helm, Docker or live services."""
from pathlib import Path
import hashlib
import json
import runpy
import unittest


ROOT = Path(__file__).resolve().parent / "direction"
CAT = ROOT / "catalog"


def lines(path):
    return [json.loads(line) for line in (CAT / path).read_text().splitlines()]


class DirectionEvidence(unittest.TestCase):
    def test_reference_context_without_git_history(self):
        resolve = runpy.run_path(str(ROOT / "recover.py"))["resolve"]
        same_link = "../delivery/preflight.py"
        for author, expected in [("schedule", "june/Strand"), ("repair/Ridge", "ordinary/May")]:
            target = resolve("historical/operator", author + "/contribution/README.md", same_link)
            self.assertEqual(target[2], f"experiments/replay/historical/operator/{expected}/delivery/preflight.py")

        folder = "historical/cargo"
        path = "src/cargo/core/compiler/unit_dependencies.rs#L402"
        self.assertEqual(resolve(folder, "jobs/Teal/review.md", path)[3], "recreate backport")
        self.assertEqual(resolve(folder, "jobs/Elbe/review.md", path)[3], "upstream")
        copy = resolve(folder, "jobs/Teal/review.md", "src/cargo/core/resolver/features.rs#L632")
        self.assertEqual(copy[3], "same bytes in later fix")
        preview = resolve("direction/planners", "Fern/update.md", "repo/NEXT.md")
        self.assertEqual(preview[3], "recreate preview")

    def test_known_source_vs_new_link(self):
        cases = json.loads((ROOT / "comparison.json").read_text())
        original = cases["as_seen"]
        self.assertEqual((original["facts"], original["changed"]), (139, []))
        self.assertEqual(cases["earlier_view_without_study"]["needs_check"], [])
        linked = cases["linked_only"]
        self.assertEqual(linked["basis"], original["basis"] + 2)
        self.assertEqual(linked["advice"], original["advice"])
        self.assertNotEqual(cases["interpreted"]["advice"], linked["advice"])
        self.assertCountEqual(cases["if_study_withdrawn"]["needs_check"],
                              ["callerStudy", "callerReplays"])

    def test_worker_materials(self):
        external = {"first/tools/helm", "transfer/Lake/release.md"}
        skipped = set()
        for digest in sorted(CAT.glob("*.frozen")):
            for line in digest.read_text().splitlines():
                value, name = line.split("  ", 1)
                if name in external:
                    skipped.add(name)
                    continue
                self.assertEqual(hashlib.sha256((CAT / name).read_bytes()).hexdigest(), value, name)
        self.assertEqual(skipped, external)

    def test_catalog_checks_on_all_four_inputs(self):
        cases = lines("reference.jsonl") + lines("handed.jsonl")
        expected = {"earlier": 10, "intermediate": 11, "current": 11, "corrected": 12}
        self.assertCountEqual([(r["worker"], r["cut"]) for r in cases],
                              [(label, cut) for label in
                               ["first", "plain", "later/Mica", "later/Dune", "later/Peak"]
                               for cut in expected])
        for row in cases:
            cut = row["cut"]
            complete = expected[cut]
            if row["worker"] == "first" and cut in ("current", "corrected"):
                complete -= 10
            checks = row["output"].splitlines()
            self.assertEqual(sum(line.startswith("PASS ") for line in checks), complete)
            self.assertEqual(sum(line.startswith("FAIL ") for line in checks), 12 - complete)
            self.assertEqual(row["exit"], int(complete != 12))
            self.assertEqual("FAIL recovery-pg_basebackup" in checks, cut != "corrected")
            if cut == "corrected":
                self.assertEqual(row["matches"], dict(host=True, user=True, secret=True, key=True))
        earlier = lines("failed-imports.jsonl")
        self.assertEqual(len(earlier), 8)
        self.assertTrue(all("No module named 'yaml'" in row["stderr"] for row in earlier))

    def test_contacts_for_operator_update(self):
        cases = lines("routes.jsonl")
        self.assertEqual(len(cases), 12)
        def reaches(field):
            return {row["profile"] for row in cases if row[field]}
        self.assertEqual(reaches("native_backup"), {"standalone-s3"})
        self.assertEqual(reaches("native_external"), {"recovery-object_store"})
        self.assertEqual(reaches("named_backup"), {"recovery-backup"})
        self.assertEqual(reaches("streaming_source"), {"recovery-pg_basebackup"})
        self.assertEqual(reaches("recovery_source_validator"), {"recovery-object_store"})
        self.assertEqual(reaches("automatic_monitors"), {"custom-queries", "pgbouncer"})
        self.assertEqual(sum(len(r["automatic_monitors"]) for r in cases), 4)

    def test_render_and_platform_results(self):
        attempts = [(row["label"], cut, rec["exit"]) for row in lines("firstpass.jsonl")
                    for cut, rec in row["results"].items()]
        self.assertEqual(len(attempts), 36)
        self.assertEqual([x for x in attempts if x[2]], [("recovery-backup", "0.3.1", 1)])
        output = (CAT / "nativeone.txt").read_text().splitlines()
        self.assertEqual(len(output), 38)
        final = [x for x in output if x.startswith("0.5.0|")]
        self.assertEqual(sum(x.endswith("externalClusters|true/<nil>|false/<nil>") for x in final), 10)
        self.assertEqual(sum(x.endswith("true/[]interface {}|true/[]interface {}") for x in final), 2)
        self.assertEqual(sum(x.endswith("method|true/<nil>|true/string/barmanObjectStore")
                             for x in output), 3)

    def test_two_successive_readings(self):
        for author, recipient, counts in [
            ("editor", "later/Peak", (14, 5, 5)),
            ("revised", "transfer/Pine", (32, 8, 5)),
        ]:
            record = json.loads((CAT / author / "record/project.json").read_text())
            offered = json.loads((CAT / recipient / "reading.json").read_text())
            self.assertCountEqual(record["commitments"], [row["id"] for row in offered["rows"]])
            reopened = {r["id"] for r in offered["rows"] if r["stale"]}
            self.assertEqual((len(record["facts"]), len(offered["rows"]), len(reopened)), counts)
        self.assertIn("native-barman", reopened)
        self.assertNotIn("streaming-recovery", reopened)
        self.assertEqual(record["commitments"]["streaming-recovery"]["assessment"],
                         next(r["assessment"] for r in offered["rows"] if r["id"] == "streaming-recovery"))
