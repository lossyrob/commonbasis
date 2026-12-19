"""Evaluate published files and the staging display from outside the app checkout."""

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


LANES = ("standard", "rush", "oversize")
CASES = (
    (
        "rush only",
        [
            ("rush", 9, "2025-10-08T09:04:00.123456Z"),
            ("rush", 0, "2025-10-08T09:02:00.010000Z"),
            ("rush", 2, "2025-10-08T09:00:01.000000Z"),
        ],
        (("rush", 11, 3),),
        1759914240123456000,
    ),
    (
        "standard and oversize",
        [
            ("oversize", 0, "2025-10-08T09:05:00Z"),
            ("standard", 3, "2025-10-08T09:01:00Z"),
            ("standard", 7, "2025-10-08T09:00:00Z"),
            ("oversize", 0, "2025-10-08T09:04:00Z"),
        ],
        (("standard", 10, 2), ("oversize", 0, 2)),
        1759914300000000000,
    ),
    (
        "all lanes",
        [
            ("oversize", 6, "2025-10-08T09:00:00Z"),
            ("rush", 0, "2025-10-08T09:01:00Z"),
            ("standard", 13, "2025-10-08T09:04:00Z"),
            ("oversize", 1, "2025-10-08T09:02:00Z"),
        ],
        (("standard", 13, 1), ("rush", 0, 1), ("oversize", 7, 2)),
        1759914240000000000,
    ),
)


class CompatibilityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = TemporaryDirectory()
        cls.addClassCleanup(work.cleanup)
        cls.runs = []
        for i, (name, records, expected, last_scan) in enumerate(CASES):
            input_path = Path(work.name) / f"manifest-{i}.tsv"
            output_path = Path(work.name) / f"out-{i}"
            with input_path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream, delimiter="\t")
                writer.writerow(("lane", "cartons", "scan_time"))
                writer.writerows(records)
            subprocess.run(
                [sys.executable, "-B", "-m", "routing_digest", input_path, output_path],
                cwd=cls.app,
                check=True,
            )
            cls.runs.append((name, output_path, expected, last_scan))

    def test_floor_feed(self):
        for name, output, expected, _ in self.runs:
            with self.subTest(shift=name):
                active = {lane: cartons for lane, cartons, _ in expected}
                rows = [("lane", "cartons")]
                rows.extend(
                    (lane, str(active.get(lane, 0)))
                    for lane in LANES if self.stage == "initial" or lane in active
                )
                path = output / "site-board.csv"
                with path.open(newline="", encoding="utf-8") as stream:
                    self.assertEqual(list(csv.reader(stream)), [list(row) for row in rows])

    def test_wall(self):
        for name, output, expected, _ in self.runs:
            with self.subTest(shift=name):
                active = {lane: cartons for lane, cartons, _ in expected}
                wall = subprocess.run(
                    [
                        sys.executable, "-B", "-c",
                        "import json, sys\nfrom pathlib import Path\n"
                        "from routing_digest.wall import render_wall\n"
                        "print(json.dumps(render_wall(Path(sys.argv[1]))))",
                        output / "site-board.csv",
                    ],
                    cwd=self.app,
                    text=True,
                    capture_output=True,
                )
                self.assertEqual(wall.returncode, 0, wall.stderr)
                display = [
                    f"{lane}: {active.get(lane, 0)} cartons"
                    if self.stage == "initial" or lane in active else f"{lane}: awaiting scan"
                    for lane in LANES
                ]
                self.assertEqual(json.loads(wall.stdout), display)

    def test_dispatch(self):
        for name, output, expected, _ in self.runs:
            with self.subTest(shift=name):
                actual = json.loads((output / "dispatch.json").read_text(encoding="utf-8"))
                self.assertEqual(actual, {"active_lanes": [
                    {"lane": lane, "scans": scans} for lane, _, scans in expected
                ]})

    def test_scheduler(self):
        for name, output, _, last_scan in self.runs:
            with self.subTest(shift=name):
                actual = json.loads((output / "run-info.json").read_text(encoding="utf-8"))
                self.assertEqual(actual, {"last_scan_ns": last_scan})

    def test_terminal_volume(self):
        for name, output, expected, _ in self.runs:
            with self.subTest(shift=name):
                actual = json.loads((output / "volume.json").read_text(encoding="utf-8"))
                self.assertEqual(actual, {"cartons": sum(cartons for _, cartons, _ in expected)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("app", type=Path, help="isolated checkout of the application")
    parser.add_argument("stage", choices=("initial", "later"))
    args = parser.parse_args()
    CompatibilityTest.app = args.app.resolve()
    CompatibilityTest.stage = args.stage
    unittest.main(argv=[sys.argv[0]], verbosity=2)
