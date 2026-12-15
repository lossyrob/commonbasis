"""Print the review or a proposed README diff. Never write to the project."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import sys

from impact import HERE, load, print_report, read_rows, review

ROOT = HERE.parents[1]


def read_json(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def by_id(rows):
    indexed = {}
    for row in rows:
        key = row["id"]
        if key in indexed and indexed[key] != row:
            raise ValueError(f"Reused id with different contents: {key}")
        indexed[key] = row
    return indexed


def route(receipts, routing):
    """Routing is the intake reviewer's input. Unread notes stay visible."""
    inbox = by_id(receipts)
    signals = {}
    for item in routing["reviews"]:
        signals.setdefault(item["signal"], set()).update(item["receipts"])
    used = set().union(*signals.values())
    unmatched = set(by_id(routing["unmatched"]))
    if used & unmatched or (used | unmatched) - inbox.keys():
        raise ValueError("Inconsistent routing or absent receipt")
    pending = sorted(inbox.keys() - used - unmatched)
    return signals, pending


def inventory_conflict(results):
    """Acceptance criteria for this one proposed wording, separate from discovery."""
    fleet = results["closed"]
    pair = results["pair"]
    return (fleet["before"] == "entailed" and fleet["if_included"] == "conflict"
            and "inventory" in fleet["direct_conflicts"]
            and pair["before"] == pair["if_included"] == "entailed")


def assess(text, claims, edits, signals, results, corrections=None):
    """One result per question, including unchanged controls and stale locators."""
    proposed = text
    rows = []
    for key, claim in by_id(claims).items():
        anchor = claim["anchor"]
        receipts = sorted(set().union(*(signals.get(w, set()) for w in claim["watches"])))
        edit = edits.get(key)
        new = edit and edit["replacement"]
        count = text.count(anchor)
        if edit and "reviewed" in edit:
            # An older anchor or proposal alongside the reviewed text is ambiguous.
            present = count == 0 and new not in text and text.count(edit["reviewed"]) == 1
            ambiguous = not present
        else:
            present = new and count == 0 and text.count(new) == 1
            ambiguous = not present and (count != 1 or (new and new in text))
        if ambiguous:
            state, reason = "locate", "Recheck the missing or ambiguous passage."
        elif not receipts and not any(w in signals for w in claim["watches"]):
            state, reason = "unchanged", "No matching review."
        elif not edit or receipts != sorted(edit["receipts"]):
            state, reason = "review", "No wording reviewed for this set of receipts."
        elif edit.get("requires") and not (
            edit["requires"] == "inventory-conflict" and inventory_conflict(results)
        ):
            state, reason = "review", "Review the baseline claim without the proposed behavioral update."
        elif not new:
            state, reason = "retain", edit["reason"]
        elif present:
            state = "present"
            reason = "Reviewed wording present." if "reviewed" in edit else "Proposed wording already present."
        else:
            state, reason = "propose", edit["reason"]
        row = dict(claim=key, state=state, receipts=receipts, reason=reason)
        # A broken route must not hide a challenge to a previously reviewed edit.
        support = set(receipts)
        if edit:
            support.update(edit["receipts"])
        hits = {k: target for k, target in (corrections or {}).items() if target in support}
        if hits:
            row = dict(row, state="review", challenges=hits, without_correction=row,
                       reason="Reassess the challenged evidence before using this recommendation.")
        elif state == "propose":
            proposed = proposed.replace(anchor, new, 1)
        rows.append(row)
    return rows, proposed


def run(text, arrivals, extra_notes=(), *, live=False):
    claims = read_json("claims.json")["claims"]
    routing = read_json("routing.json")
    notes = read_rows(HERE / "contributions.ndjson") + list(extra_notes)
    for note in notes:
        key = note.get("id") if isinstance(note, dict) else None
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Each note needs a nonempty receipt ID")
        if "corrects" in note:
            target = note["corrects"]
            if not isinstance(target, str) or not target.strip() or target == key:
                raise ValueError("A correction must name another receipt")
    signals, pending = route(notes, routing)
    corrections = {n["id"]: n["corrects"] for n in notes if "corrects" in n}
    results = review(load(), arrivals)
    if any(r["before"] != r["if_included"] or r["questions_before"] != r["questions_after"]
           or r["sufficient_before"] != r["sufficient_after"]
           for r in results.values()):
        signals.setdefault("catalog.selection", set())
    edits = read_json("edits.json")
    if live:
        reviewed = read_json("reviewed.json")
        edits["opening"]["reviewed"] = reviewed["opening"]
    rows, proposed = assess(text, claims, edits, signals, results, corrections)
    report = dict(passages=rows, untriaged=pending, comparisons=results)
    if live:
        opening = next(r for r in rows if r["claim"] == "opening")
        opening["sources"] = reviewed["sources"]
        # A location match cannot detect contradictory text elsewhere.
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != reviewed["readme_sha256"]:
            report["readme_review"] = "Review changes to README.md since the last reviewed version."
    lines = difflib.unified_diff(text.splitlines(True), proposed.splitlines(True),
                                 fromfile="a/README.md", tofile="b/README.md", n=2)
    diff = "".join("\n" if line == " \n" else line for line in lines)
    return report, diff


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diff", action="store_true", help="print only the candidate patch")
    parser.add_argument("--baseline", action="store_true", help="omit the new observations")
    parser.add_argument("--notes", type=Path, help="also read these NDJSON receipts")
    parser.add_argument("--historical", action="store_true", help="use the original README and proposals")
    args = parser.parse_args()
    source = HERE / "original.txt" if args.historical else ROOT / "README.md"
    original = source.read_text(encoding="utf-8")
    arrivals = [] if args.baseline else read_rows(HERE / "arrivals.ndjson")
    result, patch = run(original, arrivals, read_rows(args.notes) if args.notes else (),
                        live=not args.historical)
    if args.diff:
        if "readme_review" in result:
            print(result["readme_review"], file=sys.stderr)
        for row in result["passages"]:
            if row.get("challenges"):
                print("Review", row["claim"], "due to", sorted(row["challenges"]), file=sys.stderr)
        print_report(patch, end="")
    else:
        print_report(json.dumps(result, ensure_ascii=False, indent=2))
