"""Crank 6. Challenge the same decisions with and without the prior note visible."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from support import ALIGNMENT, snapshot


TARGET = "6f98bef7935089244a6c715cfb135e6d02610356"
REPLAY = ALIGNMENT / "replay.py"
INBOX = ALIGNMENT / "contributions.ndjson"

# Constructed paraphrase and reversal. A person supplied these classifications.
VARIANTS = {
    "c02": ("The fleet answer stayed green until I explicitly included the contrary evidence.",
            "Recording the contrary inventory evidence immediately changed the fleet answer."),
    "c05": ("I had to supply the questions before the checker could rank them.",
            "The checker discovered the candidates for me without any supplied list."),
    "c04": ("The installer stayed open because the rejection concerned the API workload.",
            "The installer was rejected on the strength of a rejection for the API workload."),
}


def replay(root, notes):
    (root / INBOX).write_bytes(b"".join(json.dumps(n).encode() + b"\n" for n in notes))
    result = subprocess.run([sys.executable, "-B", REPLAY], cwd=root, capture_output=True)
    if result.returncode:
        if b"ValueError: Reused id with different contents:" in result.stderr:
            return None
        result.check_returncode()
    patch = subprocess.run([sys.executable, "-B", REPLAY, "--diff"], cwd=root,
                           capture_output=True, check=True)
    return json.loads(result.stdout), patch.stdout


def experiment(root):
    snapshot(root, TARGET, "README.md", "experiments")
    original = [json.loads(line) for line in (root / INBOX).read_bytes().splitlines()]
    baseline = replay(root, original)
    report, draft = baseline
    old = {n["id"]: n for n in original}
    before = {r["claim"]: r for r in report["passages"]}
    print("ID  variant       differs from saved note | pending | decisions reopened | draft")
    for key, (wording, reversal) in VARIANTS.items():
        same = old[key]
        edit = dict(same, note=wording)
        reverse = dict(same, note=reversal)
        correction = dict(id="new", corrects=key, note=reversal,
                          source="Synthetic correction", revision="trial")
        for label, note, append in [
            ("retry", same, True), ("reword", edit, False), ("reverse", reverse, False),
            ("both-edit", edit, True), ("both-reverse", reverse, True),
            ("fresh-ID", {k: v for k, v in correction.items() if k != "corrects"}, True),
            ("corrects", correction, True),
        ]:
            batch = (original + [note] if append else
                     [note if r["id"] == key else r for r in original])
            # Independent comparison with the reviewed record, outside the replay.
            prior = old.get(note["id"])
            change = "new" if prior is None else "yes" if prior != note else "no"
            observed = replay(root, batch)
            prefix = f"{key} {label:<13} {change:<23}"
            if observed is None:
                if label not in ("both-edit", "both-reverse"):
                    raise ValueError(f"Unexpected rejection for {key} {label}")
                print(prefix, "| rejected together")
                continue
            current, patch = observed
            if label in ("both-edit", "both-reverse"):
                raise ValueError(f"Expected a conflict for {key} {label}")
            if current["comparisons"] != report["comparisons"]:
                raise ValueError("The underlying catalog observations changed")
            rows = {r["claim"]: r for r in current["passages"]}
            if rows.keys() != before.keys():
                raise ValueError("The set of passages changed")
            changed = [k for k, row in rows.items() if row != before[k]]
            for k in changed:
                if rows[k].get("without_correction") != before[k] or rows[k]["state"] != "review":
                    raise ValueError(f"Unexpected assessment for {k}")
            if label in ("retry", "reword", "reverse") and observed != baseline:
                raise ValueError(f"Inspect the new replay result for {key} {label}")
            print(prefix, "|", ",".join(current["untriaged"]) or "-",
                  "|", ",".join(changed) or "-", "|", "same" if patch == draft else "changed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        experiment(Path(directory))
