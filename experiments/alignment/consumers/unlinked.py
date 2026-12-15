"""Crank 18. Compare returned passages in three known documents at one revision."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from passages import CITATION, vary
from support import ALIGNMENT, CATALOG, ORIGINAL, PROBE, run, snapshot

BASE = "44b874acdafd7f0df5e8153fe03ffedb9167f543"
NOTE = ALIGNMENT / "selection.md"
REPLAY = ALIGNMENT / "replay.py"


def search(documents, radius, term=CITATION.name):
    hits = {(doc, i) for doc, lines in documents.items()
            for i, line in enumerate(lines, 1) if term in line}
    return expand(documents, hits, radius)


def expand(documents, hits, radius):
    return {(doc, j) for doc, i in hits
            for j in range(max(1, i - radius), min(len(documents[doc]), i + radius) + 1)}


def by_source(documents, claims, edits, saved):
    found = set()
    for claim in claims:
        if CITATION.as_posix() not in {s.split("#")[0] for s in claim["sources"]}:
            continue
        anchor = claim["anchor"]
        replacement = edits.get(claim["id"], {}).get("replacement") or anchor
        for doc, text in (("current", anchor), ("pending", replacement)):
            body = "".join(documents[doc])
            if body.count(text) != 1 or "\n" in text:
                raise ValueError(f"Check the location of {claim['id']} in {doc}")
            found.add((doc, body.count("\n", 0, body.index(text)) + 1))
    if saved["note"] == NOTE.as_posix() and any(
            r["source"] == CITATION.as_posix() for r in saved["claims"].values()):
        found.update(("note", i + 1) for i in range(len(documents["note"])))
    return found


def compare(root, pending):
    documents = {k: p.read_text(encoding="utf-8").splitlines(keepends=True)
                 for k, p in (("current", root / "README.md"), ("pending", pending),
                              ("note", root / NOTE))}
    all_lines = {(doc, i + 1) for doc, lines in documents.items() for i in range(len(lines))}
    records = [(root / ALIGNMENT / f).read_bytes()
               for f in ("claims.json", "edits.json", "selection/current.json")]
    claims, edits, saved = map(json.loads, records)
    routes = {"filename": search(documents, 0), "two lines": search(documents, 2),
              "records": by_source(documents, claims["claims"], edits, saved),
              "full": all_lines}
    # Follow-up after seeing the results. Does each approach also return the setup?
    routes["folder + filename"] = routes["two lines"] | search(documents, 2, CITATION.parent.name)
    routes["records + context"] = expand(documents, routes["records"], 2)
    # The investigator's scoring key is separate from both retrieval methods.
    uses = {"current example": ("current", 11), "current pair": ("current", 11),
            "manual selection": ("current", 25), "draft history": ("pending", 11),
            "draft pair": ("pending", 11), "draft demo": ("pending", 25),
            "note history": ("note", 5), "note demo": ("note", 7)}
    history = {"draft history", "note history"}
    for name, rows in routes.items():
        seen = {use for use, line in uses.items() if line in rows}
        size = sum(len(documents[k][i - 1].encode()) for k, i in rows)
        setup = {("current", 9), ("pending", 9)} & rows
        print(name, "lines", len(rows), "bytes", size, "uses", len(seen), "setups", len(setup),
              "missed", sorted(uses.keys() - seen), "needless if held", len(seen - history),
              "duplicate if requested separately", max(0, len(history & seen) - 1))
    print("Structured inputs in bytes", [len(r) for r in records], "total", sum(map(len, records)))


def advice(root):
    # Use the existing planner on the withdrawn copy with a verified original.
    from commitment import assess, original, outstanding
    previous = json.loads((root / ALIGNMENT / "selection/current.json").read_bytes())
    plan = assess(root, original(), previous, refresh=True)
    assert set(outstanding(plan)) == {"selection-example"}
    print("Separate plan", outstanding(plan))
    # Also deliver the same withdrawal as a direct challenge to its receipt.
    rows = (root / ALIGNMENT / "contributions.ndjson").read_bytes().splitlines()
    receipt, = [r["id"] for r in map(json.loads, rows)
                if r["source"].split("#")[0] == CITATION.as_posix()]
    notice = dict(id="withdrawal", corrects=receipt, note="The reported observation is withdrawn.",
                  source=CITATION.as_posix())
    (root / "withdrawal.ndjson").write_text(json.dumps(notice) + "\n", encoding="utf-8")
    for args, expected in (((), "propose"), (("--notes", "withdrawal.ndjson"), "review")):
        report = json.loads(run(root, REPLAY, *args))
        states = {r["claim"]: r["state"] for r in report["passages"] if r["claim"] in plan["claims"]}
        assert states == dict.fromkeys(plan["claims"], expected)
        print("Replay", "with notice" if args else "file alone", states)


def evidence(tmp, root):
    # Reproduce using executable inputs alone. Neither prose source can be read here.
    files = ["experiments/catalog/check.py", "experiments/catalog/catalog.json"]
    for version in (ORIGINAL, BASE):
        clean = tmp / version
        snapshot(clean, version, *files)
        trial = json.loads(run(clean / CATALOG, "-c", PROBE))
        print(version[:7], "catalog", trial)
        assert trial == ["entailed", "entailed", "conflict", "open", "entailed"]
    saved = (root / CATALOG / "results.md").read_text(encoding="utf-8")
    assert run(clean / CATALOG, "check.py").decode() == saved
    snapshot(clean, BASE, "experiments/alignment/impact.py", "experiments/alignment/arrivals.ndjson")
    report = json.loads(run(clean, ALIGNMENT / "impact.py"))
    fleet, pair = report["closed"], report["pair"]
    assert fleet["direct_conflicts"]["inventory"] == ["enrollment-audit"]
    assert (fleet["before"], fleet["if_included"]) == ("entailed", "conflict")
    assert pair["before"] == pair["if_included"] == "entailed"
    assert all("run_B" in r["premises"] for r in (pair, fleet))
    print("Live demonstration", fleet["if_included"], pair["if_included"], "assuming run_B")


def experiment(tmp):
    root, draft = tmp / "source", tmp / "draft"
    snapshot(root, BASE, "README.md", "experiments")
    snapshot(draft, BASE, "README.md")
    diff = run(root, REPLAY, "--diff")
    assert diff.decode() == (root / ALIGNMENT / "proposed.patch").read_text(encoding="utf-8")
    subprocess.run(["git", "apply", "--no-index", "-"], cwd=draft, input=diff, check=True)
    vary(root, "withdrawn")
    assert "account below is withdrawn" in (root / CITATION).read_text(encoding="utf-8")
    assert run(root, REPLAY, "--diff") == diff
    compare(root, draft / "README.md")
    evidence(tmp, root)
    advice(root)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        experiment(Path(directory))
