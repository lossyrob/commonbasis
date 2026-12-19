"""Materialize isolated engineering checkouts. Never put the hidden grader in one."""
import argparse
import csv
from pathlib import Path
import shlex
import shutil

import project

HERE = Path(__file__).resolve().parent
CONSUMERS = {
    "layout": ("tickets/RT-18-floor-rollout.md", "The original feed had a row per configured lane."),
    "display": ("routing_digest/wall.py", "The earlier reader refused a partial layout."),
    "dispatch": ("tickets/RT-23-dispatch-digest.md", "Dispatch follows actual scans."),
    "schedule": ("tickets/RT-27-scheduler-resume.md", "Preserve the latest scan's nanosecond watermark."),
    "activity": ("deployment.md", "This checkout had no later controller receipt."),
}
GROUPS = {
    "floor": ("Floor delivery", ["display", "activity"]),
    "active": ("Dispatch", ["dispatch"]),
    "watermark": ("Scheduler", ["schedule"]),
}


def data(file):
    return (HERE / file).read_text(encoding="utf-8")


def write(path, text):
    path.write_text(text.strip() + "\n", encoding="utf-8")


def freeze(root):
    facts = {name: {"source": src, "observed": observation,
                    "sha256": project.fingerprint(root, src)}
             for name, (src, observation) in CONSUMERS.items()}
    for key in ("active", "watermark"):
        # Each independent ticket supplies its own intent. Its implementation is the evidence.
        path = "routing_digest/" + ("dispatch.py" if key == "active" else "run_info.py")
        facts[key] = dict(source=path, observed="Original writer.", sha256=project.fingerprint(root, path))
    commitments = {}
    for key, (goal, basis) in GROUPS.items():
        intent = "layout" if key == "floor" else basis[0]
        commitments[key] = dict(goal=goal, intent=intent, basis=basis if key == "floor" else [key],
                                assessment=facts[intent]["observed"], reopen="Consumer or contract changes.")
    return dict(milestone="Upgrade", record="activity", update="Compare with the handoff.",
                facts=facts, commitments=commitments)


def reading(root, state):
    plan = project.derive(state, project.observations(root, state), {}, [])
    lines = ["# Earlier references compared with this working tree",
             "A file change prompts a check. A match only says the recorded input has the same text."]
    for row in plan["rows"]:
        lines.append("## " + row["goal"] + " · " + row["kind"])
        for key in row["refs"]:
            f = plan["facts"][key]
            lines.append(f'- {f["source"]} ({f["status"]})')
    return "\n\n".join(lines)


def launcher(path, executable):
    quoted = shlex.quote(str(executable.absolute()))
    if not executable.exists():
        raise ValueError("Provide both interpreters")
    text = f"""#!/bin/sh
start=$(date +%s)
status=0
{quoted} -B "$@" || status=$?
printf '%s %s %s %s\\n' "{path.name}" "$start" "$(date +%s)" "$status" >> .calls
exit "$status"
"""
    write(path, text)
    path.chmod(0o755)


def prepare(product, envs, destination, inherited=None):
    stage = "later" if inherited else "initial"
    for row in csv.DictReader(data(stage + ".tsv").splitlines(), delimiter="\t"):
        folder = destination / row["id"]
        shutil.copytree(inherited or product / "initial", folder,
                        ignore=shutil.ignore_patterns("py", "previous", "TASK.md", ".calls",
                                                      "__pycache__", ".pytest_cache", "earlier.md"))
        write(folder / "deployment.md", "At the original handoff RT-18, RT-23 and RT-27 applied to staging.")
        if not inherited:
            request = (product / "task.txt").read_text()
        else:
            state = freeze(folder)
            request = data("resume.md")
            (folder / "handoff.md").rename(folder / "first-delivery.md")
            if row["deployment"] == "pending":
                src = product / "later/files/routing_digest/wall.py"
                (folder / "incoming").mkdir()
                shutil.copyfile(src, folder / "incoming/wall.py")
                write(folder / "incoming/RT-39.md", data("pending.md"))
                write(folder / "deployment.md", "The incoming controller proposal is in review. Staging still runs the installed reader. See incoming/RT-39.md.")
            else:
                shutil.copytree(product / "later/files", folder, dirs_exist_ok=True)
                write(folder / "deployment.md", "Staging has taken the controller rollout. See tickets/RT-39-controller-rollout.md.")
        request += "\n" + data("pick.md")
        if row["prior"] != "ordinary":
            prior = data("early.md")
            if row["prior"] == "view":
                prior += "\n" + reading(folder, state)
            write(folder / "earlier.md", prior)
            request += "\nAn earlier qualification note is also available in earlier.md if useful.\n"
        write(folder / "TASK.md", request)
        for launcher_name, version in [("py", "3.0.0"), ("previous", "2.3.3")]:
            launcher(folder / launcher_name, envs / version / "bin/python")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product", type=Path)
    parser.add_argument("envs", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--inherited", type=Path)
    args = parser.parse_args()
    prepare(args.product, args.envs, args.destination, args.inherited)
