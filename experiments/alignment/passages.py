"""Crank 4. Compare proposed checks in disposable trees, keeping replay unchanged."""
import json
from pathlib import Path
import shutil
import tempfile

from support import ALIGNMENT, CATALOG, ORIGINAL, PASSAGES, PROBE, run, snapshot


TARGET = "5b28eaf5aef27c92a1cdaf86370d2a4df62c47c4"
CITATION = CATALOG / "03-bootstrap.md"
METHODS = ("shared", "link", "section", "file")

# Independent expectations for these constructed cases, historical then live.
# + means the tested part of that statement still has support. - means hold.
CASES = {
    "unchanged": "++",
    "missing": "-+",
    "stale": "+-",
    "both": "--",
    "reversed": "-+",
    "unrelated": "++",
    "reworded": "++",
    "withdrawn": "-+",
    "pair-disputed": "+-",
}


def vary(root, case):
    note = root / CITATION
    if case in ("missing", "both"):
        note.unlink()
    changes = {
        "reversed": ("No. The check reads a fixed list.", "Yes. It picked up the new record automatically."),
        "unrelated": ("## Proposed first trial", "## Proposed handoff trial"),
        "reworded": ("No. The check reads a fixed list.", "No. The check uses a fixed list of inputs."),
        "withdrawn": ("## What happened", "Correction: the account below is withdrawn.\n\n## What happened"),
    }
    if case in changes:
        before, after = changes[case]
        text = note.read_text(encoding="utf-8")
        assert text.count(before) == 1
        note.write_text(text.replace(before, after), encoding="utf-8")

    arrivals = root / ALIGNMENT / "arrivals.ndjson"
    current, earlier = map(json.loads, arrivals.read_bytes().splitlines())
    assert [a["scope"]["snapshot"] for a in (current, earlier)] == ["s1", "s0"]
    if case in ("stale", "both"):
        arrivals.write_text(json.dumps(earlier) + "\n", encoding="utf-8")
    if case == "pair-disputed":
        dispute = dict(current, id="dispute", expr="not approved", source="Synthetic digest dispute")
        arrivals.write_text(json.dumps(current) + "\n" + json.dumps(dispute) + "\n", encoding="utf-8")


def section(text):
    return text.partition("## What happened\n")[2].partition("\n## ")[0]


def compare(root, original, reproduced):
    # Use the actual shared decision and its single impact report for this copy.
    report = json.loads(run(root, ALIGNMENT / "replay.py"))
    states = {r["claim"]: r["state"] for r in report["passages"]}
    assert states["opening"] == "propose" and not report["untriaged"]
    assert all(states[k] in ("propose", "review") for k in PASSAGES)
    shared = tuple(states[k] == "propose" for k in PASSAGES)
    fleet, pair = (report["comparisons"][k] for k in ("closed", "pair"))
    live = (fleet["before"] == "entailed" and fleet["if_included"] == "conflict"
            and "enrollment-audit" in fleet["direct_conflicts"].get("inventory", [])
            and pair["before"] == pair["if_included"] == "entailed")
    assert live == shared[1]  # Same live verdict on these inputs only.

    path = root / CITATION
    text = path.read_text(encoding="utf-8") if path.is_file() else None
    linked = reproduced and text is not None
    return (shared, (linked, live), (linked and section(text) == section(original), live),
            (linked and text == original, live))


def experiment(tmp):
    old, target = tmp / "old", tmp / "target"
    snapshot(old, ORIGINAL, "experiments/catalog")
    snapshot(target, TARGET, "README.md", "experiments")
    original = (old / CITATION).read_text(encoding="utf-8")
    edits = json.loads((target / ALIGNMENT / "edits.json").read_bytes())
    assert f"]({CITATION.as_posix()})" in edits[PASSAGES[0]]["replacement"]
    assert section(original) and (target / CITATION).read_text(encoding="utf-8") == original
    # Run the pinned checker once. No code is extracted from the altered notes.
    history = json.loads(run(old / CATALOG, "-c", PROBE))
    reproduced = history == ["entailed", "entailed", "conflict", "open", "entailed"]
    if not reproduced:
        raise ValueError(f"Recheck the historical account before scoring: {history}")
    print("Original", *history)
    print("case expected", *METHODS)
    errors = {m: [0, 0] for m in METHODS}
    for case, expected in CASES.items():
        root = tmp / case
        shutil.copytree(target, root)
        vary(root, case)
        decisions = compare(root, original, reproduced)
        codes = ["".join("+" if ok else "-" for ok in pair) for pair in decisions]
        print(case, expected, *codes)
        for method, code in zip(METHODS, codes):
            for actual, wanted in zip(code, expected):
                if actual != wanted:
                    errors[method][0 if actual == "+" else 1] += 1
    for mark, index, label in [("-", 0, "false clearances"), ("+", 1, "unnecessary holds")]:
        total = sum(code.count(mark) for code in CASES.values())
        print(label, "out of", total, *(f"{m}={errors[m][index]}" for m in METHODS))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        experiment(Path(directory))
