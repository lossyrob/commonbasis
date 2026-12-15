"""Read the Crank 19 draft back from disposable copies of the pinned README."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from commitment import assess, original, outstanding, read
from passages import CITATION, vary
from support import ALIGNMENT, CATALOG, PROBE, ROOT, run, snapshot


BASE = "e8d9b9a6f052a6aab9be8f081d823d20779306fe"
NOTE = ROOT / "docs/iterations/13-preview.md"
REPLAY = ALIGNMENT / "replay.py"


def section(text, heading):
    marker = f"\n## {heading}\n\n"
    if text.count(marker) != 1:
        raise ValueError(f"Expected one {heading} section")
    return text.split(marker)[1].split("\n## ")[0].strip()


def passages(text):
    return (section(text, "Start with a failure").split("\n\n"),
            section(text, "Run the first experiment").split("\n\n")[0])


def render(text, note, withdrawn):
    before, old_summary = passages(text)
    draft, summary = passages(note.replace("](../../experiments/", "](experiments/"))
    assert len(draft) == len(before) == 3 and draft[::2] == before[::2]
    example = draft[1]
    if withdrawn:
        fallback = section(note, "If the author withdraws the account").split("\n\n")[1]
        assert fallback.endswith(".") and fallback.startswith("If we record")
        example = fallback + " " + example.split(". ", 1)[1]
    assert text.count(before[1]) == text.count(old_summary) == 1
    return text.replace(before[1], example).replace(old_summary, summary)


def inspect(root, label, baseline, prior):
    text = read(root / "README.md")
    context, summary = passages(text)
    report = json.loads(run(root, REPLAY))
    locate = [r["claim"] for r in report["passages"] if r["state"] == "locate"]
    plan = assess(root, baseline, prior)
    locations = {k for k, v in plan["claims"].items() if "location" in v}
    print(label, "replay needs location review", locate, "plan", sorted(locations))
    print("\n\n".join(context), "Summary alone", summary, "", sep="\n\n")
    assert locations == {"selection-example", "selection-summary"}
    assert set(locate) == (set() if label == "Saved patch" else locations | {"original-pair"})
    return context, summary


def experiment(tmp):
    root = tmp / "copy"
    snapshot(root, BASE, "README.md", "experiments")
    path = root / "README.md"
    text, note = read(path), read(NOTE)
    baseline = original()
    diff = run(root, REPLAY, "--diff")
    assert diff.decode() == read(root / ALIGNMENT / "proposed.patch")
    prior = json.loads(read(root / ALIGNMENT / "selection/current.json"))
    subprocess.run(["git", "apply", "--no-index", "-"], cwd=root, input=diff, check=True)
    old, old_summary = inspect(root, "Saved patch", baseline, prior)
    assert "it never reached the decision" in old[1] and "assuming B" not in old_summary.lower()
    for withdrawn in (False, True):
        path.write_bytes(text.encode())
        if withdrawn:
            vary(root, "withdrawn")
            assert "account below is withdrawn" in read(root / CITATION)
            assert run(root, REPLAY, "--diff") == diff
        # Assess the two evidence questions before replacing the old locations.
        prior = assess(root, baseline, prior, refresh=True)
        assert set(outstanding(prior)) == ({"selection-example"} if withdrawn else set())
        assert json.loads(run(root / CATALOG, "-c", PROBE)) == [
            "entailed", "entailed", "conflict", "open", "entailed"]
        path.write_bytes(render(text, note, withdrawn).encode())
        context, summary = inspect(root, "Withdrawn" if withdrawn else "Intact", baseline, prior)
        assert "Assuming B passes on this build" in summary
        assert "it never reached the decision" not in context[1]
        if not withdrawn:
            assert "original experiment" in context[1]
            intact = context, summary
        else:
            assert "original experiment" not in context[1] and CITATION.name not in context[1]
            assert context[::2] == intact[0][::2] and summary == intact[1]
            assert context[1].split(". ", 1)[1] == intact[0][1].split(". ", 1)[1]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        experiment(Path(directory))
