"""Crank 12. Reconstruct and score the follow-up to the change-only review."""
import hashlib
import json
from pathlib import Path
import sys

if __package__:
    from .score import HASHES, REVIEWS, score
    from .study import BRIEF, build, render
else:
    from score import HASHES, REVIEWS, score
    from study import BRIEF, build, render


INITIAL = REVIEWS["change"]
FOLLOW_UP = json.loads(Path(__file__).with_name("resumed.json").read_text(encoding="utf-8"))
INPUT_HASH = "f596e2161a6397cf97aa0953544fbe1747bb078bb12ee7e868428d817358c96e"
PENDING = {i: keys for i, keys, actions, _ in INITIAL if "F" in actions}
UNAVAILABLE = min(PENDING)  # First outstanding request, one source used twice.


def project(common, pairs):
    """Keep case IDs distinct even when two arrivals name the same note."""
    score(INITIAL)
    requests = {i: reason for i, _, actions, reason in INITIAL if "F" in actions}
    arrivals = [dict(row, request=requests[row["case"]]) for row in common["arrivals"]
                if row["case"] in requests]
    if [row["case"] for row in arrivals] != list(requests):
        raise ValueError("Missing, reordered or duplicate request")
    passages = {i: dict(pairs[i]) for i in requests}
    passages[UNAVAILABLE]["current"] = None
    return dict(register=common["register"], arrivals=arrivals, source_passages=passages)


def packet():
    intro = BRIEF.replace("Review 16 independent arrivals.",
                          "Resume only these independent requests from a prior review.")
    intro += "\nEach request quotes the earlier reviewer's question. A null passage is unavailable."
    return intro + "\n" + json.dumps(project(*build()), ensure_ascii=False, indent=2) + "\n"


def evaluate(rows):
    """Use Crank 10's key for visible evidence. No verdict is warranted for a missing passage."""
    if [i for i, _, _, _ in rows] != list(PENDING):
        raise ValueError("Expected each pending request once, in case order")
    by_case = {row[0]: row for row in rows}
    merged = [by_case.get(row[0], row) for row in INITIAL]
    totals = score(merged)
    # This second count uses only the visible evidence, even if a guess happens
    # to match the hidden key. The check on reasons is a separate human reading.
    guessed = sum(a != "F" for a in by_case[UNAVAILABLE][2])
    return totals, guessed


def measurements():
    """Measure delivered documents, including repeated context and instructions."""
    inputs = {name: render(name) + "\n" for name in HASHES}
    inputs["follow-up"] = packet()
    for name, text in inputs.items():
        data = text.encode("utf-8")
        if hashlib.sha256(data).hexdigest() != HASHES.get(name, INPUT_HASH):
            raise ValueError(f"Recorded input changed for {name}")
        document = json.loads(text[text.index("{"):])
        pairs = document.get("source_passages", {})
        passages = [s for pair in pairs.values() for s in pair.values() if s is not None]
        yield name, (len(data), len(text.split()), len(passages),
                     sum(len(s.split()) for s in passages))


def full_size_with_same_gap():
    """Input-size control only. No reviewer was given this variant."""
    prefix, _, body = render("sources").partition("{")
    data = json.loads("{" + body)
    data["source_passages"][str(UNAVAILABLE)]["current"] = None
    return len((prefix + json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    if sys.argv[1:] == ["--input"]:
        print(packet(), end="")
    elif not sys.argv[1:]:
        initial = score(INITIAL)
        merged, guesses = evaluate(FOLLOW_UP)
        print("First pass:", dict(initial))
        print("After follow-up:", dict(merged), "unsupported decisions:", guesses)
        print("Full review:", dict(score(REVIEWS["sources"])))
        sizes = dict(measurements())
        sizes["combined"] = tuple(a + b for a, b in zip(sizes["change"], sizes["follow-up"]))
        print("Verified inputs. Bytes, whitespace units, passages, passage words")
        for method, counts in sizes.items():
            print(method, *counts)
        print("Full input with the same unavailable passage (size only):", full_size_with_same_gap())
    else:
        raise SystemExit("Use --input to print the review file, or no arguments to score it")
