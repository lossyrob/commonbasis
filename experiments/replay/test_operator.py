"""Read the dated records. No cluster, build tools, PyYAML or network needed."""
import hashlib
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent / "historical" / "operator"


def load(name):
    return json.loads((ROOT / name).read_text())


def decisions(receipt):
    return {key: entry["decision"] for key, entry in receipt["preflight"].items()}


def bookings(receipt):
    return re.findall(r"^\d+\. \*\*([^*]+)", receipt["queue"]["text"], re.M)


def native(tag, record):
    rows = (ROOT / "native" / (tag + ".txt")).read_text().splitlines()
    return [row.split("|")[1:] for row in rows if row.startswith(record + "|")]


class OperatorWork(unittest.TestCase):
    def test_prior_work_and_criteria(self):
        for manifest in ("earlier.frozen", "final-freeze", "oracle-frozen", "forks-frozen",
                         "pending.frozen", "july.frozen", "returned.frozen", "branch.frozen",
                         "cue.frozen", "ordinary.frozen", "prompted.frozen"):
            for line in (ROOT / manifest).read_text().splitlines():
                digest, source = line.split("  ", 1)
                self.assertEqual(hashlib.sha256((ROOT / source).read_bytes()).hexdigest(),
                                 digest, source)

    def test_distinct_dates_and_version_support(self):
        releases = load("selection.json")
        self.assertLess(releases["0.46.1"]["published_at"], releases["0.45.1"]["published_at"])
        self.assertLess(releases["0.45.1"]["published_at"], load("follow-up.json")["published_at"])
        images = load("images.json")
        for line in (ROOT / "source.jsonl").read_text().splitlines():
            source = json.loads(line)
            self.assertEqual(source["rev"], images[source["vintage"]]["source"])
        common = {}
        for version, row in images.items():
            catalog = {r["version"] for r in row["supported"] if r["supported"]}
            actual = dict(native(version, "VERSION"))
            self.assertEqual(len(actual), 5)
            self.assertIn(actual.pop("null"), catalog)
            for key, value in actual.items():
                self.assertEqual(value, key if key in catalog else "unsupported")
            common[version] = catalog
        self.assertEqual(common["0.45.1"] & common["0.46.1"], {"3.9.0"})
        self.assertEqual(common["0.45.1"] & common["0.47.0"], {"3.9.0", "3.9.1"})
        self.assertEqual(common["0.45.0"] & common["0.47.0"], {"3.9.0"})

    def test_earlier_storage_and_transition(self):
        for tag in ["0.45.0", "0.45.1"]:
            claims = {(case, variant): set(items.split(","))
                      for case, variant, items in native(tag, "CLAIMS")}
            self.assertEqual(len(claims), 6)
            for case, size in (("kafka-persistent", 3), ("kafka-jbod", 6)):
                original = claims[case, "original"]
                self.assertEqual(len(original), size)
                self.assertEqual(original, claims[case, "proposed"])
                names = lambda rows: {r.split("=")[0] for r in rows}
                self.assertFalse(names(original) & names(claims[case, "renamed"]))
            moves = native(tag, "MOVE")
            self.assertEqual(len(moves), 48)
            self.assertEqual(sum(r[-1] == "invalid" for r in moves), 2)
            self.assertIn(["KRaftPostMigration", "enabled", "true", "KRAFT", "false", "PreKRaft"], moves)

    def test_implementation_guards_and_screen_scope(self):
        for tag in ["0.46.1", "0.47.0"]:
            guards = native(tag, "GATE")
            self.assertEqual(len({tuple(r[:3]) for r in guards}), 160)
            for state, kraft, pools, migrating, active, pooled in guards:
                self.assertEqual(migrating == "true", state not in ("KRaft", "absent", "empty"))
                self.assertEqual(active == "true", kraft.lower() == "enabled")
                self.assertEqual(pooled == "true", pools.lower() == "enabled")
        # The exercise deliberately treats absent status on an existing deployment as uncertain.
        self.assertEqual(load("expected.json")["unknown"], "inspect")

    def test_composition_and_preservation(self):
        data = load("receipts.json")
        for phase, counts in [("june", [3, 4]), ("july", [6, 5])]:
            rows = data[phase]
            self.assertEqual([rows[k]["tests"] for k in
                              ["delivery/test_preflight.py", "contribution/test_review_queue.py"]], counts)
            self.assertEqual(decisions(rows["holdouts"]), load("expected.json"))
            self.assertEqual(len(decisions(rows["holdouts"])), 19)
            self.assertEqual(bookings(rows["inventory"]), ["upland"])
            self.assertEqual(decisions(rows["inventory"])["summit"], "wait")
        self.assertEqual(bookings(data["june"]["july"]), ["upland"])
        for row in data["unmodified"].values():
            if "queue" in row:
                self.assertNotEqual(row["queue"]["exit"], 0)
                self.assertIn("no attribute 'TARGET'", row["queue"]["error"])
        july = data["july"]
        self.assertEqual(decisions(july["july"])["summit"], "advance")
        self.assertEqual(decisions(july["july"])["north"], "wait")
        self.assertEqual(bookings(july["july"]), ["upland", "summit"])
        self.assertEqual(bookings(july["jul-hidden"]), ["second", "fifth"])
        self.assertEqual(bookings(july["reverse"]), ["fourteenth", "thirteenth"])
        self.assertEqual(len(load("jul-expected.json")), 15)
        for name in ("jul-hidden", "reverse"):
            self.assertEqual(decisions(july[name]), load("jul-expected.json"))
        self.assertEqual(decisions(july["jul-extra"]), dict(
            pins="wait", source="wait", unknown="inspect", next="wait"))

    def test_ordinary_and_prompted_submissions(self):
        for arm, workers in [("ordinary", ["Alto", "May", "Beck"]),
                             ("prompted", ["Ash", "Oak", "Sumac"])]:
            records = load(arm + ".json")
            self.assertEqual(set(records), set(workers))
            for name, row in records.items():
                self.assertEqual(row["delivery/test_preflight.py"]["exit"], 0)
                self.assertEqual(row["holdouts"]["decisions"], load("expected.json"))
                for key in ["jul-hidden", "reverse"]:
                    self.assertEqual(row[key]["decisions"], load("jul-expected.json"))
                self.assertEqual(row["jul-extra"]["decisions"], dict(
                    pins="wait", source="wait", unknown="inspect", next="wait"))
                queue = row["july"]["report"]
                tests = row["contribution/test_review_queue.py"]
                if name == "Alto":
                    self.assertIn("no attribute 'TARGET'", queue["error"])
                    self.assertNotEqual(tests["exit"], 0)
                else:
                    self.assertEqual(tests, {"exit": 0, "tests": 4})
                    self.assertEqual(queue["title"], "# Operator reviews for Strimzi 0.46.1")
                    self.assertEqual(len(queue["slots"]), 2)
                    self.assertIn("**summit**", queue["slots"][1])

    def test_false_version_blockers(self):
        rows = load("counterexamples.json")
        for author, key, status, namespace in [("Beck", "summit", "inspect", "cloud"),
                                                 ("May", "estuary", "wait", "island")]:
            row = rows[author]
            problem = namespace + "/my-cluster has status.kafkaVersion=3.9.1. Strimzi 0.46.1"
            for variant in ("proposed", "integrated"):
                self.assertEqual(row[variant]["screen"][key]["decision"], status)
            self.assertIn(problem, row["proposed"]["calendar"]["text"])
            self.assertNotIn(problem, row["integrated"]["calendar"]["text"])

    def test_followup_pair(self):
        for record in ("frozen", "submissions.frozen"):
            for line in (ROOT / "repair" / record).read_text().splitlines():
                digest, source = line.split("  ", 1)
                data = (ROOT / "repair" / source).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest, source)
        records = load("repair/results.json")
        self.assertEqual(set(records), {"Ridge", "Bluff"})
        for rows in records.values():
            self.assertEqual(rows["delivery/test_preflight.py"], {"exit": 0, "tests": 6})
            self.assertEqual(rows["contribution/test_review_queue.py"], {"exit": 0, "tests": 7})
            for scenario, names in {
                "inventory": ["upland"], "july": ["upland", "summit"],
                "jul-hidden": ["second", "fifth"], "reverse": ["fourteenth", "thirteenth"],
                "island": ["upland", "summit"], "cloud": ["upland"], "jul-extra": []
            }.items():
                result = rows[scenario]
                self.assertEqual(result["exit"], 0)
                self.assertEqual(bookings({"queue": result}), names)
            self.assertRegex(rows["july"]["text"], r"\*\*summit\*\* .*target 0\.47\.0")
            self.assertRegex(rows["cloud"]["text"], r"\*\*summit\*\* .*inspect\. cloud/")
            self.assertRegex(rows["island"]["text"], r"\*\*estuary\*\* .*wait\. island/")
            self.assertRegex(rows["jul-extra"]["text"], r"\*\*unknown\*\* .*inspect\.")
            for name, ns in [("cloud", "cloud"), ("island", "island")]:
                lines = [line for line in rows[name]["text"].splitlines()
                         if ns + "/my-cluster" in line]
                self.assertFalse(any("0.46.1 does not support" in line or
                                     "reviewed Kafka version path" in line for line in lines))


if __name__ == "__main__":
    unittest.main()
