"""Crank 31. Simulate one decision in a temporary clone of the pre-trial project."""
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from opening_preview import preview
from support import ALIGNMENT, ORIGINAL, PASSAGES, ROOT, run

BASE = "aa06d18e4112c1e29a47fc1babf3697641ad9fd2"
EXPECTED = "a3e2628625a957fadb2743b73dab457edb38191ad94e2f1c3fa48bfa26b15e2d"
REPLAY = ALIGNMENT / "replay.py"
SAVED = ALIGNMENT / "proposed.patch"
BUILD = ALIGNMENT / "build_scope.py"
HISTORY = ALIGNMENT / "original.txt"
ACCEPTED = ALIGNMENT / "simulated-opening.txt"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Expected exactly one occurrence of " + old)
    return text.replace(old, new)


def modify(path, *changes):
    text = path.read_text(encoding="utf-8")
    for old, new in changes:
        text = replace_once(text, old, new)
    path.write_bytes(text.encode())


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


@contextmanager
def copy_at_pause():
    with TemporaryDirectory() as tmp:
        root = Path(tmp) / "trial"
        git(ROOT, "clone", "--local", "--no-hardlinks", "--no-checkout", "-q", str(ROOT), str(root))
        git(root, "checkout", "-q", "--detach", BASE)
        if git(root, "status", "--porcelain") or git(root, "rev-parse", "HEAD").decode().strip() != BASE:
            raise ValueError("Expected the clean pre-trial copy")
        yield root


def simulate(root):
    """Keep the saved output and all review data fixed. Change only this clone."""
    if root.resolve() == ROOT.resolve() or git(root, "status", "--porcelain"):
        raise ValueError("Expected an untouched disposable clone")
    raw = git(root, "show", ORIGINAL + ":README.md")
    live = root / "README.md"
    old = raw.decode()
    draft = preview(old)
    if live.read_bytes() != raw or sha256(draft.encode()).hexdigest() != EXPECTED:
        raise ValueError("Revisit the draft and historical input")
    opening = "\n\n".join(draft.split("\n\n")[2:4])
    if replace_once(old, old.split("\n\n")[2], opening) != draft:
        raise ValueError("Unexpected edit outside the opening")
    (root / HISTORY).write_bytes(raw)
    (root / ACCEPTED).write_bytes(opening.encode())
    live.write_bytes(draft.encode())

    # The old proposal, receipt set and correction logic stay intact. A reversion
    # to an older known opening also needs attention after this hypothetical choice.
    modify(root / REPLAY,
           ("results, corrections=None):", "results, corrections=None, accepted=None):"),
           ('        if not present and (count != 1 or (new and new in text)):', '''        if key == "opening" and accepted is not None:
            present = count == 0 and new not in text and text.count(accepted) == 1
            ambiguous = not present
        else:
            ambiguous = not present and (count != 1 or (new and new in text))
        if ambiguous:'''),
           ("arrivals, extra_notes=()):", "arrivals, extra_notes=(), *, accepted=None):"),
           ("signals, results, corrections)", "signals, results, corrections, accepted)"),
           ("    args = parser.parse_args()", '''    parser.add_argument("--historical", action="store_true")
    args = parser.parse_args()
    accepted = None if args.historical else (HERE / "simulated-opening.txt").read_text(encoding="utf-8")'''),
           ('(ROOT / "README.md")', '(HERE / "original.txt" if args.historical else ROOT / "README.md")'),
           ("if args.notes else ())", "if args.notes else (), accepted=accepted)"))
    modify(root / "loop.py",
           ('capture(REPLAY, "--diff")', 'capture(REPLAY, "--historical", "--diff")'),
           ("and README patch", "and historical README patch"))
    for path in [BUILD, ALIGNMENT / "test_reconsider.py"]:
        modify(root / path, ('replay.ROOT / "README.md"', 'HERE / "original.txt"'))
    # Keep the encoding fixture synthetic and all assertions in force.
    modify(root / ALIGNMENT / "test_alignment.py",
           ('(root / "README.md").write_text(opening', '(folder / "original.txt").write_text(opening'),
           ('self.capture(folder, "replay.py", "--diff")',
            'self.capture(folder, "replay.py", "--historical", "--diff")'),
           ("run(live, self.events)", '''run(live, self.events, accepted=(HERE / "simulated-opening.txt").read_text(encoding="utf-8"))'''))


def checkpoint(root, *args):
    result = subprocess.run([sys.executable, "-B", "loop.py", *args], cwd=root, capture_output=True)
    log = result.stderr.decode()
    if result.returncode or re.findall(r"Ran (\d+) tests", log) != ["14", "66", "19"] or "skipped" in log:
        raise RuntimeError(log + result.stdout.decode())
    return result.stdout.decode()


def states(report):
    return {p["claim"]: p["state"] for p in report["passages"]}


def original_check(root):
    saved = git(root, "show", BASE + ":" + SAVED.as_posix())
    assert saved == (root / SAVED).read_bytes() == run(root, REPLAY, "--historical", "--diff")
    assert (root / HISTORY).read_bytes() == git(root, "show", ORIGINAL + ":README.md")
    return json.loads(run(root, REPLAY, "--historical"))


def trial():
    with copy_at_pause() as root:
        before = json.loads(run(root, REPLAY))
        build = run(root, BUILD)
        simulate(root)
        assert original_check(root) == before
        assert run(root, BUILD) == build
        current = json.loads(run(root, REPLAY))
        rows = states(current)
        assert states(before) == dict(rows, opening="propose") and rows["opening"] == "present"
        assert [key for key in rows if rows[key] == "propose"] == list(PASSAGES)
        assert current["passages"][1:] == before["passages"][1:]
        assert current["comparisons"] == before["comparisons"] and not current["untriaged"]
        assert not run(root, REPLAY, "--baseline", "--diff")
        draft = run(root, REPLAY, "--diff")
        edits = json.loads((root / ALIGNMENT / "edits.json").read_bytes())
        assert all(edits[k]["replacement"].encode() in draft for k in PASSAGES)
        assert edits["opening"]["replacement"].encode() not in draft
        subprocess.run(["git", "apply", "--check", "-"], cwd=root, input=draft, check=True)
        assert (root / "NEXT.md").read_text(encoding="utf-8") in checkpoint(root)
        print("History and build controls reproduced. Live", rows, "diff bytes", len(draft))

        for target, expected in [("c02", PASSAGES), ("c01", ("opening",))]:
            note = ALIGNMENT / "correction.ndjson"
            if target == "c01":
                note = Path("challenge.ndjson")
                (root / note).write_text(json.dumps(dict(id="trial", corrects=target)), encoding="utf-8")
            args = ("--notes", note)
            result = json.loads(run(root, REPLAY, *args))
            held = [p for p in result["passages"] if p["state"] == "review"]
            assert [p["claim"] for p in held] == list(expected)
            assert all(p["without_correction"] in current["passages"] for p in held)
            assert run(root, REPLAY, "--diff", *args) == (draft if target == "c01" else b"")
            intake = checkpoint(root, *args)
            assert all("- " + key + " (" in intake for key in expected)
            assert "Review this intake before scheduling other work" in intake
            print("Reopened by", target, *expected)
            if target == "c01":
                (root / note).unlink()
        assert json.loads(run(root, REPLAY)) == current
        assert original_check(root) == before
        changes = {line[3:] for line in git(root, "status", "--porcelain").decode().splitlines()}
        expected = ["README.md", REPLAY, BUILD, "loop.py", HISTORY, ACCEPTED,
                    ALIGNMENT / "test_reconsider.py", ALIGNMENT / "test_alignment.py"]
        assert changes == {Path(p).as_posix() for p in expected}, changes
        print("Temporary changes", git(root, "diff", "--numstat").decode().strip())
        print("New input bytes", *(len((root / p).read_bytes()) for p in [HISTORY, ACCEPTED]))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    trial()
