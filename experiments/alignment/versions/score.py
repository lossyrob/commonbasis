"""Rescore the two recorded reviews. Reconstruct supplied text only on request."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

if __package__:
    from .study import CASES, DECISIONS, REOPEN, render
else:
    from study import CASES, DECISIONS, REOPEN, render

HERE = Path(__file__).resolve().parent
REVIEWS = json.loads((HERE / "reviews.json").read_text(encoding="utf-8"))
HASHES = {
    "change": "b08ebfcb944ca4535e2b521a5e86d946891c81d46143b4affaaade4a1a4492f6",
    "sources": "8d089c5b7748bd3ffe5bdcdc4afd228ad8de21cdf662aebff5ad3aff46736f9f",
}


def score(rows):
    """Count decision errors and unfinished work separately, grouping reads by case."""
    if len(rows) != len(CASES):
        raise ValueError("Missing or duplicate cases")
    counts = Counter()
    for i, (number, decisions, actions, reason) in enumerate(rows, 1):
        expected = "".join(DECISIONS[CASES[i - 1][0]])
        if (number != i or decisions != expected or len(actions) != len(expected)
                or set(actions) - set("RKF") or not reason.strip()):
            raise ValueError(f"Incomplete or misaligned answer at case {i}")
        if "F" in actions:
            counts["requested_pairs"] += 1
        for key, action in zip(decisions, actions):
            needs_review = key in REOPEN.get(i, "")
            if action == "F":
                label = "pending_reopen" if needs_review else "pending_keep"
            elif action == "R":
                label = "reopened" if needs_review else "extra"
            else:
                label = "missed" if needs_review else "kept"
            counts[label] += 1
    return counts


def resolve_as(rows, action):
    """Sensitivity only. Neither reviewer received this forced choice."""
    return [(i, keys, answers.replace("F", action), why) for i, keys, answers, why in rows]


if __name__ == "__main__":
    for name, rows in REVIEWS.items():
        print(name, dict(score(rows)))
    for action in "KR":
        print("forced", action, dict(score(resolve_as(REVIEWS["change"], action))))
    if sys.argv[1:] == ["--inputs"]:
        for mode, expected in HASHES.items():
            data = (render(mode) + "\n").encode("utf-8")
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"Input mismatch for {mode}")
            print(mode, len(data), "bytes, SHA-256 matched")
