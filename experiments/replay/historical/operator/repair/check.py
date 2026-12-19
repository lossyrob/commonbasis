"""Replay the two proposed calendar repairs using May's actual screen and both workers' counterexamples."""
from pathlib import Path
import json
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from report import ROOT, invoke, prepare, read


def run(source):
    result = {}
    for worker in ("Ridge", "Bluff"):
        row = result[worker] = {}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            prepare(root, "ordinary/May", "repair/" + worker, source)
            (root / "proposals").mkdir()
            for orig, dest in [("ordinary/May/review.md", "review.md"),
                               ("change.md", "issue.md"), ("junetask.md", "june.md"),
                               ("schedule.md", "proposals/schedule.md"),
                               ("resume.md", "proposals/resume.md"),
                               ("repair/assignment.md", "assignment.md")]:
                shutil.copyfile(ROOT / orig, root / dest)
            shutil.copytree(ROOT / "resume/contribution", root / "proposals/retry")
            if worker == "Bluff":
                shutil.copyfile(HERE / worker / "project-view.json", root / "project-view.json")
            newer = read("july/Isle/july.json")
            cr = newer["operators"][0]["resources"][1]
            cr["status"]["kafkaVersion"] = cr["spec"]["kafka"]["version"] = "3.9.1"
            (root / "island.json").write_text(json.dumps(newer, indent=2) + "\n")
            other = read("july/Isle/july.json")
            del other["operators"][2]["resources"][0]["status"]["kafkaMetadataState"]
            (root / "cloud.json").write_text(json.dumps(other, indent=2) + "\n")
            for suite in ("delivery/test_preflight.py", "contribution/test_review_queue.py"):
                row[suite] = invoke(root, suite)
            for name in ("inventory", "july", "jul-hidden", "reverse", "island", "cloud", "jul-extra"):
                row[name] = invoke(root, "contribution/review_queue.py", name + ".json")
    return result


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1]) if len(sys.argv) > 1 else None), indent=2))
