"""Reconstruct the nine code views and check the bytes delivered to each reader."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from .behavior import HERE, LAYERS, REVISIONS, encode, sources, view
from .source_reader import run


def receipts():
    saved, ids = {}, set()
    for line in (HERE / "behavior.jsonl").read_bytes().splitlines():
        r = json.loads(line)
        key = r["stage"], r["condition"]
        author = key == ("before", "author")
        if key in saved or len(r["answers"]) != (1 if author else 2):
            raise ValueError("Repeated or incomplete reading")
        for a in r["answers"]:
            short = sha256(a["text"].encode()).hexdigest()[:5].upper()
            if a["id"] != short or short in ids:
                raise ValueError("Changed or duplicate answer")
            ids.add(short)
            if len(a["scores"]) != (0 if author else 2) or any(
                    not re.fullmatch("[01]{6}", code) for code in a["scores"]):
                raise ValueError("Invalid scores")
            parts = a["text"].split("\n\n") if author else [a["text"]]
            if len(parts) != (3 if author else 1) or any(
                    not 1 <= len(p.split()) <= (85 if author else 200) for p in parts):
                raise ValueError("Answer outside word limits")
        saved[key] = r
    expected = {(s, c) for s in ("api", "caller") for c in LAYERS}
    if set(saved) != expected | {("before", "author")}:
        raise ValueError("Unexpected cohort")
    return saved


def replay(data, item, *, first_calls=None):
    """Optionally index the first request returning each numbered line."""
    raw = encode(data)
    if sha256(raw).hexdigest() != item["view_sha256"]:
        raise ValueError("Changed source view")
    # Some readers included the trailing full stop from the launch instruction.
    # The start command ignores it. Replay the exact arguments and verify the bytes.
    if not item["trace"] or item["trace"][0]["args"] not in (["start"], ["start", "."]):
        raise ValueError("Missing initial request")
    seen = set()
    with TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "view.json").write_bytes(raw)
        for call, step in enumerate(item["trace"], 1):
            result = run(root, step["args"])
            if (not result or len(result) != step["bytes"]
                    or sha256(result).hexdigest() != step["sha256"]):
                raise ValueError("Changed output for " + str(step["args"]))
            if step["args"][0] in ("read", "find"):
                path = None
                for line in result.decode().splitlines():
                    if line in data["sources"]:
                        path = line
                    elif path:
                        number, _, content = line.partition(" ")
                        if number.isdecimal():
                            key = (path, int(number), content.strip())
                            seen.add(key)
                            if first_calls is not None:
                                first_calls.setdefault(key, call)
    return seen


def exposure(files, stage, seen):
    """Count only whole returned source lines, including literal search hits."""
    def contains(name, number):
        path, = (p for p in files if p.endswith("/" + name + ".java"))
        content = files[path].splitlines()[number-1].strip()
        return (path, number, content) in seen

    first = stage == "api"
    start = 270 if first else 281
    return dict(call=contains("StreamThread", 834 if first else 856),
                legacy=contains("KafkaConsumer", 1171 if first else 1178),
                duration=contains("KafkaConsumer", 1144 if first else 1151),
                created=contains("StreamThread", 1126 if first else 1152),
                restore=contains("GlobalStateManagerImpl", 263 if first else 266),
                test=contains("KafkaStreamsTest", 258 if first else 269),
                start=contains("KafkaStreamsTest", start),
                close=contains("KafkaStreamsTest", start+1))


def audit(root):
    saved = receipts()
    notes = saved["before", "author"]["answers"][0]["text"].split("\n\n")
    calls = size = 0
    for stage in REVISIONS:
        files = sources(root, stage)
        print(stage, len(files), "files")
        for c in (["author"] if stage == "before" else LAYERS):
            item = saved[stage, c]
            seen = replay(view(files, c, notes), item)
            count = len(item["trace"])
            length = sum(q["bytes"] for q in item["trace"])
            calls += count
            size += length
            found = exposure(files, stage, seen) if stage != "before" else {}
            print(c, count, length, *[k for k in found if found[k]])
    print(len(saved), "views,", calls, "requests,", size, "bytes")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
