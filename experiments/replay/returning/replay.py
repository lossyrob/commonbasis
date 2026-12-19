"""Replay two research handoffs with a trusted, local Simplex CLI and SQLite.

Use --views to also check project views on builds that implement them.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


# Computed separately from PR #94 at 6e1cf73 and the period 3 inbox capture.
# The submitted paths and the archive map can otherwise change together.
HANDOFF = "68a77a7f8a715f7f51b5a6013a55b0cefe1051dfaf0866536218839106a76ee4"
RETURN = "174e7b5570e592131e86d902fe7e24de2c9c40ed79f1e54e220519ced3711938"
ARCHIVE = Path(__file__).resolve().parent / "records"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate field in research case")
    return obj


def pinned(file, expected):
    record = json.loads(file.read_bytes(), object_pairs_hook=unique)
    data = json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
    require(sha256(data).hexdigest() == expected, f"not the pinned research case: {file.name}")
    return record


def check_source(row, file):
    require(not file.is_symlink() and file.is_file(), f"missing or linked source: {file}")
    require(sha256(file.read_bytes()).hexdigest() == row["source_revision"],
            f"source digest mismatch: {row['source']}")


def inputs(intake):
    root = intake.resolve() / "records"
    case = pinned(root / "client.json", HANDOFF)
    for row in case["items"]:
        check_source(row, root / case["archive_paths"][row["source"]])
    record = pinned(ARCHIVE / "events.json", RETURN)
    events, paths = record["items"], record["archive_paths"]
    roots = {"intake": root.parent, "returning": ARCHIVE.parent}
    require(set(paths) == {e["source"] for e in events}, "missing source translation")
    for row in events:
        folder, name = paths[row["source"]].split("/", 1)
        check_source(row, roots[folder] / name)
    return case, events


class Project:
    def __init__(self, run, name, build):
        self.build = build
        self.run = run
        self.id = run("project", "create", name)["id"]
        self.rows = {}

    def call(self, *args, raw=False):
        return self.run("--project", self.id, *args, raw=raw)

    def submit(self, row):
        flags = []
        relation = None
        if row["relation"]:
            ((kind, target),) = row["relation"].items()
            prior = self.rows[target]["receipt"]
            relation = {kind: prior}
            flags = ["--" + kind, prior]
        result = self.call("note", "--source=" + row["source"],
                           "--revision=" + row["source_revision"], *flags, "--", row["note"])
        event = row["event"]
        expected = {key: row[key] for key in ("note", "source", "source_revision")}
        expected["relation"] = relation
        require(result["client_build"] == self.build, f"client build changed at event {event}")
        require(result["event"] == event and result["project"] == self.id
                and result["state"] == row["state"] == "pending" and result["finding"] == expected,
                f"receipt mismatch at event {event}")
        receipt = result["receipt"]
        require(receipt and all(r["receipt"] != receipt for r in self.rows.values()),
                f"missing or reused receipt ID at event {event}")
        self.rows[event] = {k: v for k, v in result.items() if k != "format"}

    def receipt(self, event):
        raw = self.call("receipt", self.rows[event]["receipt"], raw=True)
        require(json.loads(raw) == dict(self.rows[event], format=1), f"changed receipt {event}")
        return raw

    def scan(self, expected, *args):
        page = self.call("inbox", *args)
        rows = page["receipts"]
        result = dict(events=[row["event"] for row in rows], through=page["through"],
                      more=page["next_cursor"] is not None)
        require(page["project"] == self.id and result == expected, f"inbox {args}: {result}")
        require(rows == [self.rows[n] for n in expected["events"]], f"inbox {args}: receipt drift")
        return page["next_cursor"]

    def view(self, through, standalone, groups, *args, more=False):
        page = self.call(*args)
        threads = [dict(original=self.rows[group[0]], replies=[self.rows[i] for i in group[1:]])
                   for group in groups]
        require(page["project"] == self.id and page["through"] == through
                and page["unlinked_pending"] == standalone and page["threads"] == threads
                and (page["next_cursor"] is not None) == more,
                f"view {args}: expected groups {groups} through {through}, {standalone} standalone")
        return page["next_cursor"]


def challenge(project, case, views):
    a, b, c = case["items"]
    scans = case["scans"]
    project.submit(a)
    project.submit(b)
    before = project.receipt(1)
    cursor = project.scan(scans["page"], "--limit", "1")
    project.submit(c)
    require(before == project.receipt(1), "original lookup bytes changed")
    project.scan(scans["rest"], "--cursor", cursor)
    project.scan(scans["delta"], "--after", str(scans["page"]["through"]))
    project.scan(scans["all"])
    if views:
        project.view(3, 1, [[1, 3], [2]])
    return dict(archive_build=case["build"]["commit"], scans=scans, original_unchanged=True)


def handoff(project, events, views):
    for row in events[:3]:
        project.submit(row)
    planner = project.rows[2]["receipt"]
    before = project.receipt(2)
    if views:
        project.view(3, 1, [[2]], "view", planner)
        cursor = project.view(3, 1, [[1, 3]], "view", "--limit", "1", more=True)
    project.submit(events[3])
    require(before == project.receipt(2), "planning lookup bytes changed")
    if views:
        project.view(3, 1, [[2]], "view", "--cursor", cursor)
        project.view(4, 0, [[2, 4]], "view", planner)
        project.view(4, 0, [[2, 4], [1, 3]])
        older = project.view(4, 0, [[2, 4]], "view", "--limit", "1", more=True)
    # The planning view was current through 3 but had never shown event 3.
    results = {}
    for start, expected in [(2, [3, 4]), (3, [4])]:
        project.scan(dict(through=4, events=expected, more=False), "--after", str(start))
        results[f"after_{start}"] = expected
    # A person explicitly carried the qualification to the other thread.
    project.submit(events[4])
    project.scan(dict(through=5, events=[5], more=False), "--after", "4")
    require(before == project.receipt(2), "original lookup bytes changed after relay")
    if views:
        project.view(5, 0, [[2, 4, 5]], "view", planner)
        project.view(4, 0, [[1, 3]], "view", "--cursor", older)
    results["after_relay"] = [5]
    return results


def client(binary, tmp, run_id):
    binary = binary.resolve(strict=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("SIMPLEX_")}
    env.update(SIMPLEX_HOME=str(tmp), SIMPLEX_BACKEND="local", SIMPLEX_RUN=run_id)

    def run(*args, raw=False):
        done = subprocess.run([str(binary), *args], env=env, cwd=tmp,
                              capture_output=True, timeout=30)
        command = args[2:] if args[0] == "--project" else args
        cmd = command[0] if command else "project view"
        require(done.returncode == 0, f"{cmd} failed: {done.stderr.decode(errors='replace')}")
        result = json.loads(done.stdout)
        require(isinstance(result, dict) and result.get("format") == 1,
                f"{cmd} did not return a format-1 JSON object")
        return done.stdout if raw else result

    return run


def replay(intake, binary, views=False):
    case, events = inputs(intake)
    with TemporaryDirectory() as tmp:
        run = client(binary, tmp, "replay")
        version = run("version")
        build = version["build"]
        require(isinstance(build, str) and build, "missing build identity")
        return dict(tested_build=version, checked_views=views,
                    challenge=challenge(Project(run, "challenge", build), case, views),
                    handoff=handoff(Project(run, "handoff", build), events, views))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intake", type=Path)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--views", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(replay(args.intake, args.binary, args.views), indent=2))
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Replay failed: {error}\n")
