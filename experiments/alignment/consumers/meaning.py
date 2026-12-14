"""Crank 20. Compare existing signals for two editorial changes to one preview."""
import json
from pathlib import Path
import tempfile

from preview import REPLAY, passages, render
from commitment import assess, changes, original, outstanding, read
from support import ALIGNMENT, CATALOG, run, snapshot


BASE = "dec4576df6db2bc327a368b42e3f90e782d25837"
START = "**Assuming B passes on this build**, that same run still supports delivery to A and B."
REPHRASED = "If B passed its activation check on build r7, this run would still support delivery to A and B."
ASSERTED = "B passed its activation check on build r7, so this run supports delivery to A and B."


def compare(root):
    snapshot(root, BASE, "README.md", "docs/iterations/13-preview.md", "experiments")
    path = root / "README.md"
    draft = render(read(path), read(root / "docs/iterations/13-preview.md"), False)
    assert draft.count(START) == 1
    note = read(root / ALIGNMENT / "selection.md")
    assert "assuming B passes on this build" in note
    prior = json.loads(read(root / ALIGNMENT / "selection/current.json"))
    baseline = original()
    expected_locations = {"selection-example", "selection-summary", "original-pair"}

    for name, sentence in (("preview", START), ("rephrased", REPHRASED), ("asserted", ASSERTED)):
        path.write_bytes(draft.replace(START, sentence).encode())
        _, summary = passages(read(path))
        assert sentence in summary and read(root / ALIGNMENT / "selection.md") == note
        report = run(root, REPLAY)
        diff = run(root, REPLAY, "--diff")
        plan = assess(root, baseline, prior, refresh=True)
        rows = json.loads(report)["passages"]
        locations = {r["claim"] for r in rows if r["state"] == "locate"}
        assert locations == expected_locations
        assert set(outstanding(plan)) == {"selection-example/location", "selection-summary/location"}
        print(name, "replay locations", sorted(locations), "plan", changes(prior, plan))
        if sentence == START:
            control = report, diff, plan
            prior = plan
        else:
            assert (report, diff, plan) == control

    print("Replay, generated diff and plan are each unchanged across the three drafts.")
    cases = json.loads(report)["comparisons"]
    for key in ("today", "pair", "closed"):
        row = cases[key]
        print(key, row["before"], row["if_included"], row["premises"])
    assert cases["today"]["if_included"] == "open"
    assert cases["today"]["sufficient_after"] == ["serve_B"]
    assert cases["pair"]["if_included"] == "entailed"
    assert set(cases["today"]["premises"]) == {"run_A", "manifest"}
    assert set(cases["pair"]["premises"]) == {"run_A", "manifest", "run_B"}
    assert cases["closed"]["direct_conflicts"]["inventory"] == ["enrollment-audit"]
    model = json.loads(read(root / CATALOG / "catalog.json"))
    assert model["records"]["older_B"]["scope"]["build"] == "r6"
    assert model["records"]["run_B"]["scope"] == model["scopes"]["preview"]
    assert model["records"]["run_B"]["source"] == "Hypothetical new run on B"
    for key in ("older_B", "run_B"):
        record = model["records"][key]
        print(key, record["kind"], record["scope"]["build"], record["source"])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        compare(Path(directory))
