"""Replay Crank 22 in temporary checkouts. Only the cited source is edited."""
import json
from pathlib import Path
import subprocess
import tempfile

from support import ROOT, run

BASE = "7ea68b914d39aed279a2bc66ae92caad1a001446"
NOTE = "experiments/alignment/reopen.md"
REPORT = "docs/iterations/16-reopen.md"
LEAD = ("Later clarification from the author of the 09:15 comment. I saw a second run "
        "with Harbor.note saved by 8 and reopened by 7. Its report has yet to be filed. "
        "R87 remains the Bay.note run.")
CLOCK = ("Later clarification from the report owner. R87 was posted at 09:31. "
         "Its file, result and run count are unchanged.")
# In the first case find the missing report before another run. In the second
# arrange the missing run. Neither addition proves a pass on Harbor.note.


def passage(text, title):
    _, found, rest = text.partition("## " + title + "\n")
    if not found:
        raise ValueError("Missing section " + title)
    return rest.split("\n## ", 1)[0].strip()


def amend(text, addition):
    earlier = passage(text, "File correction")
    if text.count(earlier) != 1:
        raise ValueError("Ambiguous starting correction")
    return text.replace(earlier, earlier + "\n\n" + addition)


def inspect_copy(root, addition):
    # Seven of the historical checks need the original Git objects.
    subprocess.run(["git", "clone", "--quiet", "--local", "--no-hardlinks", "--no-checkout",
                    str(ROOT), str(root)], check=True)
    subprocess.run(["git", "checkout", "--quiet", "--detach", BASE], cwd=root, check=True)
    saved = (root / "NEXT.md").read_bytes()
    source = root / NOTE
    original = source.read_text(encoding="utf-8")
    changed = amend(original, addition)
    source.write_text(changed, encoding="utf-8")
    run(root, "loop.py", "--refresh")
    html = (root / "simplex.html").read_text(encoding="utf-8")
    data = json.loads(html.split('id="data">', 1)[1].split("</script>", 1)[0])
    docs = data["docs"]
    item = data["now"]["items"]["reopen"]
    note = passage(docs[NOTE], "Handoff after the file correction")
    linked = passage(docs[NOTE], "File correction")
    if (docs[NOTE] != changed or not linked.endswith(addition)
            or "(#file-correction)" not in note or item["evidence"] != REPORT
            or "reopen.md#handoff-after-the-file-correction" not in docs[REPORT]):
        raise ValueError("Could not follow the evidence path")
    print(linked)
    print("Handoff:", note)
    print("Recorded task:", item["title"])
    print("Pause report identical:", saved == (root / "NEXT.md").read_bytes())
    print("Handoff identical:", note == passage(original, "Handoff after the file correction"))
    print("Proposed:", data["now"]["proposed"], "Intake:", data["now"]["reviews"])
    print("Text containing the clarification:", [k for k, v in docs.items() if addition in v])
    print("Turn record:", passage(docs[data["record"]], "Turn 22").split("\n\n")[1])


if __name__ == "__main__":
    for clarification in (LEAD, CLOCK):
        with tempfile.TemporaryDirectory() as folder:
            inspect_copy(Path(folder), clarification)
