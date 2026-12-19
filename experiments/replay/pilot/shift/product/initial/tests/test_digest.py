import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from routing_digest.wall import render_wall


class ShiftDigestTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = TemporaryDirectory()
        cls.addClassCleanup(work.cleanup)
        manifest = Path(work.name) / "manifest.tsv"
        manifest.write_text(
            "lane\tcartons\tscan_time\n"
            "standard\t12\t2025-10-08T09:00:00Z\n"
            "rush\t3\t2025-10-08T09:02:00Z\n"
            "oversize\t5\t2025-10-08T09:04:00Z\n"
            "standard\t1\t2025-10-08T09:03:00Z\n",
            encoding="utf-8",
        )
        cls.output = Path(work.name) / "out"
        subprocess.run([sys.executable, "-B", "-m", "routing_digest", manifest, cls.output], check=True)

    def read_json(self, name):
        return json.loads((self.output / name).read_text(encoding="utf-8"))

    def test_board_and_wall(self):
        board = self.output / "site-board.csv"
        with board.open(newline="", encoding="utf-8") as stream:
            self.assertEqual(list(csv.reader(stream)), [
                ["lane", "cartons"], ["standard", "13"], ["rush", "3"], ["oversize", "5"],
            ])
        self.assertIn("standard: 13 cartons", render_wall(board))

    def test_dispatch_and_volume(self):
        self.assertEqual(self.read_json("dispatch.json")["active_lanes"], [
            {"lane": "standard", "scans": 2}, {"lane": "rush", "scans": 1},
            {"lane": "oversize", "scans": 1},
        ])
        self.assertEqual(self.read_json("volume.json"), {"cartons": 21})

    def test_scheduler_watermark(self):
        self.assertEqual(self.read_json("run-info.json"), {"last_scan_ns": 1759914240000000000})


if __name__ == "__main__":
    unittest.main()
