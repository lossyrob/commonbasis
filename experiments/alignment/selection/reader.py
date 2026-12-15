"""Read-only access to a frozen Simplex tree. Measure bytes supplied, not attention."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def answer(root, args):
    command, *rest = args
    if command == "start" and not rest:
        return (root / "experiments/alignment/selection.md").read_bytes() + (root / "notices.txt").read_bytes()
    if command in ("list", "find"):
        term = " ".join(rest).casefold()
        lines = []
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            name = path.relative_to(root).as_posix()
            if command == "list":
                if term in name.casefold():
                    lines.append(name)
            else:
                for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    if term in line.casefold():
                        lines.append(f"{name}:{i}:{line}")
        return ("\n".join(lines) + "\n").encode()
    if command == "read" and len(rest) in (1, 3):
        path = (root / rest[0]).resolve()
        if root.resolve() in path.parents and path.is_file():
            if len(rest) == 1:
                return path.read_bytes()
            start, end = map(int, rest[1:])
            if 0 < start <= end:
                return b"".join(path.read_bytes().splitlines(True)[start-1:end])
    raise ValueError("Use start, list [text], find text, or read file [first last]")


if __name__ == "__main__":
    args = sys.argv[1:]
    try:
        data = answer(HERE / "source", args)
        ok = True
    except (ValueError, OSError) as exc:
        data = (str(exc) + "\n").encode()
        ok = False
    with (HERE / "reads.jsonl").open("a", encoding="utf-8") as out:
        out.write(json.dumps(dict(args=args, ok=ok, size=len(data))) + "\n")
    sys.stdout.buffer.write(data)
    sys.exit(0 if ok else 1)
