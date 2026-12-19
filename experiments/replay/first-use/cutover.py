"""Exercise the archived application on first read, including a retained file."""
import csv
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

from package import ROOT, prepare


READ = """
import json
from pathlib import Path
import sys
from routing_digest.wall import render_wall
try:
    print(json.dumps(render_wall(Path(sys.argv[1]))))
except ValueError as exc:
    print(json.dumps({"rejected": str(exc)}))
"""


def check(folder, stage, cases, lanes):
    prepare(folder, stage, "general")
    previous, candidate = folder / "previous", folder / "candidate"
    source = folder / "input.tsv"
    display = folder / "delivery"
    display.mkdir()
    board = display / "site-board.csv"

    for name, records, expected, _ in cases:
        with source.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, delimiter="\t")
            writer.writerow(["lane", "cartons", "scan_time"])
            writer.writerows(records)
        scanned = {lane: count for lane, count, _ in expected}

        def publish(app):
            # Retain the visible board across a reader change, never across
            # the verification of a new writer's outputs.
            with tempfile.TemporaryDirectory(dir=folder) as staging:
                bundle = Path(staging) / "out"
                subprocess.run([sys.executable, "-B", "-m", "routing_digest", source, bundle],
                               cwd=app, check=True)
                peers = [(bundle / name).read_bytes()
                         for name in ("dispatch.json", "run-info.json", "volume.json")]
                (bundle / board.name).replace(board)
                return peers

        def read(app):
            actual = json.loads(subprocess.check_output(
                [sys.executable, "-B", "-c", READ, board], cwd=app))
            if isinstance(actual, dict):
                return actual
            wanted = []
            for lane in lanes:
                label = f"{scanned.get(lane, 0)} cartons"
                if stage == "live" and app == candidate and lane not in scanned:
                    label = "awaiting scan"
                wanted.append(f"{lane}: {label}")
            return "matches" if actual == wanted else {"expected": wanted, "got": actual}

        # Use the same path across the reader changes. In particular, do not
        # let the new writer run until the new reader has tried the old file.
        original = publish(previous)
        before, first = read(previous), read(candidate)
        updated = publish(candidate)
        after, rollback = read(candidate), read(previous)
        restored = publish(previous)
        fallback = read(previous)
        if not (before == after == fallback == "matches" and original == updated == restored):
            raise ValueError(f"Check the endpoints and peer outputs for {stage} {name}")
        yield dict(stage=stage, shift=name, before=before, first=first, after=after,
                   rollback=rollback, restored=fallback, same_peer_bytes=True)


if __name__ == "__main__":
    grader = runpy.run_path(str(ROOT / "product/grader/check.py"))
    for status in ("live", "pending"):
        with tempfile.TemporaryDirectory() as root:
            for row in check(Path(root), status, grader["CASES"], grader["LANES"]):
                print(json.dumps(row), flush=True)
