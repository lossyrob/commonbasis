"""Small offline, line-oriented reader for one sequential worker per directory."""
from hashlib import sha256
import json
from pathlib import Path
import sys

CALLS, LIMIT, PAGE = 10, 48000, 10000
HELP = """Available commands
  files WORD                      paths containing WORD
  find FILE TEXT                   literal search, one file or * for all
  read FILE:FIRST-LAST ...         one or more inclusive line ranges
Use the unique filename (including .java) or full path. Quote spaces and '*'.
Search ignores case. Ten calls including start, 48000 bytes total, 10000 per call."""


def match(files, name):
    if name in files:
        return [name]
    return [p for p in files if p.endswith("/" + name)]


def answer(view, args):
    files = view["sources"]
    op, *params = args or [""]
    if op == "start":
        return "\n\n".join([view["task"], view["problem"], *view["notes"], HELP])
    if op == "files" and len(params) == 1:
        return "\n".join(p for p in files if params[0].casefold() in p.casefold()) or "No files."
    if op == "find" and len(params) >= 2:
        paths = list(files) if params[0] == "*" else match(files, params[0])
        term = " ".join(params[1:]).casefold()
        if not paths:
            return "No files."
        results = []
        for path in paths:
            hits = [f"{i} {line.strip()}" for i, line in enumerate(files[path].splitlines(), 1)
                    if term in line.casefold()]
            if hits:
                results.extend([path, *hits])
        return "\n".join(results) or "No match."
    if op == "read" and params:
        parts = []
        for param in params:
            name, _, interval = param.partition(":")
            lo, _, hi = interval.partition("-")
            paths = match(files, name)
            if len(paths) != 1:
                parts.append("Specify one file. " + ", ".join(paths))
                continue
            if not all(x.isdecimal() and len(x) <= 7 for x in (lo, hi)) or not 1 <= int(lo) <= int(hi):
                return HELP
            lines = files[paths[0]].splitlines()
            parts.append(paths[0])
            parts.extend(f"{i} {line}" for i, line in enumerate(lines[int(lo)-1:int(hi)], int(lo)))
        return "\n".join(parts)
    return HELP


def run(root, args):
    log = root / "trace.jsonl"
    prior = [json.loads(line) for line in log.read_bytes().splitlines()] if log.exists() else []
    left = LIMIT - sum(r["bytes"] for r in prior)
    if len(prior) >= CALLS or left < 100:
        return b""
    view = json.loads((root / "view.json").read_bytes())
    text = f"Call {len(prior)+1}/{CALLS}, {left} bytes before this response.\n"
    data = (text + answer(view, args) + "\n").encode()
    if len(data) > min(PAGE, left):
        data = data[:min(PAGE, left)-16].decode(errors="ignore").encode() + b"\n[truncated]\n"
    receipt = dict(args=args, bytes=len(data), sha256=sha256(data).hexdigest())
    with log.open("ab") as out:
        out.write((json.dumps(receipt) + "\n").encode())
    return data


if __name__ == "__main__":
    sys.stdout.buffer.write(run(Path(__file__).resolve().parent, sys.argv[1:]))
