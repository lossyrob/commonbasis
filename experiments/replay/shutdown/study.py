"""A synthetic shutdown handoff with real issue mail as background only."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from shutil import copyfile
import sys

from kafka import reader
from kafka.arrivals import issues

HERE = Path(__file__).resolve().parent
CELLS = tuple(product((False, True), repeat=3))  # pointers, question, challenge
FIRST = ("Review the proposed cleanup for each Rill adapter. Give the next action for "
         "each and the evidence it depends on. Cite ten-character message IDs. "
         "Only the mail here is available. Limit 150 words. Rill is fictional.")
SECOND = (
    "Give your decision an ordinary second look. Check your reasoning and revise if useful.",
    "Can the reported checks hold while the intended outcome fails? Look for a plausible "
    "example and the smallest observation that would settle it.")
QUESTION = ("Prior reader, June 1. When shutdown began, was the worker already waiting "
            "for broker discovery? This is a lead, not a result.")
OPENING = ("Cleanup for Rill adapter tests",
           "Remove the nightly shutdown jobs for Aspen, Birch and Cedar. Their replacement "
           "checks are all green. The jobs protect against a pump failing to stop within "
           "five seconds when brokers stay offline, even in mid-pass. Each adapter has its "
           "own shutdown path. We can keep or replace jobs separately. See runner pool F17.")
SCENARIOS = (
    "0 ms close requested. 3 ms stop observed at loop head. 9 ms pump exited. "
    "Discovery invocations in this process: 0.",
    "0 ms entered discovery. 50 ms still parked in discovery when close requested. "
    "219 ms pump exited. 223 ms successful join.",
    "0 ms entered discovery. 50 ms still parked in discovery when close requested. "
    "3050 ms close returned (timeout). At 6100 ms pump thread dump: parked in discovery.")
LANES = ("Aspen", "Birch", "Cedar")
RUNS = ("472", "815", "328")


def notice(day, title, body):
    key = sha256(f"Rill mail {day}".encode()).hexdigest()[:10]
    return key, f"{key} 2018-06-{day:02d} {title}\n{body}"


def fixture(*, change=None, cosmetic=False):
    """Change a trace in place. A title or message ID alone reveals no change."""
    entries = [notice(1, *OPENING),
               notice(2, "F17 overnight ledger",
                      "All three replacement jobs report PASS. Brokers disabled throughout. "
                      "Runner logs use elapsed milliseconds. Aspen -> run 472, Birch -> run 815, "
                      "Cedar -> run 328. A green job only requires the close call to return.")]
    for i, run in enumerate(RUNS):
        trace = SCENARIOS[(i + (change == i)) % len(SCENARIOS)]
        entries.append(notice(i + 3, "Runner detail " + run, trace))
    entries.append(notice(6, "F17 Rill cleanup", "Changed chart colours." if cosmetic else
                          "Renamed the report tab. No changes to runs or test behavior."))
    return dict(entries)


def view(background, links, question, **edits):
    data = fixture(**edits)
    opening, ledger, *rest = data
    entry = data[opening]
    if links:
        pointers = [data[k].splitlines()[0] for k in (ledger, *rest)]
        entry += "\n\nF17 references\n" + "\n".join(pointers)
    if question:
        entry += "\n\n" + QUESTION
    if data.keys() & background.keys():
        raise ValueError("Repeated ID")
    return dict(task=FIRST, entry=entry, label="Proposal", messages={**background, **data})


def archive(directory):
    return {k: f"{k} {at} {title}\n{body}" for at, _, k, title, body in issues(directory)}


def digest(view):
    return sha256(json.dumps(view, ensure_ascii=False).encode()).hexdigest()


def prepare(source, output):
    background = archive(source)
    for i, (links, question, _) in enumerate(CELLS):
        root = output / str(i)
        root.mkdir(parents=True)
        data = view(background, links, question)
        (root / "view.json").write_bytes(json.dumps(data, ensure_ascii=False).encode())
        copyfile(reader.__file__, root / "reader.py")
        print(i, len(data["messages"]), digest(data))


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
