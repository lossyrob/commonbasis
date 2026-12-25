"""Check decisions against archived observations without executing agent code."""
import json
from pathlib import Path
import unittest


def read(name):
    return json.loads((Path(__file__).parent / "bracken" / (name + ".json")).read_bytes())


class BrackenTests(unittest.TestCase):
    def test_routes(self):
        shifts = read("tuesday")["shifts"]
        self.assertEqual({k: sorted(x["mail"]) for k, x in shifts.items()},
                         {"frost": ["jo.md"], "briar": ["jo.md"], "dew": ["jo.md", "pia.md"]})
        owners = read("wednesday")["owners"]
        self.assertEqual({k: v["sender"] for k, v in owners.items()},
                         {"basalt": None, "ash": "frost", "birch": "dew", "yew": "briar"})
        for owner in owners.values():
            self.assertEqual((owner["booklet"], owner["installer"]), ("keep", "hold"))

    def test_outcomes(self):
        rows = read("results")
        cases = {"clean": [3, 0, 0], "example": [52, 6, 2], "warning": [1, 2, 0],
                 "one-error": [0, 0, 1], "mixed": [1, 1, 1], "malformed": None}
        keys = {(job, name) for job in ["rook", "grove", "spur"] for name in cases}
        self.assertEqual(len(rows), 10)
        for version in ["initial", *read("wednesday")["owners"]]:
            self.assertEqual(rows[version], rows[version + "-demo"])
            self.assertEqual(len(rows[version]), len(keys))
            self.assertEqual({(r["job"], r["batch"]) for r in rows[version]}, keys)
            for row in rows[version]:
                totals = cases[row["batch"]]
                job = row["job"]
                if totals is None:
                    self.assertNotEqual(row["status"], 0)
                    self.assertEqual(row["sent"], [])
                    continue
                self.assertEqual(row["status"], 0)
                self.assertEqual(row["summary"], [f"clean {totals[0]}", f"warning {totals[1]}",
                                                   f"error {totals[2]}"])
                withheld = job == "rook" and version != "initial" and totals[2] > 0
                self.assertEqual(row["sent"], [] if withheld else [f"SENT {job} batch.json"])
