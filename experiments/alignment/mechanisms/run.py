"""Reproduce the mechanism trials from a full Simplex checkout using Python 3.9+."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[3]
REVISION = "29e5d7d2372fb231fef3c809b672640408303436"


def snapshot(folder):
    data = subprocess.check_output(
        ["git", "archive", "--format=zip", REVISION, "README.md", "experiments"],
        cwd=ROOT,
    )
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        z.extractall(folder)


def output(folder, script, *args):
    return subprocess.check_output(
        [sys.executable, "-B", folder / "experiments" / script, *args], cwd=folder
    )


def readers(folder):
    for command in [
        ("catalog/check.py",), ("alignment/impact.py",), ("alignment/replay.py",),
        ("alignment/replay.py", "--diff"), ("catalog/test_propagation.py",)
    ]:
        raw = output(folder, *command)
        original = raw.decode("utf-8")
        try:
            received = raw.decode("cp1252")
        except UnicodeDecodeError:
            print(*command, "reader failed")
            continue
        status = "same" if original == received else "changed"
        if command in [("alignment/impact.py",), ("alignment/replay.py",)]:
            # Compare parsed values as well as serialized text.
            sent, got = json.loads(original), json.loads(received)
            cases = sent.get("comparisons", sent)
            other = got.get("comparisons", got)
            changes = 0
            for key in cases:
                for field in ("questions_before", "questions_after"):
                    for question, text in cases[key][field].items():
                        if other[key][field][question] != text:
                            changes += 1
                            other[key][field][question] = text
            print(*command, status, changes, "changed answers, rest identical?", sent == got)
            continue
        print(*command, status)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def replay(folder):
    return (json.loads(output(folder, "alignment/replay.py")),
            output(folder, "alignment/replay.py", "--diff"))


def discovery(folder):
    trial = folder / "experiments/alignment"
    route, claims = trial / "routing.json", trial / "claims.json"
    original = route.read_bytes(), claims.read_bytes()
    for name in ("base", "absent route", "sender", "receiver", "both", "anchor"):
        routing, passages = map(json.loads, original)
        row = next(r for r in routing["reviews"] if "c01" in r["receipts"])
        target = next(p for p in passages["claims"] if p["id"] == "opening")
        if name == "absent route":
            routing["reviews"].remove(row)
        if name in ("sender", "both"):
            row["signal"] += ".renamed"
        if name in ("receiver", "both"):
            target["watches"][0] += ".renamed"
        if name == "anchor":
            target["anchor"] += " [moved]"
        write(route, routing)
        write(claims, passages)
        report, patch = replay(folder)
        passage = next(p for p in report["passages"] if p["claim"] == "opening")
        if name == "base":
            base_patch = patch
        print(name, "pending", report["untriaged"], "opening", passage["receipts"],
              passage["state"], "same patch?", patch == base_patch)
    route.write_bytes(original[0])
    claims.write_bytes(original[1])


def transfer(folder):
    trial = folder / "experiments/alignment"
    # Fix intended destinations before any change to the routing or the watches.
    expected = {(rid, key) for key, edit in read(trial / "edits.json").items()
                for rid in edit["receipts"]}
    route, claims = trial / "routing.json", trial / "claims.json"
    original = route.read_bytes(), claims.read_bytes()
    receipt_flags, pair_flags = [], []
    for name in ("base", "matched rename", "pending", "dead end", "wrong target",
                 "lose both", "lose one"):
        routing, passages = map(json.loads, original)
        row = next(r for r in routing["reviews"] if "c05" in r["receipts"])
        by_id = {p["id"]: p for p in passages["claims"]}
        if name == "pending":
            routing["reviews"].remove(row)
        if name in ("matched rename", "dead end"):
            row["signal"] += ".renamed"
        if name == "matched rename":
            by_id["combinations"]["watches"] = [row["signal"]]
        if name == "wrong target":
            row["signal"] = by_id["run"]["watches"][0]
        if name in ("lose both", "lose one"):
            by_id["selection-example"]["watches"] = []
        if name == "lose both":
            by_id["selection-summary"]["watches"] = []
        write(route, routing)
        write(claims, passages)
        report, patch = replay(folder)
        if name == "base":
            base_patch = patch
        delivered = {(rid, p["claim"]) for p in report["passages"] for rid in p["receipts"]}
        pending = set(report["untriaged"])
        missing_ids = {rid for rid, _ in expected} - pending - {rid for rid, _ in delivered}
        missing_pairs = {(rid, key) for rid, key in expected - delivered if rid not in pending}
        if missing_ids:
            receipt_flags.append(name)
        if missing_pairs:
            pair_flags.append(name)
        print(name, "pending", sorted(pending), "missing receipts", sorted(missing_ids),
              "missing pairs", sorted(missing_pairs), "same patch?", patch == base_patch)
    print("receipt flags", receipt_flags, "destination flags", pair_flags)
    route.write_bytes(original[0])
    claims.write_bytes(original[1])


def changed_content(folder):
    notes = folder / "experiments/alignment/contributions.ndjson"
    original = notes.read_bytes()
    rows = [json.loads(line) for line in original.splitlines()]
    before = output(folder, "alignment/replay.py")
    before_patch = output(folder, "alignment/replay.py", "--diff")
    row = next(r for r in rows if r["id"] == "c05")
    row["note"] = "The checker discovered the candidates for me without any supplied list."
    notes.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    after = output(folder, "alignment/replay.py")
    print("replaced c05, same report?", before == after, "same patch?",
          before_patch == output(folder, "alignment/replay.py", "--diff"))
    notes.write_bytes(original + (json.dumps(row) + "\n").encode("utf-8"))
    result = subprocess.run([sys.executable, "-B", folder / "experiments/alignment/replay.py"],
                            cwd=folder, capture_output=True)
    print("both versions in one batch, conflict rejected?",
          result.returncode != 0 and b"Reused id with different contents" in result.stderr)
    notes.write_bytes(original)


def corrections(folder):
    trial = folder / "experiments/alignment"
    notes = trial / "contributions.ndjson"
    original = notes.read_bytes()
    extra = dict(id="c06", source="synthetic", revision="trial",
                 note="The inventory observation needs to be rechecked.")
    results = []
    for correction in (False, True):
        if correction:
            extra["corrects"] = "c02"
        notes.write_bytes(original + (json.dumps(extra) + "\n").encode())
        results.append(replay(folder))
    report, _ = results[-1]
    notes.write_bytes(original)
    print("new c06, with vs without corrects=c02, same report and patch?", results[0] == results[1])
    print("pending", report["untriaged"], "affected passages",
          [(p["claim"], p["state"]) for p in report["passages"] if "c02" in p["receipts"]])

    # Control: a different path actually reads the changed observation body.
    arrivals = trial / "arrivals.ndjson"
    rows = [json.loads(line) for line in arrivals.read_bytes().splitlines()]
    before = json.loads(output(folder, "alignment/replay.py"))
    next(r for r in rows if r["id"] == "enrollment-audit")["expr"] = "not extra"
    arrivals.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    changed = json.loads(output(folder, "alignment/replay.py"))
    print("same observation ID, changed expression, closed if included:",
          before["comparisons"]["closed"]["if_included"], "->",
          changed["comparisons"]["closed"]["if_included"])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        snapshot(root)
        for experiment in (readers, discovery, transfer, changed_content, corrections):
            print(experiment.__name__)
            experiment(root)
