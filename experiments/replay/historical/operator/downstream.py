"""Check independent submissions against the original pending consumer, unedited."""
import json
import re
import sys
from pathlib import Path
import tempfile

from report import ROOT, prepare, invoke


def run(directory, sources=None):
    records = {}
    for folder in sorted((ROOT / directory).iterdir()):
        if not (folder / "delivery").is_dir():
            continue
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            prepare(root, folder, "schedule", sources)
            row = records[folder.name] = {}
            for suite in ("delivery/test_preflight.py", "contribution/test_review_queue.py"):
                raw = invoke(root, suite)
                row[suite] = raw
            for name in ("inventory", "july", "holdouts", "jul-hidden", "reverse", "jul-extra"):
                preflight = invoke(root, "delivery/preflight.py", name+".json")
                decision = row[name] = {}
                if "exit" in preflight:
                    decision["failure"] = preflight
                else:
                    decision["decisions"] = {k: r["decision"] for k, r in preflight.items()}
                if name == "holdouts":
                    continue
                queue = invoke(root, "contribution/review_queue.py", name+".json")
                if queue["exit"] == 0:
                    lines = queue.pop("text").splitlines()
                    queue["title"] = lines[0]
                    queue["slots"] = [line for line in lines if re.match(r"^\d+\. ", line)]
                    if name == "july":
                        queue["follow_up"] = lines[lines.index("## Follow-up engineer")+1:]
                decision["report"] = queue
    return records


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) == 3 else None), indent=2))
