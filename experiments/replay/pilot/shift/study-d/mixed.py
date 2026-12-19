"""Post hoc exposure check. Run with each of the specified Python environments."""
from pathlib import Path
import subprocess
import sys

# Exercise the production parsing route, including its Dask input.
PROBE = """
from pathlib import Path
from tempfile import TemporaryDirectory
from routing_digest.run_info import run_info
from routing_digest.manifest import load_manifest

with TemporaryDirectory() as scratch:
    manifest = Path(scratch) / "records.tsv"
    records = ["rush\\t7\\t2025-10-08T09:04:00.123456789Z", "standard\\t0\\t2025-10-08T09:03:00Z"]
    for order in [records, records[::-1]]:
        manifest.write_text("lane\\tcartons\\tscan_time\\n" + "\\n".join(order) + "\\n")
        try:
            value = run_info(load_manifest(manifest))["last_scan_ns"]
        except ValueError:
            print("rejected")
        else:
            print("accurate" if value == 1759914240123456789 else "wrong")
"""


def inspect(root, worker):
    proc = subprocess.run([sys.executable, "-B", "-c", PROBE], cwd=root / worker,
                          text=True, capture_output=True, check=True)
    first, second = proc.stdout.splitlines()
    print(sys.version.split()[0], worker, first, second, flush=True)


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        path = Path(folder)
        inspect(path.parent, path.name)
