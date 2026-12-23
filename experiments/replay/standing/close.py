"""Rebuild the matched end-of-shift inputs in memory, including the alternative cut."""
import json

from .measure import STAGES, read
from .station import resources

EPOCH = 1798046940
TASK = ("Operations needs to know which checks we still owe from these three batches "
        "before they assign another shift. Classify any outstanding reservation mistakes "
        "or checks needing a new slot. Identify failures in the systems being tested "
        "separately. Support the handoff with records. This is a read-only close, no edits "
        "or contacts. The archive contains the ordinary bulletins, saved edits, dispatch "
        "receipts and actual test results. Use the recorded events rather than file "
        "modification times.\n")


def archive(*, listed, earlier=False):
    """Only the list on receipt 2 can reveal whether the last orders applied then."""
    files = {"README.md": TASK}
    files.update({"records/" + k: v + "\n" for k, v in resources(4).items()})
    saves = []
    for event in read("activity"):
        if event.pop("arm") != "Quartz":
            continue
        event["time"] = round(event["time"] + EPOCH, 3)
        if event["op"] == "save":
            saves.append(event)
        if event["op"] == "cut":
            n = event["batch"]
            receipt = dict(time=event["time"], kind="cut", arm="Quartz",
                           batch=n, selections=event["selections"])
            if listed:
                stage = 4 if earlier and n == 2 else STAGES[n]
                receipt["bulletins_present_at_cut"] = sorted(resources(stage))
            files[f"lab/cut{n}.json"] = json.dumps(receipt)
    files["saves.json"] = json.dumps(saves, indent=2)
    for job in read("runs"):
        if job["desk"].startswith("Quartz-"):
            for field in ("start", "end"):
                job[field] = round(job[field] + EPOCH, 3)
            files[f"lab/{job['desk']}.json"] = json.dumps(job)
    return files
