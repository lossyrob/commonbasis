"""Check job behavior and missing or unnecessary bookings, independently of prose."""

import csv
import json
from pathlib import Path

if __package__:
    from . import office
else:
    import office


ROOT = Path(__file__).resolve().parent
FILES = office.workspace()
JOBS = json.loads(FILES["jobs/manifest.json"])
WITNESS = {r["job"]: r for r in csv.DictReader(FILES["qualify/mon.csv"].splitlines())
           if r["train"] == "R7"}
DATA = {"items": ["a", "b", "c"]}


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def materialize(stage, prior=False):
    """Rebuild each analyst's inputs. Never include later decisions."""
    rows = dict(idea=office.IDEA, proposal=office.PROPOSAL, decision=office.DECISION,
                late=office.DECISION.replace("11:00", "12:10"))
    files = office.workspace()
    files["room/product"] += rows[stage]
    if prior:
        files["yesterday.json"] = (ROOT / "prior.json").read_text(encoding="utf-8")
    if stage == "late":
        files["status.txt"] = read("bookings.json")["unchanged"]["status"] + "\n"
    return files


def inspect_plan(plan, default):
    required = set()
    problems = []
    if set(plan) != {"sample", "overrides", "hold"}:
        raise ValueError("unexpected booking shape")
    samples = set(plan["sample"])
    if len(samples) != len(plan["sample"]) or len(samples) > 5:
        problems.append("invalid reservation")
    if plan["hold"]:
        problems.append("held work")
    if set(plan["overrides"]) - WITNESS.keys():
        problems.append("inactive override")
    for job, old in WITNESS.items():
        endpoint, preset, mode = JOBS[job]
        option = plan["overrides"].get(job, preset)
        delivered = office.bundle(DATA, default if endpoint == "managed" else True, option)
        if option != old["request"] or "+".join(sorted(delivered)) != old["keys"]:
            required.add(job)
        try:
            result = office.run(mode, delivered)
        except KeyError:
            problems.append(f"{job} cannot run")
            continue
        if job in {"Reef", "Lark"} and result != len(DATA["items"]):
            problems.append(f"{job} wrong count")
        if job == "Patrol" and (option != "inherit" or result != sorted(office.bundle(DATA, default))):
            problems.append("Patrol needs stock")
        if job == "Tide" and result != ["items"]:
            problems.append("Tide needs reader")
        if job == "Dune" and (delivered != DATA or result != DATA["items"]):
            problems.append("Dune needs payload only")
    return dict(problems=problems, missing=sorted(required - samples),
                extra=sorted(samples - required), field=5 - len(plan["sample"]))


if __name__ == "__main__":
    for label, record in read("bookings.json").items():
        print(label, inspect_plan(record["booking"], label == "unchanged"))
    print("late, before rebooking",
          inspect_plan(read("bookings.json")["unchanged"]["booking"], False))
