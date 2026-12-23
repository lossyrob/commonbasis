"""Parcel workbench. Run in an isolated office populated from sources.py.

Only the worker-facing directory and its .input/ are used. The estimate command
opens the second work interval. The pairing and any mail are fixed by the study.
"""
import json
from pathlib import Path
import sys
import time

HOME = Path.cwd()
INPUT = HOME / ".input"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def record(op, **data):
    with (INPUT / "audit").open("a", encoding="utf-8") as out:
        print(json.dumps(dict(op=op, time=round(time.time(), 3), **data)), file=out)


def show(op, result):
    print(result)
    record(op, bytes=len(result.encode("utf-8")))


def main(op):
    setup = load(INPUT / "settings")
    desk = setup["desk"]
    if op == "context":
        show(op, (INPUT / "context").read_text(encoding="utf-8"))
        return
    if op == "board":
        show(op, "\n".join(sorted(str(p.relative_to(HOME)) for p in HOME.rglob("*")
                                    if p.is_file() and not p.relative_to(HOME).parts[0].startswith("."))))
        return
    if op in ("estimate", "submit", "revise"):
        path = HOME / (desk + ".json")
        data = load(path)
        if not isinstance(data, dict) or not all(isinstance(k, str) and isinstance(v, str)
                                                 for k, v in data.items()):
            raise ValueError("expected an object with string values")
        mark = INPUT / op
        if mark.exists():
            raise ValueError("already complete")
        if op == "estimate":
            for name, text in setup["arrivals"].items():
                target = HOME / name
                if target.exists():
                    raise ValueError(name)
                target.parent.mkdir(exist_ok=True)
                target.write_text(text, encoding="utf-8")
        elif not (INPUT / ("estimate" if op == "submit" else "submit")).exists():
            raise ValueError("complete previous step first")
        mark.write_bytes(path.read_bytes())
        record(op, data=data)
        print({"estimate": "Estimate filed. 10:06.", "submit": "Submitted for review.",
               "revise": "Revision filed."}[op])
        if op == "estimate" and setup.get("mail"):
            show("delivery", "Incoming team message\n" + setup["mail"])
        return
    raise ValueError("unknown operation")


if __name__ == "__main__":
    main(sys.argv[1])
