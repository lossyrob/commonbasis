"""Render two temporary README copies against the same pre-study checkout."""
import hashlib
import json
from pathlib import Path
import re
import tempfile

from support import ROOT, run, snapshot

BASE = "dcb31d163b9554322f4fdad4cc00bc65ea7f5c3b"
DRAFT = ROOT / "docs/iterations/22-opening.md"


def preview(text):
    paragraphs = DRAFT.read_text(encoding="utf-8").split("## Proposed opening\n", 1)[1]
    section = paragraphs.split("\n## ", 1)[0]
    replacement = "\n".join(line[1:].lstrip() for line in section.splitlines() if line.startswith(">"))
    replacement = replacement.replace("(../design/", "(docs/design/").replace("(../../NEXT.md)", "(NEXT.md)")
    old = text.split("\n\n")[2]
    if not old.startswith("Simplex is an experiment") or text.count(old) != 1 or not replacement:
        raise ValueError("Check which paragraph would be replaced")
    return text.replace(old, replacement)


def inspect(root, draft):
    snapshot(root, BASE)
    path = root / "README.md"
    original = path.read_text(encoding="utf-8")
    if draft:
        path.write_bytes(preview(original).encode())
    text = path.read_text(encoding="utf-8")
    if (text.split("\n\n")[:2] != original.split("\n\n")[:2]
            or text.partition("## Start with a failure")[2] != original.partition("## Start with a failure")[2]):
        raise ValueError("Unexpected change outside the opening")
    for link in re.findall(r"\]\(([^)]+)\)", text):
        target, _, anchor = link.partition("#")
        doc = root / target
        if not doc.exists():
            raise ValueError(link)
        if anchor and not any(line.lstrip("# ").lower().replace(" ", "-") == anchor
                              for line in doc.read_text(encoding="utf-8").splitlines() if line.startswith("#")):
            raise ValueError(link)
    print("Draft" if draft else "Current", len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
    print(text)
    replay = "experiments/alignment/replay.py"
    report = json.loads(run(root, replay))
    print([(p["claim"], p["state"]) for p in report["passages"]])
    print("Matches historical patch", run(root, replay, "--diff") ==
          (root / "experiments/alignment/proposed.patch").read_bytes())
    return report


if __name__ == "__main__":
    results = []
    for draft in (False, True):
        with tempfile.TemporaryDirectory() as folder:
            results.append(inspect(Path(folder), draft))
    first, second = results
    differences = [a["claim"] for a, b in zip(first["passages"], second["passages"]) if a != b]
    print("Changed passage assessments", differences)
