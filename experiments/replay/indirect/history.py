"""Compare the three historical mail audits with response boundaries on a pinned copy."""
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch


def positions(args, messages, result):
    """Count complete delivered headers using request order and character slices."""
    delivered = []
    if args[0] != "read":
        return delivered
    pos = result.index(b"\n") + 1
    if result.endswith(b"\n[truncated]"):
        result = result[:-len(b"\n[truncated]")]
    for arg in args[1:]:
        key, *numbers = arg.split(":")
        if key not in messages or len(numbers) > 2 or not all(
                n.isdigit() and len(n) <= 7 for n in numbers):
            return []
        offset = int(numbers[0]) if numbers else 0
        length = int(numbers[1]) if len(numbers) > 1 else 2600
        body = messages[key]
        header = f"{key} [{offset} of {len(body)}]\n".encode()
        if not result.startswith(header, pos):
            break
        delivered.append(key)
        pos += len(header) + len(body[offset:offset+length].encode()) + 2
    return delivered


def count(module, archive, complete):
    total = Counter(calls=0, read_calls=0, requested=0, delivered=0, recognized=0,
                    extra=0, missed=0, absent_ids=0, undelivered_on_clipped_calls=0)
    original = module.run
    requested, delivered = set(), set()
    session = 0

    def observe(root, args):
        nonlocal session
        if args[0] == "start":
            session += 1
        response = original(root, args)
        data = json.loads((root / "view.json").read_bytes())
        expected = positions(args, data["messages"], response)
        if args[0] == "read":
            requested.update((session, arg.partition(":")[0]) for arg in args[1:])
            total["absent_ids"] += sum(arg.partition(":")[0] not in data["messages"]
                                       for arg in args[1:])
            if response.endswith(b"\n[truncated]"):
                total["undelivered_on_clipped_calls"] += len(args) - 1 - len(expected)
        delivered.update((session, key) for key in expected)
        suffix = r" \[\d+ of \d+\]\n" if complete else r" \[\d+ of"
        recognized = re.findall(r"(?m)^([0-9a-f]{10})" + suffix, response.decode())
        total.update(calls=1, read_calls=int(args[0] == "read"),
                     requested=len(args) - 1 if args[0] == "read" else 0,
                     delivered=len(expected), recognized=len(recognized),
                     extra=sum((Counter(recognized) - Counter(expected)).values()),
                     missed=sum((Counter(expected) - Counter(recognized)).values()))
        return response

    with patch.object(module, "run", observe), redirect_stdout(io.StringIO()):
        module.audit(archive)
    total.update(readers=session, requested_ids=len(requested), delivered_ids=len(delivered),
                 never_opened=len(requested - delivered),
                 affected_readers=len({s for s, _ in requested - delivered}))
    return dict(total)


def check(views, february, issues):
    from .study import source, write

    with TemporaryDirectory() as tmp:
        write(Path(tmp), source())
        args = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--snapshot",
                *(str(Path(p).resolve()) for p in (views, february, issues))]
        result = subprocess.check_output(args, cwd=tmp, timeout=240)
        return json.loads(result)


if __name__ == "__main__":
    if sys.argv[1] == "--snapshot":
        sys.path[:0] = [str(Path.cwd()), str(Path.cwd() / "kafka")]
        from kafka import audit_arrivals, maintenance
        import audit
        print(json.dumps({m.__name__: count(m, Path(path), m == audit_arrivals)
                          for m, path in zip((audit, maintenance, audit_arrivals), sys.argv[2:])}))
    else:
        result = check(*sys.argv[1:])
        print(json.dumps(result, indent=2))
        if result != json.loads(Path(__file__).with_name("mail.json").read_bytes()):
            raise ValueError("Historical delivery counts changed")
