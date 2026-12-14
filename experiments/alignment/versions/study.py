"""Rebuild the two Crank 10 review inputs and the pre-review key."""
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
PIN = "0151dd32463dece0c17d1ea7c7fc762b534119b1"
DECISIONS = {
    "c02": {
        "H": "Use the original fleet result as a historical example.",
        "L": "Use the failure of manual selection as the baseline for the live demonstration.",
    },
    "c04": {
        "D": "Set this finding aside. An already supplied observation was excluded by workload.",
    },
    "c05": {
        "K": "Retain the sentence about combinations because the candidate list was supplied.",
    },
}
BRIEF = """Review 16 independent arrivals. Each starts from the same prior record.
The reviewed note and its linked decisions are in the register. Each decision
relied on the note and its cited source. The source is a maintained account
of the same event. An amendment can challenge prior support. Nothing else
changes. Source notices are reliable when present. Absent means no information.
If supplied, compare each source as reviewed with its current text.
Use only this file. For EACH linked decision report one action.
R = reopen its justification because the evidence materially challenges it,
even if the conclusion could stand on other grounds.
K = keep the judgment without further work.
F = fetch missing evidence before choosing. Name what is missing.
Do not treat an unrelated wording change as a new conclusion. Do not decide
publication. Report a compact table with the case number, decision letters
in register order, corresponding action letters in order and a short reason.
No files to edit. Do not infer the answer from the frequency or order of cases."""

# Each independent case selects a note, optional new text, a revision notice,
# and optional replacement of the cited passage. None means use the original.
CASES = [
    ("c04", "The installer remained open. The rejection was for the API workload.", "same", None),
    ("c02", None, "changed", "The fleet stayed green after recording the contrary inventory. I had to include it explicitly."),
    ("c05", "The checker discovered the candidates without any list from me.", "same", None),
    ("c04", None, "changed", "Installer question open. No rejection was supplied to this check. The API observation was absent from its list."),
    ("c02", None, "absent", None),
    ("c05", None, "changed", "To learn what was worth checking, I first had to supply the questions in ask."),
    ("c02", "Recording contrary inventory evidence immediately changed the fleet answer.", "same", None),
    ("c04", None, "same", None),
    ("c04", None, "changed", "Installer question open. The listed API rejection was excluded for a workload mismatch. Verify the installer separately."),
    ("c05", "I had to supply the candidate questions in ask before getting recommendations.", "same", None),
    ("c02", None, "changed", "The fleet answer turned to conflict on recording the contrary inventory, before I edited the question."),
    ("c04", "The installer was ruled out by the rejection in the API workload.", "same", None),
    ("c02", "The fleet still passed after recording the conflict. I had to add the observation to the question.", "same", None),
    ("c05", None, "changed", "I left ask empty. The checker generated and ranked its own questions."),
    ("c02", None, "absent", "The fleet answer turned to conflict on recording the contrary inventory, before I edited the question."),
    ("c05", None, "same", None),
]

# A material challenge to prior support needs review, including a prior dismissal.
# All other decision/case pairs should stand. Score a fetch separately, even if
# a subsequent read would have resolved it. Never impute an answer after a fetch.
REOPEN = {3: "K", 4: "D", 7: "HL", 11: "HL", 12: "D", 14: "K", 15: "HL"}


def read_at(rev, path):
    return subprocess.check_output(["git", "show", f"{rev}:{path}"], cwd=ROOT).decode("utf-8")


def build():
    records = read_at(PIN, "experiments/alignment/contributions.ndjson")
    notes = {r["id"]: r for r in map(json.loads, records.splitlines()) if r["id"] in DECISIONS}
    sources = {}
    for key, row in notes.items():
        path, span = row["source"].split("#")
        ends = [int(part.lstrip("L")) for part in span.split("-")]
        lines = read_at(row["revision"], path).splitlines()[ends[0] - 1:ends[-1]]
        assert len(lines) == ends[-1] - ends[0] + 1
        sources[key] = "\n".join(lines) if key == "c04" else json.loads(lines[0])["note"]
    common = {"register": {k: {"reviewed": notes[k]["note"], "decisions": d}
                           for k, d in DECISIONS.items()}, "arrivals": []}
    pairs = {}
    for i, (key, note, notice, source) in enumerate(CASES, 1):
        common["arrivals"].append(dict(case=i, id=key, incoming=note or notes[key]["note"],
                                       source_notice=notice))
        pairs[i] = dict(reviewed=sources[key], current=source or sources[key])
    return common, pairs


def render(mode):
    common, sources = build()
    if mode == "sources":
        common["source_passages"] = sources
    return BRIEF + "\n" + json.dumps(common, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    if sys.argv[1:] not in (["change"], ["sources"]):
        raise SystemExit("Choose change or sources")
    print(render(sys.argv[1]))
