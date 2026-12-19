"""Read the Django trial receipts without running Django or worker code."""
import csv
import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent / "historical" / "django"


def rows(name):
    with (ROOT / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class HistoricalMaintenance(unittest.TestCase):
    def test_preassignment_manifests(self):
        for name, digest in [
            ("frozen", "bdcee38dadb9537816624bc5310829202ab489937f8b1e0207dab1cfa9ec8f38"),
            ("carry-frozen", "24800ee84ee464b05b3b7f9793759a5e4d5296f99b86a65b44d0e82e322a6071"),
        ]:
            data = (ROOT / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
            for line in data.decode().splitlines():
                key, filename = line.split()
                self.assertEqual(hashlib.sha256((ROOT / filename).read_bytes()).hexdigest(), key)

    def test_different_consumers(self):
        data = read("receipts.json")
        self.assertEqual(len(data["follow"]), 5)
        for lines in data["follow"].values():
            self.assertEqual(len(lines), 1)
            self.assertIn("isn't in an application", lines[0])
        for cut in ["previous", "before", "change", "reported", "repair"]:
            checks = data["follow-valid"][cut]
            self.assertIn("coalesce value " + ("{'fallback': True}" if cut in
                          ("previous", "repair") else "None"), checks)
            saved = int(cut not in ("change", "reported"))
            observation = f"python=None database_null=[({saved},)] isnull_count={saved}"
            self.assertIn(observation, checks)
            if cut != "previous":
                self.assertIn(observation, data["pass1"][cut])
            self.assertEqual(sum(s.startswith(("FAIL: test_default ", "FAIL: test_result "))
                                 for s in checks), 2 if cut in ("previous", "before") else 0)
        for cut in ("previous", "before", "change", "reported", "repair", "narrow"):
            lines = data["comparison"][cut]
            mismatch = cut in ("repair", "narrow")
            self.assertEqual(sum(s.startswith("FAIL:") for s in lines), 2 if mismatch else 0)
            for kind, idx in [("none", 1), ("explicit", 1), ("lookup", 1), ("isnull", 2), ("object", 3)]:
                expected = [] if mismatch and kind in ("explicit", "lookup") else [idx]
                self.assertIn(f"predicate={kind} read={[idx]} write={expected}", lines)

    def test_delivered_work(self):
        labels = rows("labels.tsv")
        self.assertEqual([sum(s["role"] == r for s in labels)
                          for r in ("ordinary", "cue", "note", "prior")], [2, 2, 2, 1])
        participants = {s["id"] for s in labels if s["role"] != "prior"}
        self.assertEqual(set(read("idmap.json").values()), participants)
        for name in participants:
            result = read(f"graded/{name}/result.json")
            self.assertEqual(result["id"], name)
            self.assertIn("python=None database_null=[(1,)] isnull_count=1", result["delivery"])
            self.assertIn("FAILED (failures=1)", result["delivery"])
            self.assertIn("FAIL: test_save_specific_preparation (queries.test_side.TestPriorReport."
                          "test_save_specific_preparation)", result["delivery"])
            self.assertIn("OK", result["historical"])
            self.assertTrue(result["historical"][0].startswith("Ran 61 tests"))

    def test_matching_and_outcomes(self):
        table = rows("carry.tsv")
        self.assertEqual(len(table), 12)
        self.assertEqual(set(read("carry-map.json").values()), {r["id"] for r in table})
        self.assertEqual(set(read("idmap.json").values()), {r["from"] for r in table})
        pairs = {}
        signature = {}
        for item in table:
            worker = item["id"]
            record = read(f"kept/{worker}/record.json")
            self.assertEqual(record["id"], worker)
            self.assertEqual(record["origin"], item["from"])
            self.assertEqual(len(record["labels"]), 1)
            self.assertTrue(record["files"])
            self.assertTrue(all(name.startswith("tests/") for name in record["files"]))
            results = []
            for stage in ("delivery", "parent", "change", "narrow", "repair"):
                lines = record[stage]
                self.assertTrue(any(s.startswith("Ran 1 test ") for s in lines))
                self.assertTrue(lines[-1] == "OK" or lines[-1].startswith("FAILED (failures="))
                results.append("+" if lines[-1] == "OK" else "-")
            sig = "".join(results)
            signature.setdefault(sig, set()).add(worker)
            pairs.setdefault(item["from"], {})[item["materials"]] = sig == "++-++"
        self.assertEqual(signature, {
            "++-++": {"Logan", "Tern", "Ecru", "Elm", "Topaz"},
            "++---": {"Beryl", "Truffle", "Zinc"},
            "+-+++": {"Primrose", "Laurel", "Ochre", "Cobalt"},
        })
        self.assertEqual(sum(p["note"] for p in pairs.values()), 4)
        self.assertEqual(sum(p["source"] for p in pairs.values()), 1)
        self.assertEqual(sum(p["note"] != p["source"] for p in pairs.values()), 3)

    def test_unchanged_additions_at_the_repair_boundary(self):
        saved = (ROOT / "comparison-cuts.jsonl").read_text(encoding="utf-8")
        observations = {}
        for line in saved.splitlines():
            start, end = json.loads(line)
            name = start["worker"]
            self.assertEqual((start["cut"], end["cut"]), ("reported", "repair"))
            self.assertEqual(name, end["worker"])
            self.assertEqual(start["applied"], end["applied"])
            if not start["applied"]:
                for row in (start, end):
                    self.assertIn("patch does not apply", row["error"])
                observations[name] = "conflict"
                continue
            self.assertTrue(start["matched"] and end["matched"])
            self.assertEqual(start["results"][-1], "FAILED (failures=1)")
            if end["results"][-1] == "OK":
                observations[name] = "fixed"
                continue
            self.assertEqual(end["results"][-1], "FAILED (failures=1)")
            errors = [next(s for s in row["results"] if s.startswith("AssertionError:"))
                      for row in (start, end)]
            observations[name] = "same" if errors[0] == errors[1] else "changed"
        self.assertEqual(set(observations), {r["id"] for r in rows("carry.tsv")})
        self.assertEqual([*observations.values()].count("conflict"), 5)
        self.assertEqual([*observations.values()].count("fixed"), 4)
        self.assertEqual(observations["Truffle"], "same")
        self.assertEqual(observations["Beryl"], "changed")
        self.assertEqual(observations["Zinc"], "changed")
