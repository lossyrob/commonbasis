"""Crank 35. Read a fixed proposal against the actual reports it would have linked to."""
import argparse
import difflib
import hashlib
import json
import subprocess

from opening_preview import BASE, preview
from opening_rehearsal import EXPECTED, ROOT

DRAFT = "d74fadc5da193c4e6ff713fc302124316932773d"
END = "2997d97002fea3997b445840683ba85455090713"
DIRECT = ("NEXT.md", "docs/design/overview.md")
RECORD = "docs/iterations/03-local-loop.md"
SOURCES = DIRECT + (RECORD, "docs/intent/design-review.md", "docs/intent/conversation.md",
                    "docs/iterations/05-readme-intent.md", "docs/iterations/19-changes.md")
NOTE = ("Check the purpose and workflow choice. Sharing across tools is a goal. "
        "Verify the checkpoint still shows evidence and a proposal. People authorize work.\n")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode()


def read(rev, path):
    return git("show", rev + ":" + path)


def check(rev, turn, docs):
    assert hashlib.sha256(preview(read(rev, "README.md")).encode()).hexdigest() == EXPECTED
    assert "## How factories could participate" in docs[DIRECT[1]]
    assert "Cross-platform operation has yet to be demonstrated." in docs[DIRECT[1]]
    work = json.loads(read(rev, "work.json"))
    assert work["turn"] == turn
    report = docs["NEXT.md"]
    assert report.startswith(f"# Local turn {turn} - paused\n")
    assert f"## Turn {turn}\n" in docs[RECORD]
    for key in work["scope"]:
        row, = [r for r in work["items"] if r["id"] == key]
        path = row["evidence"]
        assert f'**{key}** - {row["title"]} - [evidence]({path})' in report
        assert read(rev, path.split("#")[0]).strip()
    proposal = report.split("## Proposed next turn\n")[1].split("## If the pause were lifted")[0]
    assert "One wave with a limit of 1" in proposal
    assert "ask before continuing" in proposal and "- **" in proposal
    assert "It starts no workers." in docs[RECORD]


def compare(rows, paths, show=False):
    changes = whole = count = 0
    for (_, _, previous), (turn, rev, current) in zip(rows, rows[1:]):
        touched = [p for p in paths if previous[p] != current[p]]
        if not touched:
            continue
        packet = NOTE
        for p in touched:
            packet += "".join(difflib.unified_diff(previous[p].splitlines(True),
                                                   current[p].splitlines(True), "a/"+p, "b/"+p, n=3))
        if show:
            print(turn, rev[:7], packet)
        count += len(touched)
        changes += len(packet.encode())
        whole += sum(len(current[p].encode()) for p in touched)
    initial = sum(len(rows[0][2][p].encode()) for p in paths)
    print("Turns", rows[0][0], "to", rows[-1][0], "files", len(paths), "initial", initial,
          "updates", count, "changes + note", changes, "reread changed files", whole)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    revisions = git("rev-list", "--first-parent", "--reverse", BASE + "^.." + END).split()
    assert len(revisions) == 10 and revisions[3] == DRAFT
    rows = []
    for turn, rev in enumerate(revisions, 25):
        docs = {p: read(rev, p) for p in SOURCES}
        check(rev, turn, docs)
        rows.append((turn, rev, docs))
    print("Note bytes", len(NOTE.encode()))
    for subset in (rows, rows[3:]):
        compare(subset, DIRECT)
        compare(subset, SOURCES, show=args.show and subset is rows)
