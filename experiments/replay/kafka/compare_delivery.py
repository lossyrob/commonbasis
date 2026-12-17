"""Opt-in differential replay against the pre-correction studies. Needs local inputs."""
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch


def replay(module, path, *, live):
    original = module.run
    report = io.StringIO()
    calls = []
    totals = Counter()

    def observe(root, args, **options):
        if not live:
            result = original(root, args)
        else:
            from indirect.history import positions

            delivered = options["delivered"]
            start = len(delivered)
            result = original(root, args, **options)
            group = delivered[start:]
            messages = json.loads((root / "view.json").read_bytes())["messages"]
            if [d.key for d in group] != positions(args, messages, result):
                raise ValueError(f"Different heading sequence on {args}")
            for d in group:
                whole = d.start == 0 and d.stop == len(messages[d.key])
                totals["whole" if whole else "partial" if d.stop > d.start else "empty"] += 1
        calls.append([args, sha256(result).hexdigest()])
        return result

    with patch.object(module, "run", observe), redirect_stdout(report):
        module.audit(path)
    return dict(output=report.getvalue(), calls=calls), dict(totals)


def compare(archives):
    from indirect.study import source, write
    from kafka import audit, audit_arrivals, maintenance

    paths = [Path(p).resolve() for p in archives]
    if len(paths) != 3:
        raise ValueError("Supply vote views, February mbox and April/May directory")
    with TemporaryDirectory() as tmp:
        write(Path(tmp), source())
        args = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--snapshot", *paths]
        past = json.loads(subprocess.check_output(args, cwd=tmp, timeout=240))
    for module, path, previous in zip((audit, maintenance, audit_arrivals), paths, past):
        current, totals = replay(module, path, live=True)
        if current["output"] != previous["output"]:
            raise ValueError("Changed audit conclusions in " + module.__name__)
        if current["calls"] != previous["calls"]:
            raise ValueError("Changed calls or response bytes in " + module.__name__)
        print(module.__name__, len(current["calls"]), totals)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--snapshot"]:
        sys.path[:0] = [str(Path.cwd()), str(Path.cwd() / "kafka")]
        from kafka import audit_arrivals, maintenance
        import audit

        print(json.dumps([replay(m, Path(p), live=False)[0] for m, p in zip(
            (audit, maintenance, audit_arrivals), sys.argv[2:])]))
    else:
        compare(sys.argv[1:])
