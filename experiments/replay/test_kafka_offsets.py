"""Audit frozen inputs and the saved broker transcript without Kafka or a model."""
import collections
import hashlib
import json
from pathlib import Path
import unittest

from kafka.offsets import render


HERE = Path(render.__file__).parent


class OffsetStudy(unittest.TestCase):
    def test_frozen_inputs(self):
        # Prefixes posted on #40 before the six readers. Normalize checkout line endings.
        for name, prefix in [("investigations", "71005c855b97"), ("handoffs", "849e6548aa0e"),
                             ("study", "dc06a14e8acc")]:
            text = (HERE / (name + ".json")).read_text(encoding="utf-8")
            self.assertEqual(hashlib.sha256(text.encode()).hexdigest()[:12], prefix)

    def test_same_material(self):
        def bullets(view):
            return sorted(s for s in render.render(view).splitlines() if s.startswith("- "))

        guide = bullets("guide")
        self.assertEqual(len(set(guide)), 12)
        self.assertEqual(guide, bullets("account"))
        readers = json.loads((HERE / "readers.json").read_text(encoding="utf-8"))
        self.assertEqual(collections.Counter(row["arm"] for row in readers),
                         {"source": 2, "guide": 2, "account": 2})
        scores = (HERE / "scores.md").read_text(encoding="utf-8")
        self.assertEqual(len({row["id"] for row in readers}), 6)
        for row in readers:
            self.assertEqual(scores.count("| " + row["id"] + " |"), 2)
            text = "" if row["arm"] == "source" else render.render(row["arm"])
            self.assertEqual(len(text.encode()), row["brief_bytes"])
            for stage, limit in (("first", 200), ("second", 150)):
                self.assertTrue(0 < len(row[stage].split()) <= limit)

    def test_saved_broker_runs(self):
        # Check observed states, including the untouched partition, not just pass labels.
        actual = (HERE / "broker.txt").read_text(encoding="utf-8").splitlines()[1:]
        expected = []
        for variant in ("stock", "A", "B", "C"):
            for job in ("explicit", "both"):
                steps = ["--dry-run", "--execute"]
                if job == "both":
                    steps.insert(0, "implicit")
                for step in steps:
                    prefix = f"{variant} {job} {step} "
                    if variant == "A":
                        expected.append(prefix + "1 null 80 30 false DETECTED")
                        break
                    if variant == "C" and step == "implicit":
                        expected.append(prefix + "2 50 50 30 true DETECTED")
                        break
                    state = "50 50" if step == "--execute" else "null 80"
                    expected.append(prefix + f"2 {state} 30 true OK")
        self.assertEqual(actual, expected)
