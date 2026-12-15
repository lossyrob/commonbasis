"""Read back two independent report corrections in disposable copies of the demo."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import rollback

ROOT = Path(__file__).parent
PLAN = Path(__file__).with_suffix(".md")
HEADINGS = ("File correction", "Time correction")


def section(markdown, heading):
    _, found, rest = markdown.partition("## " + heading + "\n")
    if not found:
        raise ValueError(heading)
    return rest.split("\n## ", 1)[0].strip()


def run(folder, *args):
    return subprocess.run([sys.executable, "-B", *args], cwd=folder,
                          encoding="utf-8", capture_output=True)


def compare(folder, heading):
    for name in ("rollback.md", "rollback.py", "rollback.html", "test_rollback.py"):
        shutil.copyfile(ROOT / name, folder / name)
    plan = PLAN.read_text(encoding="utf-8")
    note = section(plan, "Handoff before either change")
    change = section(plan, heading)
    source = folder / "rollback.md"
    before = source.read_text(encoding="utf-8")
    original = section(before, "Report supplement")
    revised = original + "\n\n" + change
    if before.count(original) != 1:
        raise ValueError("Expected one report supplement")
    source.write_text(before.replace(original, revised), encoding="utf-8")

    document = source.read_text(encoding="utf-8")
    targets = re.findall(r"\]\(rollback\.md#([^)]+)\)", note)
    links = {key: section(document, key.replace("-", " ").capitalize()) for key in targets}
    if len(links) != 3 or links["report-supplement"] != revised:
        raise ValueError("Handoff does not reach the corrected report")
    print("\n" + heading)
    print("Handoff", rollback.size([note]), "bytes. Linked sections",
          rollback.size(links.values()), "bytes. Addition", rollback.size([change]), "bytes.")
    print("Note and current supplement", rollback.size([note, revised]),
          "bytes. All three links plus note", rollback.size([note, *links.values()]), "bytes.")
    print(links["report-supplement"])

    check = run(folder, "rollback.py")
    if check.returncode != 1 or "Demo is stale." not in check.stderr:
        raise ValueError("Unexpected freshness result", check.stderr)
    print("Before rebuild", check.stderr.strip())
    for args in (("rollback.py", "--build"), ("rollback.py",), ("-m", "unittest", "test_rollback")):
        result = run(folder, *args)
        if result.returncode:
            raise ValueError(args, result.stderr)
    print("After rebuild, data matches.", result.stderr.strip().splitlines()[-1])

    html = (folder / "rollback.html").read_text(encoding="utf-8")
    payload = html.split(rollback.START, 1)[1].split(rollback.END, 1)[0]
    notes, results = json.loads(payload)
    latest = list(rollback.snapshots(notes))[-1]
    if notes[4] != revised or not latest[2].endswith(revised):
        raise ValueError("Lost report text")
    print("All three documents", rollback.size(latest), "bytes. View answer",
          rollback.size([rollback.brief(*results[-1])]), "bytes.")
    print(rollback.brief(*results[-1]))
    return results[-1]


def main():
    baseline = rollback.assess(*list(rollback.snapshots(rollback.excerpts()))[-1])
    for heading in HEADINGS:
        with tempfile.TemporaryDirectory() as folder:
            latest = compare(Path(folder), heading)
            print("Same answers and action as before correction?", tuple(latest) == baseline)


if __name__ == "__main__":
    main()
