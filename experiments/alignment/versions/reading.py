"""Compare standalone review files in memory. No reviewer or answer prediction."""
from collections import Counter
import hashlib
import json

if __package__:
    from .resume import HASHES, INPUT_HASH, UNAVAILABLE, packet, render
else:
    from resume import HASHES, INPUT_HASH, UNAVAILABLE, packet, render


GUIDE = ("In this file each number except a case number refers to the exact string "
         "at that index in texts, starting at 0. Treat each case separately.\n")
GAP = "A null passage is unavailable.\n"


def size(text):
    return len(text.encode("utf-8"))


def split(text):
    brief, _, body = text.partition("{")
    return brief, json.loads("{" + body)


def write(brief, data, compact=False):
    layout = dict(separators=(",", ":")) if compact else dict(indent=2)
    return brief + json.dumps(data, ensure_ascii=False, **layout) + "\n"


def fields(data):
    """The register, arrivals and passage pairs contain the text to compare."""
    for record in data["register"].values():
        yield record
        yield record["decisions"]
    yield from data["arrivals"]
    yield from data.get("source_passages", {}).values()


def shorten(original):
    brief, data = split(original)
    counts = Counter(s for row in fields(data) for s in row.values()
                     if isinstance(s, str) and len(s) >= 20)
    texts = [s for s, n in counts.items() if n > 1]
    indices = {s: i for i, s in enumerate(texts)}
    for row in fields(data):
        for key, value in row.items():
            if isinstance(value, str) and value in indices:
                row[key] = indices[value]
    return write(brief + GUIDE, dict(texts=texts, **data), compact=True)


def restore(short):
    """Recover the formatted file from this input alone."""
    brief, data = split(short)
    texts = data.pop("texts")
    for row in fields(data):
        for key, value in row.items():
            if key != "case" and type(value) is int:
                if not 0 <= value < len(texts):
                    raise ValueError("Missing text")
                row[key] = texts[value]
    return write(brief.removesuffix(GUIDE), data)


def inputs():
    files = {name: render(name) + "\n" for name in HASHES}
    files["resume"] = packet()
    for name, text in files.items():
        if hashlib.sha256(text.encode("utf-8")).hexdigest() != HASHES.get(name, INPUT_HASH):
            raise ValueError(f"Recorded input changed for {name}")
    brief, full = split(files["sources"])
    pairs = full["source_passages"]
    pairs[str(UNAVAILABLE)]["current"] = None
    yield "first", files["change"]
    yield "resume", files["resume"]
    yield "single", write(brief + GAP, full)
    selected = {str(row["case"]): pairs[str(row["case"])] for row in full["arrivals"]
                if row["source_notice"] != "same"}
    if selected != split(files["resume"])[1]["source_passages"]:
        raise ValueError("The notice control does not match the requested passages")
    yield "selected", write(brief + GAP, dict(full, source_passages=selected))


def measure(original):
    brief, data = split(original)
    short = shorten(original)
    if restore(short) != original:
        raise ValueError("Review file did not round-trip")
    intro, encoded = split(short)
    references = sum(type(v) is int and k != "case"
                     for row in fields(encoded) for k, v in row.items())
    return (size(original), size(write(brief, data, compact=True)), size(short),
            size(intro), len(encoded["texts"]), references)


if __name__ == "__main__":
    results = {name: measure(text) for name, text in inputs()}
    results["both"] = tuple(a + b for a, b in zip(results["first"], results["resume"]))
    print("Input, formatted bytes, compact bytes, indexed bytes, included instructions,"
          " shared strings, references")
    for label, values in results.items():
        print(label, *values)
    print("Included guide bytes per indexed input", size(GUIDE))
    print("Included null explanation bytes per single review", size(GAP))
