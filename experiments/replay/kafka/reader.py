"""Local, offline study reader. One directory and one sequential caller per reading."""
import json
from pathlib import Path
import sys

LIMIT = 48000
CALLS = 8
PAGE = 10500


def clip(text, length):
    data = text.encode()
    if len(data) <= length:
        return text
    return data[:length-16].decode(errors="ignore") + "\n[truncated]"


def answer(view, args):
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
        for param in params:
            key, *values = param.split(":")
            if key not in records or len(values) > 2 or any(not v.isdigit() or len(v) > 7 for v in values):
                return "Use read ID[:character_offset[:length]] ..."
            offset = int(values[0]) if values else 0
            length = int(values[1]) if len(values) > 1 else 2600
            text = records[key]
            parts.append(f"{key} [{offset} of {len(text)}]\n" + text[offset:offset+length])
        return "\n\n".join(parts)
    return "Unknown command. See start."


def run(root, args):
    trace = root / "trace.jsonl"
    prior = [json.loads(x) for x in trace.read_text().splitlines()] if trace.exists() else []
    view = json.loads((root / "view.json").read_bytes())
    calls, limit = (CALLS // 2, LIMIT // 2) if view.get("short") else (CALLS, LIMIT)
    remaining = limit - sum(x["bytes"] for x in prior)
    if len(prior) >= calls or remaining < 100:
        return b""
    label = f"Call {len(prior)+1}/{calls}, {remaining} bytes before this result.\n"
    response = clip(label + answer(view, args) + "\n", min(PAGE, remaining)).encode()
    with trace.open("a", encoding="utf8") as out:
        out.write(json.dumps({"args": args, "bytes": len(response)}) + "\n")
    return response


if __name__ == "__main__":
    sys.stdout.buffer.write(run(Path(__file__).resolve().parent, sys.argv[1:]))
