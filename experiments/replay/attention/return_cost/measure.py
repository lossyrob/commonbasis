"""Compare four readers with an explicitly supplied #121 CLI and disposable fixtures."""
import argparse
import json
from pathlib import Path
import random
import string
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import uuid

from .reader import base, recover

ROOT = Path(__file__).resolve().parent


class Session:
    def __init__(self, tmp, lab, binary):
        self.home = Path(tmp)
        self.env = {"HOME": tmp, "SIMPLEX_HOME": tmp, "TMPDIR": tmp}
        self.calls = []
        self.args = [binary]
        if lab:
            self.env["SIMPLEX_PG_PASSWORD"] = lab[1]["SIMPLEX_PG_PASSWORD"]
            self("backend", "add", "test", "--postgres", lab[1]["SIMPLEX_TEST_PG_URL"],
                 "--ca-cert", lab[2])
            self.args.extend(["--backend", "test"])
            self("migrate")
        else:
            self.args.extend(["--backend", "local"])
        self.version = self("version")
        if self.version["schema"] != 4:
            raise ValueError("unexpected build")
        self.project = self("project", "create", "cost-" + uuid.uuid4().hex[:12])["id"]
        self.args.extend(["--project", self.project])
        self.args.extend(["--expect-destination", self("destination")["destination"]])
        self.head = 0

    def __call__(self, *args):
        raw = subprocess.check_output(self.args + list(args), cwd=self.home, env=self.env,
                                      stderr=subprocess.PIPE, timeout=60)
        self.calls.append((args[0], len(raw)))
        return json.loads(raw)

    def change(self, name, kind="proof", targets=(), receipt=None, text=None):
        if not receipt:
            receipt = self("note", name)["receipt"]
        claim = {"id": name, "kind": kind, "text": text or name, "scope": "fixture"}
        if targets:
            claim["links"] = [{"kind": "depends_on", "target": target, "revision": revision,
                               "reason": "Use this version"} for target, revision in targets]
        return {"project": self.project, "claim": claim,
                "inputs": [{"receipt": receipt, "disposition": "incorporated", "reason": "checked"}],
                "evidence": [{"source": name, "revision": "1", "passage": name, "sha256": "auto"}],
                "reason": "Checked", "holds": "Tested", "unknown": "Deployment", "next": "Recheck"}

    def publish(self, *changes):
        for i, change in enumerate(changes):
            change["base"] = self.head + i
        path = self.home / "changes.json"
        path.write_text(json.dumps(changes), encoding="utf-8")
        digest = self("preview-set", path)["digest"]
        self("publish-set", path, "--digest", digest)
        self.head += len(changes)

    def view(self):
        return self("view", "--limit", "1")


class Pages:
    """Read one backward block per miss. Store just the returned records at one pin."""
    def __init__(self, cli, size):
        self.cli, self.size = cli, size
        self.by_rev = {}

    def __call__(self, *args):
        if args[0] != "history" or args[3:5] != ("--limit", "1"):
            return self.cli(*args)
        rev = int(args[2]) + 1
        pin = args[6]
        if (rev, pin) not in self.by_rev:
            start = max(0, rev - self.size)
            page = self.cli("history", "--after-revision", str(start), "--limit",
                            str(rev - start), "--at", pin)
            rows = page["revisions"]
            if (page["after_revision"] != start or page["pin"] != pin or
                    len(rows) != rev - start or
                    [r["revision"] for r in rows] != list(range(start + 1, rev + 1))):
                raise ValueError("short or misdirected prefetch")
            for row in rows:
                self.by_rev[row["revision"], pin] = (page, row)
        page, row = self.by_rev[rev, pin]
        return dict(page, after_revision=rev - 1, revisions=[row])


def compare(cli, before, label, repeat):
    editions = ["full", "one", "eight", "thirtytwo"]
    trials = []
    sizes = {"eight": 8, "thirtytwo": 32}
    reference = None
    for i in range(repeat):
        order = editions[i % 4:] + editions[:i % 4]
        for how in order:
            sample = len(cli.calls)
            start = monotonic()
            reader = base.recover if how == "full" else recover
            read = Pages(cli, sizes[how]) if how in sizes else cli
            result = reader(read, before)
            seconds = monotonic() - start
            if reference is None:
                reference = result
            if result != reference:
                raise ValueError("incompatible objects " + how)
            calls = cli.calls[sample:]
            trials.append([how, len(calls), sum(c[1] for c in calls), round(seconds, 5)])
    return {"phase": label, "trials": trials, "old": len(reference["focus"]["earlier"]),
            "pending": len(reference["pending"]), "events": len(reference["events"])}


def run(case, lab, binary, repeat=4):
    gaps, depth, count, ballast = case
    with TemporaryDirectory() as tmp:
        cli = Session(tmp, lab, binary)
        t0 = monotonic()
        seed = cli("note", "Verification queue")["receipt"]
        # Reusing one observation and the same claim keeps the current view small.

        def noise(n):
            for _ in range(n):
                cli.publish(cli.change("background", receipt=seed, text="Review %d" % cli.head))

        noise(ballast)
        targets = []
        for lane in range(count):
            target = []
            for j in range(depth):
                noise(gaps)
                key = "step%d-%d" % (lane, j % 2)
                cli.publish(cli.change(key, targets=target))
                target = [(key, cli.head)]
            targets.append(target)
        cli.publish(*(cli.change("plan%d" % i, "work", target)
                      for i, target in enumerate(targets)))
        before = cli.view()
        new = []
        updates = []
        for i, group in enumerate(targets):
            names = ["step%d-%d" % (i, j) for j in range(min(depth, 2))]
            for name in names:
                if name == group[0][0]:
                    updates.append([(name, cli.head + 1 + len(new))])
                new.append(cli.change(name, text="Independent"))
        cli.publish(*new)
        cli("note", "Untriaged permit")

        def metrics():
            return [len(cli.calls), sum(n for _, n in cli.calls)]

        setup = metrics()
        result = [compare(cli, before, "new", repeat), compare(cli, cli.view(), "unchanged", repeat)]
        cut = cli.view()
        cli.publish(*(cli.change("plan%d" % i, "work", target)
                      for i, target in enumerate(updates)))
        result.append(compare(cli, cut, "adopted", repeat))
        result.append(compare(cli, cli.view(), "settled", repeat))
        return {"case": case, "revision": cli.head, "setup": setup, "reads": result,
                "including_setup": metrics(), "seconds": round(monotonic() - t0, 2)}


CASES = [(0, 1, 1, 0), (0, 4, 1, 0), (0, 12, 1, 0), (0, 12, 1, 128),
         (0, 2, 1, 128), (1, 12, 1, 0), (4, 12, 1, 0), (12, 12, 1, 0),
         (0, 4, 6, 0), (2, 4, 6, 0), (0, 12, 4, 0), (1, 12, 4, 0),
         (0, 12, 1, 512), (0, 48, 1, 0), (0, 1, 12, 0), (4, 1, 12, 0)]


SIZES = (1, 128, 512, 1024, 2048, 4096)


def wide(lab, binary, extent):
    with TemporaryDirectory() as tmp:
        cli = Session(tmp, lab, binary)
        rng = random.Random(8751)
        receipt = cli("note", "Desk reports")["receipt"]
        started = monotonic()
        for i in range(1, extent + 1):
            change = cli.change("background", receipt=receipt, text=f"pass {i}")
            change["evidence"][0]["passage"] = "".join(
                rng.choices(string.ascii_lowercase + " ", k=4096))
            cli.publish(change)
            if i not in SIZES:
                continue
            cli.publish(cli.change("proof", receipt=receipt, text="covers slice " + str(i)))
            cli.publish(cli.change("decision", "work", [("proof", cli.head)], receipt=receipt))
            before = cli.view()
            cli.publish(cli.change("proof", receipt=receipt, text="changed " + str(i)))
            updates = [compare(cli, before, "changed", 4)]
            same = cli.view()
            updates.append(compare(cli, same, "unchanged", 4))
            cli.publish(cli.change("decision", "work", [("proof", cli.head)], receipt=receipt))
            updates.append(compare(cli, same, "accepted", 4))
            updates.append(compare(cli, cli.view(), "quiet", 4))
            yield {"size": i, "revision": cli.head, "reads": updates,
                   "elapsed": round(monotonic() - started, 2), "calls": len(cli.calls)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--postgres", action="store_true", help="start a disposable Docker server")
    how = parser.add_mutually_exclusive_group()
    how.add_argument("--case", type=int, choices=range(len(CASES)), default=0)
    how.add_argument("--wide", type=int, choices=SIZES)
    how.add_argument("--all", action="store_true", help="all sixteen chain cases")
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)

    def exercise(lab):
        label = "postgres" if lab else "sqlite"
        cases = CASES if args.all else [CASES[args.case]]
        rows = (wide(lab, binary, args.wide) if args.wide
                else (run(case, lab, binary) for case in cases))
        for row in rows:
            print(json.dumps(dict(backend=label, **row), separators=(",", ":")), flush=True)

    if args.postgres:
        sys.path.insert(0, str(ROOT.parents[3] / "tests"))
        from postgres import disposable_server
        with disposable_server() as server:
            exercise(server)
    else:
        exercise(None)


if __name__ == "__main__":
    main()
