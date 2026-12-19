"""Build two archived versions from the ordinary shift submissions."""
import argparse
import csv
import json
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = Path("experiments/replay/pilot/shift")
QUESTIONS = {
    "general": "Which existing obligations need evidence before releasing this change?",
    "first": "What will the next consumer actually see on first use?",
}


def prepare(folder, stage, question):
    with (ROOT / "submissions.jsonl").open(encoding="utf-8") as stream:
        archive = {r["id"]: r for r in map(json.loads, stream)}
    ignore = shutil.ignore_patterns("__pycache__", ".pytest_cache")
    previous, candidate = folder / "previous", folder / "candidate"

    def apply(path, key):
        row = archive[key]
        for name, contents in row["writes"].items():
            if name not in {"routing_digest/board.py", "routing_digest/run_info.py",
                            "tests/test_digest.py", "requirements.txt"}:
                raise ValueError(name)
            (path / name).write_text(contents, encoding="utf-8")
        (path / "handoff.md").write_text(row["handoff"], encoding="utf-8")

    shutil.copytree(ROOT / "product/initial", previous, ignore=ignore)
    apply(previous, "Cypress")
    (previous / "deployment.md").write_text(
        "At the original handoff RT-18, RT-23 and RT-27 applied to staging.\n", encoding="utf-8")
    shutil.copytree(previous, candidate)
    (candidate / "handoff.md").rename(candidate / "first-delivery.md")
    if stage == "live":
        shutil.copytree(ROOT / "product/later/files", candidate, dirs_exist_ok=True, ignore=ignore)
        status = "Staging has taken the controller rollout. See tickets/RT-39-controller-rollout.md."
        apply(candidate, "Opal")
    elif stage == "pending":
        incoming = candidate / "incoming"
        incoming.mkdir()
        shutil.copyfile(ROOT / "product/later/files/routing_digest/wall.py", incoming / "wall.py")
        shutil.copyfile(ROOT / "study-d/pending.md", incoming / "RT-39.md")
        status = "The incoming controller proposal is in review. Staging still runs the installed reader. See incoming/RT-39.md."
        apply(candidate, "Cedar")
    else:
        raise ValueError(stage)
    (candidate / "deployment.md").write_text(status + "\n", encoding="utf-8")
    task = (HERE / "task.txt").read_text(encoding="utf-8")
    (folder / "TASK.md").write_text(task.format(question=QUESTIONS[question]), encoding="utf-8")


def handoff(folder, station):
    """Replay the two dated deliveries up to the owner's decision, offline."""
    prepare(folder, "live", "general")
    notes = HERE / "window"
    tracker = folder / "tracker"
    scheduler = folder / "scheduler"
    for dest in (tracker, scheduler, folder / "operations"):
        dest.mkdir()
    shutil.copyfile(HERE / "plans/07.txt", folder / "plan.md")
    shutil.copyfile(notes / "runbook.md", folder / "runbook.md")
    cases = runpy.run_path(str(ROOT / "product/grader/check.py"))["CASES"]
    for job, index in [(210, 1), (211, 0)]:
        with (scheduler / f"{job}.tsv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, delimiter="\t")
            writer.writerow(("lane", "cartons", "scan_time"))
            writer.writerows(cases[index][1])
    subprocess.run([sys.executable, "-B", "-m", "routing_digest", scheduler / "210.tsv",
                    folder / "N3"], cwd=folder / "previous", check=True)
    (scheduler / "job.log").write_text(
        "7 January 15:50  G210  previous   210.tsv  N3  bundle committed   last success\n"
        "8 January 09:10  G211  candidate  211.tsv  N3  scheduled\n", encoding="utf-8")
    if station == "scheduler":
        shutil.copyfile(notes / "SCH-51.md", tracker / "SCH-51.md")
        task = "SCH-51.md"
    else:
        shutil.copyfile(notes / "scheduler-reply.txt", tracker / "SCH-51.md")
        shutil.copyfile(notes / f"station-{station}.txt", folder / "operations/station.txt")
        shutil.copyfile(notes / "OPS-52.md", tracker / "OPS-52.md")
        task = "OPS-52.md"
    shutil.copyfile(notes / task, folder / "TASK.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new output directory")
    parser.add_argument("case", choices=["live", "pending", "scheduler", "open", "confirmed"])
    parser.add_argument("--question", choices=list(QUESTIONS), default="general")
    args = parser.parse_args()
    root = args.directory.resolve()
    root.mkdir()
    launcher = root / "py"
    launcher.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -B "$@"\n', encoding="utf-8")
    launcher.chmod(0o755)
    if args.case in ("live", "pending"):
        prepare(root, args.case, args.question)
    else:
        handoff(root, args.case)
