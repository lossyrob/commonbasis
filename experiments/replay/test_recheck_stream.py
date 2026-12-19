"""Verify the historical observations without executing the upstream project."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parent / "historical" / "django" / "stream"


def load(filename):
    return json.loads((ROOT / filename).read_text())


class HistoricalDispatch(unittest.TestCase):
    def test_chronology(self):
        for manifest in ("frozen", "choices"):
            for line in (ROOT / manifest).read_text().splitlines():
                digest, name = line.split("  ", 1)
                self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), digest)
        previous = ROOT.parent / "jobs/Juniper/delivery.md"
        self.assertEqual(previous.read_bytes(), (ROOT / "originbox/delivery.md").read_bytes())
        with (ROOT / "events.tsv").open() as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        self.assertEqual(len(set(row["revision"] for row in rows)), 326)
        self.assertEqual(rows[1]["utc"], rows[2]["utc"])
        self.assertEqual(rows[1]["prior"], rows[2]["prior"])
        self.assertNotEqual(rows[1]["other"], rows[2]["other"])
        self.assertNotEqual(rows[-2]["prior"], rows[-1]["prior"])
        self.assertNotEqual(rows[-2]["other"], rows[-1]["other"])
        observations = load("observations.json")
        prior = [observations["prior"][r["prior"]]["observations"] for r in (rows[0], rows[1], rows[-1])]
        self.assertEqual([s["integer_abs_update"] for s in prior], [30, 3, 30])
        self.assertEqual([s["date_difference_summary"]["result"] for s in prior], [True, False, False])
        last = observations["other"][rows[-1]["other"]]["observations"]
        self.assertEqual(last, {"database_null": True, "read": [1], "wrote": []})
        pulls = list(map(json.loads, (ROOT / "pulls.jsonl").read_text().splitlines()))
        self.assertEqual([r["number"] for r in pulls], [19073, 19073, 19503])
        self.assertEqual([r["commit"] for r in pulls],
                         [rows[n]["revision"] for n in [1, 2, -1]])
        review = list(map(json.loads, (ROOT / "proposal.jsonl").read_text().splitlines()))
        self.assertEqual(len(review), 3)
        self.assertEqual(load("pr.json")["head"], review[-1]["pending"])
        for submission, row in zip(review, rows):
            self.assertNotEqual(submission["pending"], row["revision"])
            self.assertEqual(submission["merged"], row["revision"])
            self.assertEqual(submission["different"], [".github/workflows/labels.yml", "docs/ref/settings.txt"])
            for kind in ("prior", "other"):
                self.assertEqual(submission[kind]["exit"], 0)
                self.assertEqual(submission[kind]["observations"], observations[kind][row[kind]]["observations"])

    def test_measured_dispatch(self):
        summary = json.loads(subprocess.check_output([sys.executable, "-B", str(ROOT / "reduce.py")]))
        self.assertEqual(summary, load("measured.json"))
        self.assertEqual(summary["prior"]["moves"], [324])
        self.assertEqual(summary["other"]["moves"], [1, 324])
        schedules = summary["other"]["schedules"]
        self.assertEqual({k: v["runs"] for k, v in schedules.items()},
                         {"every": 324, "named": 12, "including_tests": 21, "weekly": 20})
        self.assertEqual(schedules["named"]["delay_commits_seconds"], {"1": [0, 0], "324": [0, 0]})
        self.assertEqual(schedules["weekly"]["delay_commits_seconds"]["1"], [12, 292193])

    def test_observations_across_review_boundaries(self):
        first = list(map(json.loads, (ROOT / "proposal.jsonl").read_text().splitlines()))
        second = list(map(json.loads, (ROOT / "repair-check.jsonl").read_text().splitlines()))
        self.assertEqual(len(second), 2)
        repair = load("repair-pr.json")
        self.assertEqual(repair["commits"], 1)
        self.assertEqual(repair["head"], second[-1]["pending"])
        self.assertEqual(repair["merge_commit_sha"], second[-1]["merged"])
        for row in second:
            self.assertEqual(row["different"], [])
            self.assertEqual((row["prior"]["exit"], row["other"]["exit"]), (0, 0))

        def count(before, after):
            left, right = (x["prior"]["observations"] for x in (before, after))
            self.assertEqual(left.keys(), right.keys())
            self.assertEqual(len(left), 5)
            return sum(value != right[k] for k, value in left.items())

        self.assertEqual(count(first[0], first[-1]), 5)
        self.assertEqual(count(first[1], first[-1]), 0)
        self.assertEqual(count(second[0], second[-1]), 3)
        self.assertEqual(second[0]["other"]["observations"], first[-1]["other"]["observations"])
        self.assertEqual(second[-1]["other"]["observations"],
                         {"database_null": True, "read": [1], "wrote": []})
