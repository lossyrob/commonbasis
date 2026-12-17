"""Local, offline study reader. One directory and one sequential caller per reading."""
import json
from pathlib import Path
import sys
from typing import NamedTuple

LIMIT = 48000
CALLS = 8
PAGE = 10500


class Delivery(NamedTuple):
    """One complete read heading and the half-open character range that followed it."""
    key: str
    start: int
    stop: int


def _clip(text, length):
    data = text.encode()
    if len(data) <= length:
        return data, len(text)
    prefix = data[:length-16].decode(errors="ignore")
    return prefix.encode() + b"\n[truncated]", len(prefix)


def answer(view, args, *, boundaries=None):
    records = view["messages"]
    op, *params = args or [""]
    if op == "start":
        extra = []
        if "index" in view:
            extra.append("index N   dated references to KIP number N")
        if "note" in view:
            extra.append("note   a fallible researcher's prior reading with sources")
        return "\n".join([view["task"], "", "Available commands",
                         "find TEXT   literal case-insensitive search of subjects and bodies",
                         "read ID[:character_offset[:length]] ...   default 2600 characters per ID",
                         *extra, "", view.get("label", "Vote opening"),
                         view["entry"] if "entry" in view else records[view["opening"]]])
    if op == "note" and "note" in view:
        return "Prior reader's interpretation. Check it against the original messages.\n" + view["note"]
    if op == "index" and "index" in view and len(params) == 1:
        ids = view["index"].get(params[0], [])
        return "\n".join(records[k].splitlines()[0] for k in ids) or "No reference."
    if op == "find" and params:
        term = " ".join(params).casefold()
        hits = []
        for text in records.values():
            line = next((s for s in text.splitlines() if term in s.casefold()), None)
            if line is not None:
                title = text.splitlines()[0]
                hits.append(title if line == title else title + " | " + line.strip()[:110])
        return "\n".join(hits) or "No match."
    if op == "read" and params:
        parts = []
        spans = []
        position = 0
        for param in params:
            key, *values = param.split(":")
            if key not in records or len(values) > 2 or any(not v.isdecimal() or len(v) > 7 for v in values):
                return "Use read ID[:character_offset[:length]] ..."
            offset = int(values[0]) if values else 0
            length = int(values[1]) if len(values) > 1 else 2600
            text = records[key]
            header = f"{key} [{offset} of {len(text)}]\n"
            body = text[offset:offset+length]
            parts.append(header + body)
            position += len(header)
            spans.append((position, key, offset, len(body)))
            position += len(body) + len("\n\n")
        # A bad argument cancels the entire request.
        if boundaries is not None:
            boundaries.extend(spans)
        return "\n\n".join(parts)
    return "Unknown command. See start."


def run(root, args, *, delivered=None):
    """Optionally append actual deliveries to a caller's list during local replay."""
    trace = root / "trace.jsonl"
    prior = [json.loads(x) for x in trace.read_text().splitlines()] if trace.exists() else []
    view = json.loads((root / "view.json").read_bytes())
    calls, limit = (CALLS // 2, LIMIT // 2) if view.get("short") else (CALLS, LIMIT)
    remaining = limit - sum(x["bytes"] for x in prior)
    if len(prior) >= calls or remaining < 100:
        return b""
    label = f"Call {len(prior)+1}/{calls}, {remaining} bytes before this result.\n"
    boundaries = []
    text = answer(view, args, boundaries=boundaries)
    response, visible = _clip(label + text + "\n", min(PAGE, remaining))
    if delivered is not None:
        # Count only the original prefix. The truncation marker adds its own newline.
        for position, key, offset, size in boundaries:
            available = visible - len(label) - position
            if available >= 0:
                delivered.append(Delivery(key, offset, offset + min(size, available)))
    with trace.open("a", encoding="utf8") as out:
        out.write(json.dumps({"args": args, "bytes": len(response)}) + "\n")
    return response


if __name__ == "__main__":
    sys.stdout.buffer.write(run(Path(__file__).resolve().parent, sys.argv[1:]))
