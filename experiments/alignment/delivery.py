"""Crank 26. Replay delivery choices using the checkpoint from the original pause."""
import json
from pathlib import Path
import subprocess
import tempfile

from changed_context import DESIGN, PAUSE, UPDATE, git
from support import ROOT, run

RECORD = "docs/iterations/03-local-loop.md"
FEEDBACK = "feedback/discussion-1.md"
TITLE = "Add an unverified rollback claim and check for its result before repeating the test"
CASES = {
    "intake": (),
    "design": ("design",),
    "notice": ("notice",),
    "finish": ("finish",),
    "historical": ("design", "notice", "finish"),
    "title": ("title",),
    "title-finish": ("title", "finish"),
    "historical-title": ("design", "notice", "finish", "title"),
    "repeat-title": ("title", "title"),
    "repeat-notice": ("design", "notice", "finish", "notice"),
}


def task(queue):
    item, = [row for row in queue["items"] if row["id"] == "rollback"]
    return item


def replay(readback=None):
    old = {p: git("show", PAUSE + ":" + p) for p in ("work.json", RECORD, DESIGN, "NEXT.md")}
    new = {p: git("show", UPDATE + ":" + p) for p in (*old, FEEDBACK)}
    if not new[RECORD].startswith(old[RECORD]):
        raise ValueError("Expected a notice appended to the turn record")
    line, = [s for s in new[RECORD].splitlines(True) if b"same-status-different-remedy" in s]
    reviewed = json.loads(new["work.json"])
    prior = json.loads(old["work.json"])
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        subprocess.run(["git", "clone", "--quiet", "--local", "--no-hardlinks",
                        "--no-checkout", str(ROOT), str(root)], check=True)
        subprocess.run(["git", "checkout", "--quiet", "--detach", PAUSE], cwd=root, check=True)
        # Hold the incoming feedback and its reviewed version fixed in every branch.
        (root / FEEDBACK).write_bytes(new[FEEDBACK])
        for name, edits in CASES.items():
            queue = json.loads(old["work.json"])
            queue["discussion_1"] = reviewed["discussion_1"]
            record = old[RECORD]
            for edit in edits:
                if edit == "notice":
                    record = new[RECORD] if record == old[RECORD] else record + line
                if edit == "finish":
                    task(queue)["finish"] = task(reviewed)["finish"]
                if edit == "title":
                    task(queue)["title"] = TITLE
            (root / RECORD).write_bytes(record)
            (root / DESIGN).write_bytes((new if "design" in edits else old)[DESIGN])
            # Keep the saved queue's formatting outside the tested fields.
            raw = new["work.json"]
            for field in ("title", "finish"):
                before = task(reviewed)[field].encode()
                if raw.count(before) != 1:
                    raise ValueError("Expected a unique queue field")
                raw = raw.replace(before, task(queue)[field].encode())
            if json.loads(raw) != queue:
                raise ValueError("Unaccounted change in the queue")
            (root / "work.json").write_bytes(raw)
            (root / "NEXT.md").write_bytes(old["NEXT.md"])
            run(root, "loop.py", "--refresh")
            pause = (root / "NEXT.md").read_bytes()
            if name == "historical" and pause != new["NEXT.md"]:
                raise ValueError("Could not reproduce the historical proposal")
            html = (root / "simplex.html").read_text(encoding="utf-8")
            data = json.loads(html.split('id="data">', 1)[1].split("</script>", 1)[0])
            first = next(f for f in data["history"] if f["turn"] == prior["turn"])
            if first["items"]["rollback"] != task(prior) or first["text"].strip() != old["NEXT.md"].decode().strip():
                raise ValueError("Original proposal lost")
            if data["now"]["proposed"] != ["rollback"] or pause.count(b"- **rollback**") != 1:
                raise ValueError("Unexpected work")
            instruction, = [s for s in pause.decode().splitlines() if s.startswith("- **rollback**")]
            print(name, "notices", record.count(line), "title", TITLE in instruction,
                  "revised finish", task(reviewed)["finish"] in instruction, "one proposal, prior preserved")
            if readback:
                readback(name, html, instruction)


if __name__ == "__main__":
    replay()
