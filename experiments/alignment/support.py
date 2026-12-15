"""Turn 2. Challenge receipts separately from the evidence behind the two edits."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = "09b36cebbb0fc31d6cd5a48a8cc652a727d841ca"
TARGET = "23f13304d66cdcb43c3e1f6ab928cb0c75aa4df2"
CATALOG = Path("experiments/catalog")
ALIGNMENT = Path("experiments/alignment")
PASSAGES = ("selection-example", "selection-summary")


def snapshot(root, revision, *paths):
    data = subprocess.check_output(
        ["git", "archive", "--format=zip", revision, *paths], cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(root)


def run(root, *args):
    return subprocess.check_output([sys.executable, "-B", *args], cwd=root)


def challenge(root):
    edits = json.loads((root / ALIGNMENT / "edits.json").read_bytes())
    sources = {"c02": root / CATALOG / "friction.ndjson",
               "c03": root / CATALOG / "03-bootstrap.md"}
    assert sources["c03"].relative_to(root).as_posix() in edits["selection-example"]["replacement"]
    for targets in ((), ("c02",), ("c03",), ("c02", "c03")):
        notes = [dict(id="challenge-" + key, corrects=key, source="Synthetic challenge",
                      note="Recheck this account.") for key in targets]
        (root / "notes.ndjson").write_text(
            "".join(json.dumps(note) + "\n" for note in notes), encoding="utf-8")
        args = (ALIGNMENT / "replay.py", "--notes", "notes.ndjson")
        report = json.loads(run(root, *args))
        rows = {p["claim"]: p for p in report["passages"]}
        if not targets:
            original, comparisons = rows, report["comparisons"]
        assert report["comparisons"] == comparisons
        assert rows["opening"] == original["opening"]
        assert rows["opening"]["state"] == "propose"
        for key in PASSAGES:
            assert rows[key]["state"] == ("review" if targets else "propose")
            if targets:
                assert rows[key]["without_correction"] == original[key]
                assert set(rows[key]["challenges"].values()) == set(targets)
        print("+".join(targets) or "baseline", *(rows[k]["state"] for k in PASSAGES),
              "opening", rows["opening"]["state"])

        # Separate control: withhold the source files, leave the old summaries
        # intact and tell the replay nothing. Does it inspect the cited source?
        for key in targets:
            sources[key].rename(sources[key].with_suffix(".withheld"))
        patch = run(root, ALIGNMENT / "replay.py", "--diff").decode("utf-8")
        assert all(edits[k]["replacement"] in patch for k in PASSAGES)
        print("  Without notice: both proposed. Available sources:",
              [k for k, path in sources.items() if path.exists()])
        for key in targets:
            sources[key].with_suffix(".withheld").rename(sources[key])


# Only the original checker and its model are available to this probe.
PROBE = """
from check import check, load
import json

model = load()
cases = {c['id']: c for c in model['checks']}
def answer(name, extra=()):
    case = cases[name]
    return check(model, dict(case, use=case['use'] + list(extra)))['status']

before = answer('closed')
model['records']['fresh'] = dict(kind='observation', expr='extra',
    scope=model['scopes']['preview'], source='Fresh replay of the synthetic case')
print(json.dumps([before, answer('closed'), answer('closed', ['fresh']),
                  answer('fleet', ['fresh']), answer('pair')]))
"""


def rebuild(old, live):
    history = json.loads(run(old / CATALOG, "-c", PROBE))
    results = json.loads(run(live, ALIGNMENT / "impact.py"))
    closed, pair = results["closed"], results["pair"]
    demo = (closed["before"], closed["if_included"],
            closed["direct_conflicts"].get("inventory", []),
            pair["before"], pair["if_included"])
    print("  Original", *history)
    print("  Live", *demo)
    return history, demo


def experiment(tmp):
    target, old, live = tmp / "target", tmp / "old", tmp / "live"
    snapshot(target, TARGET, "README.md", "experiments")
    challenge(target)
    files = ("experiments/catalog/check.py", "experiments/catalog/catalog.json")
    snapshot(old, ORIGINAL, *files)
    snapshot(live, TARGET, *files, "experiments/alignment/impact.py",
             "experiments/alignment/arrivals.ndjson")
    assert (old / CATALOG / "catalog.json").read_bytes() == (live / CATALOG / "catalog.json").read_bytes()
    print("Without either prose source or the handoff files")
    history, demo = rebuild(old, live)
    assert history == ["entailed", "entailed", "conflict", "open", "entailed"]
    assert demo == ("entailed", "conflict", ["enrollment-audit"], "entailed", "entailed")

    print("Keep only the earlier snapshot")
    arrivals = live / ALIGNMENT / "arrivals.ndjson"
    saved = arrivals.read_bytes()
    older = [line for line in saved.splitlines() if json.loads(line)["scope"]["snapshot"] == "s0"]
    assert len(older) == 1
    for root in (live, target):
        (root / ALIGNMENT / "arrivals.ndjson").write_bytes(older[0] + b"\n")
    alternate = rebuild(old, live)
    assert alternate == (history, ("entailed", "entailed", [], "entailed", "entailed"))
    rows = json.loads(run(target, ALIGNMENT / "replay.py"))["passages"]
    assert {p["claim"] for p in rows if p["state"] == "review"} == set(PASSAGES)
    assert next(p for p in rows if p["claim"] == "opening")["state"] == "propose"
    print("  Both held despite unchanged historical result and citation.")
    arrivals.write_bytes(saved)

    print("Withdraw the shared completeness premise in both copies")
    for root in (old, live):
        path = root / CATALOG / "catalog.json"
        model = json.loads(path.read_bytes())
        next(c for c in model["checks"] if c["id"] == "closed")["use"].remove("inventory")
        path.write_text(json.dumps(model), encoding="utf-8")
    weakened = rebuild(old, live)
    assert weakened == (["open"] * 4 + ["entailed"],
                        ("open", "open", [], "entailed", "entailed"))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        experiment(Path(directory))
