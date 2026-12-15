"""The one synthetic comment is part of the comparison only. Preserve the tracker archive."""
import json
from pathlib import Path

from changes import changes
from view import load, select


HISTORY = Path(__file__).with_name("handoff.jsonl")
ISSUE = "https://github.com/lossyrob/simplex/issues/19"
CUTS = ["14:20:00", "14:21:32", "14:21:45", "14:24:00", "14:28:04", "14:31:52", "14:32:15"]
QUESTION = ("Is any of this lookup already underway or available? Scope: find affected work "
            "from a file, passage or link in this checkout. Distinguish recorded results "
            "from outstanding work. Check the examples and limits in issue-1.")


def scenario():
    when = "2026-12-15T14:21:00Z"
    control = dict(id="desk", kind="source", ref="shortcut-note", revision="r1",
                   item=ISSUE, by="documentation editor", available_at=when, effective_at=when,
                   recorded_at=None, text="The browser keyboard shortcut note is merged and verified. "
                   "We can close that documentation change.")
    return load(HISTORY) + [control]


def readings(method):
    """Same underlying records and optional full view in each condition."""
    if method not in ("full", "changes", "question"):
        raise ValueError("Unknown method")
    rows = scenario()
    previous = None
    for time in CUTS:
        current = f"2026-12-15T{time}Z"
        full = dict(at=current, records=select(rows, "reconstruct", current))
        first = full
        if previous and method != "full":
            first = changes(rows, "reconstruct", previous, current)
            if method == "question":
                first["question"] = QUESTION
        yield tuple(json.dumps(page, sort_keys=True) + "\n" for page in (first, full))
        previous = current
