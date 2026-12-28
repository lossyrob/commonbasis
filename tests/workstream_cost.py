"""Compare two standalone clients on identical disposable workstream snapshots."""

import argparse
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
import time
import uuid

from postgres import disposable_server

SOURCE = "src/store/workstream.rs"
METHOD = 'caf\u00e9 "method"\\run_%.rs'


def client(home, exe, server, database):
    home.mkdir()
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("SIMPLEX_", "COMMONBASIS_", "CODEX_"))}
    env.update(SIMPLEX_HOME=str(home), SIMPLEX_BACKEND="local")
    scope = []

    def call(*args, capture=False):
        settings = env if capture else dict(env, COMMONBASIS_ACTIVITY="off")
        start = time.perf_counter_ns()
        p = subprocess.run([exe, *scope, *args], cwd=home, env=settings, capture_output=True,
                           timeout=60, check=True)
        ms = (time.perf_counter_ns() - start) / 1e6
        assert b"activity unavailable" not in p.stderr, args
        return p.stdout, round(ms, 3)

    def run(*args):
        return json.loads(call(*args)[0])

    if server:
        _, settings, ca = server
        url = settings["SIMPLEX_TEST_PG_URL"].rsplit("/", 1)[0]
        run("backend", "add", "case", "--postgres", f"{url}/{database}", "--ca-cert", ca)
        env.update(SIMPLEX_BACKEND="case", SIMPLEX_PG_PASSWORD=settings["SIMPLEX_PG_PASSWORD"])

    def select(project):
        dest = run("--project", project, "destination")["destination"]
        scope.extend(["--project", project, "--expect-destination", dest, "--session", "cost"])

    return call, run, select


def seed(home, exe, server, case):
    _, run, select = client(home, exe, server, "seed_" + case)
    assert run("migrate")["schema"] == 4
    project = run("project", "create", "return")["id"]
    select(project)
    path = home / "entry.json"
    event = revision = 0

    def pin():
        return f"at:{project}:{revision}:{event}"

    def note(source, text, *args):
        nonlocal event
        row = run("note", text, "--source", source, *args)
        event = row["event"]
        return row["receipt"]

    def publish(receipt, claim):
        nonlocal event, revision
        text = {"decision": "Retain both reports", "method": "Use the reference"}.get(claim, "Unrelated check")
        path.write_text(json.dumps(dict(
            project=project, base=revision,
            claim=dict(id=claim, kind="decision", text=text, scope="local"),
            holds="Keep history", reason="Preserve the comparison", unknown="Other uses",
            next="Inspect evidence",
            inputs=[dict(receipt=receipt, disposition="incorporated", reason=text)],
            evidence=[dict(source="policy.md", revision=str(revision + 1), passage=text,
                           sha256="auto")])), encoding="utf-8")
        pub = run("publish", path, "--digest", run("preview", path)["digest"])
        revision, event = pub["revision"], pub["event"]

    def record(kind, source, **fields):
        nonlocal event
        path.write_text(json.dumps(dict(source=source, revision="v1", basis=pin(),
            entry=dict(by="maintainer", reason="Compare against original evidence",
                       action=dict(kind=kind, **fields)))), encoding="utf-8")
        row = run("workstream", "--record", path, "--request", str(uuid.uuid4()))
        event = row["event"]
        return event, row["receipt"]

    def check(key="method", **fields):
        return dict(id=key, consumer="maintainer", outcome="Keep both results",
                    verify="Inspect the original", **fields)

    def proposal(source, checks, **fields):
        return record("proposal", source, intent="Compare", checks=checks, **fields)[0]

    def adopt(p):
        return record("adopt", "issue/1", proposal=p, discretion="Local only",
                      escalate="Ask before deployment")[0]

    def assess(p, **fields):
        return record("assess", "report", proposal=p, check="method", state="observed",
                      next="Check scope", **fields)

    if case == "decision":
        for i in range(60):
            publish(note("other", "Irrelevant"), f"else-{i}")
        method = note(METHOD, "Use the reference")
        publish(method, "method")
        for _ in range(5):
            note("unrelated", "Another note")
        _, receipt = record("proposal", SOURCE, intent="Compare", checks=[check(claims=["method"])])
        assert event == 128
        for _ in range(10):
            note("unrelated", "Another note")
        publish(receipt, "decision")
        assert (revision, event) == (62, 139)
        page = run("context", "--source", SOURCE, "--explain", "--at", pin())
        assert not page["reviewed_ids"] and [m["event"] for m in page["matches"]] == [128]
        assert page["explanation"]["tracked_inputs"][receipt]["selected_at"] == {"decision": 62}
    elif case == "wide":
        prior = None
        for _ in range(4):
            prior = proposal(SOURCE, [check(f"check-{k:03}") for k in range(256)], revises=prior)
    else:
        p = proposal(SOURCE, [check()])
        if case == "long":
            for _ in range(150):
                assess(p)
        elif case == "fan":
            assess(p)
            for i in range(64):
                link = dict(proposal=p, check="method", reason="Compare", relies=i % 2 == 0)
                consumer = proposal(f"consumer-{i}", [check(uses=[link])])
                if i == 0:
                    adopt(consumer)
        else:
            record("accept", "team", adoption=adopt(p), scope="Local only")
            first, _ = assess(p)
            _, receipt = assess(p, replaces=first)
            note("reply", "Wrong version", "--challenges", receipt)
            bad = note("bad", "commonbasis:workstream:v1\ninvalid")
            note("bad", "Discard", "--withdraws", bad)
            if case == "noise":
                for i in range(1000):
                    receipt = note(f"elsewhere/{i}", "Unrelated")
                    if i < 62:
                        publish(receipt, f"other-{i}")

    page = run("workstream", "--source", SOURCE)
    assert page["pin"] == pin()
    target = method if case == "decision" else page["entries"][0]["receipt"]
    note("reply", "Later correction", "--challenges", target)
    assert page == run("workstream", "--source", SOURCE, "--at", page["pin"])
    assert not run("activity")["attempts"]
    return project, page


def pg(server, db, sql):
    return subprocess.check_output(["docker", "exec", server[0], "psql", "-U", "postgres",
                                    "-d", db, "-At", "-v", "ON_ERROR_STOP=1", "-c", sql], text=True)


def sizes(server, db, file):
    if server:
        row = pg(server, db, """
            SELECT (SELECT coalesce(sum(octet_length(detail)),0) FROM simplex_activity),
                   sum(pg_total_relation_size(oid))
            FROM pg_class WHERE relname LIKE 'simplex_activity%' AND relkind='r'""")
        return list(map(int, row.split("|")))
    with closing(sqlite3.connect(file)) as conn:
        detail, = conn.execute("SELECT coalesce(sum(length(cast(detail AS blob))),0) FROM simplex_activity").fetchone()
    return [detail, file.stat().st_size]


def routes(case, pin):
    at = ["--at", pin]
    yield case if case != "decision" else "plan", [["workstream", "--source", SOURCE, *at]]
    if case == "decision":
        explain = ["context", "--source", SOURCE, "--explain", *at]
        yield "decision", [explain]
        yield "publication", [explain, ["history", "--after-revision", "61", "--limit", "1", *at]]


def check_route(run, original):
    at = ["--at", original["pin"]]
    assert original["matched"] == [128] and list(original["records"]) == ["method"]
    assert not original["checks"]["128"]["method"]["reconsider"]
    assert run("workstream", "--source", METHOD, *at)["matched"] == [128]
    assert not run("workstream", "--source", METHOD.replace("_%", "X7"), *at)["entries"]
    assert run("workstream", "--source", METHOD)["checks"]["128"]["method"]["reconsider"] == [
        {"claim": "method"}]
    assert run("workstream", "--source", SOURCE, *at) == original


def compare_case(root, builds, versions, server, repeats, case):
    start = time.perf_counter()
    seed_db = "seed_" + case
    if server:
        pg(server, "postgres", f"CREATE DATABASE {seed_db}")
    project, original = seed(root / case, builds[0], server, case)
    setup = time.perf_counter() - start
    for route, commands in routes(case, original["pin"]):
        trials = []
        for i, exe in enumerate(builds):
            db = f"trial_{route}_{i}"
            home = root / db
            file = home / "simplex.sqlite"
            if server:
                pg(server, "postgres", f"CREATE DATABASE {db} TEMPLATE {seed_db}")
            call, run, select = client(home, exe, server, db)
            if not server:
                shutil.copyfile(root / case / "simplex.sqlite", file)
            select(project)
            if case == "decision":
                check_route(run, original)
            if not i:
                expected = [call(*args)[0] for args in commands]
                if route == "publication":
                    pub, = json.loads(expected[-1])["revisions"]
                    assert (pub["revision"], pub["event"]) == (62, 139)
                    assert all(pub[k] for k in ("reviewer", "request", "digest"))
                    assert pub["change"] == json.loads(expected[0])["explanation"]["records"]["decision"]["change"]
                elif route != "decision":
                    assert json.loads(expected[0]) == original
            assert [call(*args)[0] for args in commands] == expected
            trials.append((call, run, db, file, sizes(server, db, file), {"on": [], "off": []}))
        for n in range(repeats):
            for call, _, _, _, _, times in (trials if n % 2 == 0 else reversed(trials)):
                for mode in (["off", "on"] if n % 2 == 0 else ["on", "off"]):
                    calls = [call(*args, capture=mode == "on") for args in commands]
                    assert [raw for raw, _ in calls] == expected
                    times[mode].append([ms for _, ms in calls])
        for i, (_, run, db, file, before, times) in enumerate(trials):
            after = sizes(server, db, file)
            attempts = run("activity", "--limit", "500")["attempts"]
            assert len(attempts) == repeats * len(commands)
            for row, raw in zip(attempts, expected * repeats):
                assert row["json_sha256"] == sha256(raw[:-1]).hexdigest()
                assert row["bytes"] == len(raw) and row["pin"] == original["pin"]
            results = [a["result"] for a in attempts]
            if not i:
                baseline = results
            assert results == baseline
            print(json.dumps(dict(case=route, client=i, version=versions[i],
                                  setup_s=setup, stdout_bytes=list(map(len, expected)),
                                  detail_bytes=after[0]-before[0], growth_bytes=after[1]-before[1],
                                  ms=times)), flush=True)


def compare(root, builds, server, repeats):
    versions = []
    for i, exe in enumerate(builds):
        _, run, _ = client(root / f"client_{i}", exe, None, None)
        version = run("version")
        assert version["build"] == sha256(exe.read_bytes()).hexdigest()
        assert version["schema"] == 4 and version["install"] is None
        versions.append(version)
    for case in ("decision", "small", "noise", "fan", "wide", "long"):
        compare_case(root, builds, versions, server, repeats, case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--postgres", action="store_true", help="Use disposable PostgreSQL 16 via Docker")
    parser.add_argument("--repeats", type=int, default=16)
    args = parser.parse_args()
    if not __debug__ or not 1 <= args.repeats <= 100:
        parser.error("enable assertions and use 1 to 100 repeats")
    builds = [exe.resolve(strict=True) for exe in (args.baseline, args.candidate)]
    with tempfile.TemporaryDirectory() as tmp:
        if args.postgres:
            with disposable_server() as (container, settings, ca):
                compare(Path(tmp), builds, (container, settings, ca), args.repeats)
        else:
            compare(Path(tmp), builds, None, args.repeats)
