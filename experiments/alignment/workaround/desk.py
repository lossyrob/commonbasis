"""Local file interface. A read log records supplied bytes and order, not attention."""
import json
from pathlib import Path
import sys
import time

root = Path(__file__).resolve().parent


def issue(args):
    linked, records = json.loads((root / "records.json").read_text())
    cmd, *terms = args
    if cmd in ("list", "find"):
        result = []
        for i, (date, store, topic, title, body) in enumerate(records, 1):
            if cmd == "find" and " ".join(terms).lower() not in " ".join(records[i-1]).lower():
                continue
            result.append(f"{i} {date} {store}/{topic} {title}")
        return "\n".join(result)
    if cmd == "read":
        i = int(terms[0])
        date, store, topic, title, body = records[i-1]
        result = f"{i} {date} {store}/{topic} {title}\n{body}"
        if linked:
            refs = [str(n) for n, r in enumerate(records, 1) if r[2] == topic and n != i]
            result += "\nSame topic (oldest first): " + ", ".join(refs)
        return result
    if cmd == "save" and terms in (["press.py"], ["test_press.py"]):
        data = sys.stdin.read()
        (root / terms[0]).write_text(data, encoding="utf-8")
        return f"Saved {len(data.encode())} bytes"
    raise ValueError(args)


if __name__ == "__main__":
    answer = issue(sys.argv[1:]) + "\n"
    with (root / "log.jsonl").open("a", encoding="utf-8") as out:
        out.write(json.dumps([time.time_ns(), sys.argv[1:], len(answer.encode())]) + "\n")
    print(answer, end="")
