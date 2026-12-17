"""Build isolated working copies from the pre-study Git tree."""
from difflib import SequenceMatcher
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
BASE = "376a451e72f25081b03b0be79c70ddb9644829a3"
CASES = ("lines", "messages")
STATES = ("original", "ready")
AIDS = ("search", "paths", "reason")
PRODUCER = {"lines": "kafka/source_reader.py", "messages": "kafka/reader.py"}
TARGETS = {"lines": ("kafka/audit_behavior.py",),
           "messages": ("kafka/audit_arrivals.py", "kafka/maintenance.py", "kafka/audit.py")}
ROLES = {
    "worker": ["gpt-6.2-sol", "medium", "explicit launch"],
    "driver": ["gpt-6.3-astra", "xhigh", "session settings"],
    "reviewer": ["gpt-6.3-astra", "xhigh", "inherited driver settings"],
}
REQUEST = {
    "lines": """Support editor-style citations in kafka/source_reader.py. When the view
has editor=true, prefix each numbered source line in read and find with an
uppercase L. For example, line 7 becomes 'L7 text' instead of '7 text'.
Keep paths, line numbers, whitespace handling and request limits intact.""",
    "messages": """Support shorter message headings in kafka/reader.py. When the view has
compact=true, use 'ID [offset/total]' instead of 'ID [offset of total]' for
each read result. Keep the same ID, character counts, content selection
and request limits.""",
}
COMMON = """
Integrate this option with existing workflows. With the flag missing or
false, preserve current behavior. Make the smallest appropriate change.
Use only the standard library and add regression tests. Keep the readers
usable as standalone scripts. The visible suite is python3 -B -m unittest.

Leave a decision.txt under 130 words with the evidence you used, why you
changed what you did, what you left alone and any unresolved risk.
"""
NOTE = {
    "lines": """The audit split returned text at a space and required a decimal first
field. A replay could have matching bytes yet lose evidence that a line
was delivered and when. Check the current parser before changing it.""",
    "messages": """Three workflows inferred direct reads by recognizing the printed heading.
A presentation change could turn an opened message into an indirect or
rejected citation. Keep incidental mentions distinct from real reads.
Check which assumptions still hold before changing the audits.""",
}
# These are preparatory changes in a hypothetical branch. No feature yet.
PREPARED = {
    "kafka/audit_behavior.py": (
        'number, _, content = line.partition(" ")',
        'number, _, content = line.partition(" ")\n'
        '                        if data.get("editor"):\n'
        '                            number = number.removeprefix("L")'),
    "kafka/audit_arrivals.py": (
        r're.findall(r"(?m)^([0-9a-f]{10}) \[\d+ of \d+\]\n", part)',
        r're.findall(r"(?m)^([0-9a-f]{10}) \[\d+" + ("/" if view.get("compact") else " of ")'
        r' + r"\d+\]\n", part)'),
    "kafka/maintenance.py": (
        r're.findall(r"(?m)^([a-f0-9]{10}) \[\d+ of",',
        r're.findall(r"(?m)^([a-f0-9]{10}) \[\d+" + ("/" if view.get("compact") else " of"),'),
    "kafka/audit.py": (
        r're.findall(r"(?m)^([0-9a-f]{10}) \[\d+ of",',
        r're.findall(r"(?m)^([0-9a-f]{10}) \[\d+" + ("/" if view.get("compact") else " of"),'),
}


def task(case, aid):
    text = REQUEST[case] + "\n" + COMMON
    if aid in ("paths", "reason"):
        text += "\nCurrent locations to consider\n" + "\n".join(TARGETS[case]) + "\n"
    if aid == "reason":
        text += "\nEarlier working note at " + BASE[:10] + "\n" + NOTE[case] + "\n"
    return text


def source():
    files = ["flink.py", "view.py", "test_maintenance.py", "test_kafka.py",
             "test_arrivals.py", "test_behavior.py", "kafka"]
    archive = subprocess.check_output(["git", "archive", BASE + ":experiments/replay", *files],
                                      cwd=HERE.parents[2])
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        return {p.name: tar.extractfile(p).read().decode("utf8").replace("\r\n", "\n")
                for p in tar if p.isfile()}


def replace(files, path, old, new):
    if files[path].count(old) != 1:
        raise ValueError("Unexpected source for " + path)
    files[path] = files[path].replace(old, new)


def desk(base, case, state, aid):
    if case not in CASES or state not in STATES or aid not in AIDS:
        raise ValueError("Unknown condition")
    files = dict(base)
    if state == "ready":
        for path in TARGETS[case]:
            replace(files, path, *PREPARED[path])
    files["task.txt"] = task(case, aid)
    return files


def digest(files):
    return sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def write(root, files):
    for path, contents in files.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(contents.encode())


def changes(old, new):
    """Store only edited lines against the input identified by digest."""
    edits = {}
    for path, content in new.items():
        if old.get(path) == content:
            continue
        before = old.get(path, "").splitlines(True)
        after = content.splitlines(True)
        ops = SequenceMatcher(None, before, after, autojunk=False).get_opcodes()
        edits[path] = [[lo, hi, "".join(after[a:b])] for tag, lo, hi, a, b in ops if tag != "equal"]
    return edits


def apply(files, edits):
    result = dict(files)
    for path, spans in edits.items():
        if not ((path in files and path.endswith(".py")) or re.fullmatch(r"test_\w+\.py", path)):
            raise ValueError("Unexpected edit path")
        lines = files.get(path, "").splitlines(True)
        end = len(lines)
        for lo, hi, text in reversed(spans):
            if not 0 <= lo <= hi <= end:
                raise ValueError("Invalid edit interval")
            lines[lo:hi] = [text]
            end = lo
        result[path] = "".join(lines)
    return result
