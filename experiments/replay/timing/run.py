"""A bounded replay against a private, fresh local backend."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic, sleep, time

TIP = "1311f9ec96f6c3285e1771aa5b374315d0247be3"


def study(repo, binary, output, factor):
    raw = subprocess.check_output(["git", "-C", repo, "log", "--first-parent", "--reverse",
                                   "--format=%ct %H", TIP], text=True)
    commits = [(int(line.split()[0]), line.split()[1]) for line in raw.splitlines()]
    if len(commits) != 88 or commits != sorted(commits, key=lambda pair: pair[0]):
        raise ValueError("wrong or incomplete source history")
    with TemporaryDirectory() as temp, output.open("x", encoding="utf-8") as log:
        def emit(**row):
            print(json.dumps(row, separators=(",", ":")), file=log, flush=True)

        prefix = [str(binary), "--backend", "local"]
        env = {"HOME": temp, "SIMPLEX_HOME": temp}
        costs = []

        def read(*args):
            result = subprocess.run([*prefix, *args], capture_output=True, cwd=temp, env=env,
                                    timeout=30, check=True)
            costs.append(len(result.stdout))
            return json.loads(result.stdout)

        version = read("version")
        project = read("project", "create", "timing")["id"]
        prefix.extend(["--project", project])
        prefix.extend(["--expect-destination", read("destination")["destination"]])
        emit(kind="setup", build=version["commit"], factor=factor, costs=costs, start=time())
        start = monotonic()

        def now():
            return round(monotonic() - start, 5)

        def write(i, sha, due):
            costs.clear()
            text = "Main at " + sha
            key = read("note", text)["receipt"]
            draft = Path(temp) / "read.json"
            draft.write_text(json.dumps({
                "project": project, "base": i - 1,
                "claim": {"id": "main", "text": text, "scope": "Git replay"},
                "inputs": [{"receipt": key, "disposition": "incorporated", "reason": text}],
                "evidence": [{"source": "git", "revision": sha, "passage": text, "sha256": "auto"}],
                "reason": "Received main update", "holds": text, "unknown": "Owner action",
                "next": "Inspect potential consumers",
            }), encoding="utf-8")
            digest = read("preview", draft)["digest"]
            read("publish", draft, "--digest", digest)
            emit(kind="write", i=i, sha=sha, due=due, done=now(), costs=costs)

        positions = dict(fast=0, slow=0, signal=0, hybrid=0)

        def check(reader, reason, i):
            before = positions[reader]
            costs.clear()
            page = read("history", "--after-revision", str(before), "--limit", "100")
            inbox = read("inbox", "--after", str(2 * before), "--at", page["pin"], "--limit", "100")
            rows = page["revisions"]
            events = sorted(row["event"] for row in rows + inbox["receipts"])
            if (page["next_cursor"] or inbox["next_cursor"] or page["pin"] != inbox["pin"] or
                    page["through"] != i * 2 or inbox["through"] != i * 2 or
                    page["project"] != project or inbox["project"] != project or
                    events != list(range(2 * before + 1, 2 * i + 1)) or
                    [row["change"]["claim"]["text"] for row in rows] !=
                    ["Main at " + sha for _, sha in commits[before:i]]):
                raise ValueError("gap or unexpected read")
            emit(kind="read", reader=reader, reason=reason, before=before, i=i,
                 done=now(), costs=costs)
            positions[reader] = i

        # Serial scheduler. After a write, the delivery is either immediate or lost.
        i = 0
        fast = 30
        slow = 300
        end = (commits[-1][0] - commits[0][0]) / factor + 300
        while True:
            due = ((commits[i][0] - commits[0][0]) / factor
                   if i < len(commits) else float("inf"))
            event = min(fast, slow, due)
            if event > end:
                break
            sleep(max(0, event - now()))
            if due == event:
                i += 1
                write(i, commits[i - 1][1], due)
                if i % 8:
                    for name in ("signal", "hybrid"):
                        check(name, "message", i)
            if fast == event:
                check("fast", "timer", i)
                fast += 30
            if slow == event:
                for name in ("slow", "hybrid"):
                    check(name, "timer", i)
                slow += 300
        emit(kind="finish", done=now(), positions=positions)
        for name in positions:
            check(name, "audit", len(commits))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo", type=Path)
    ap.add_argument("binary", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--factor", type=int, default=100)
    args = ap.parse_args()
    if args.factor < 100:
        ap.error("choose 100 or higher")
    study(args.repo, args.binary.resolve(strict=True), args.output, args.factor)
