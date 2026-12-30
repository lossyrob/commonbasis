"""Check an older writer and a new view against authoritative history in isolation."""
import argparse
from contextlib import closing, nullcontext
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch

from inquiry_cost import basis, client, disposable_server, postgres, upkeep
import upkeep_case
import operations
from test_support import WEST, recovery


def verify(root, old, exe, server):
    backend = "case" if server else "local"
    if server:
        container, settings, _ = server
        postgres(container, "CREATE DATABASE original")
    home = root / "old"
    _, writer, select = client(home, old, server, "original")
    writer("migrate")
    project = writer("project", "create", "turnover")["id"]

    def bind(directory, run):
        dest = run("--project", project, "destination")["destination"]
        return basis.Host(exe, backend, project, dest, journal=directory, reporter="host")

    def read(host, pin):
        args = dict(at=pin)
        raw = basis.handle(host, "read", dict(op="query", sql="SELECT raw FROM events ORDER BY event", **args))
        assert not raw["gaps"]
        answer = host.fresh("startup", pin)
        assert not answer["gaps"] and len(answer["matches"]) == 1
        assert answer["support"]["uses"]["retire"]["goal"]["impact"] == "lost_last"
        uses = upkeep.discover(host, use="switch-west", **args)
        assert not uses["gaps"]
        assert any(item.get("value") and item["value"]["kind"] == "effect" for item in uses["records"])
        return [json.loads(r["raw"]) for r in raw["matches"]], answer, uses

    env = dict(SIMPLEX_HOME=str(home))
    if server:
        env["SIMPLEX_PG_PASSWORD"] = settings["SIMPLEX_PG_PASSWORD"]
    with patch.dict(os.environ, env):
        host = bind(home, writer)
        select(project)
        first = writer("note", "Verify the earlier source.", "--source", "restore/report")
        host.native("rebuild-catalog")
        private = home / "view"
        private.mkdir(mode=0o700)
        with patch.object(upkeep, "clock", return_value=upkeep_case.ACTION["date"]):
            upkeep_case.integrated(host, str(private))
        host.view["author"] = True
        last = writer("note", "Prior client after registration.", "--challenges", first["receipt"])
        pin = host.head()["pin"]
        # Resolve true history through the earlier binary, independently of the new adapter.
        baseline = writer("changes", "--at", pin, "--limit", "500")
        assert not baseline["next_cursor"] and baseline["events"][-1]["receipt"] == last["receipt"]
        expected = read(host, pin)
        assert expected[0] == baseline["events"]
        host.native("rebuild-catalog")
        assert expected == read(host, pin)
        assert writer("changes", "--at", pin, "--limit", "500") == baseline

    other = root / "copy"
    _, run, _ = client(other, exe, server, "recovered")
    if server:
        postgres(container, "ALTER DATABASE original ALLOW_CONNECTIONS false")
        postgres(container, "CREATE DATABASE recovered TEMPLATE original")
        postgres(container, "ALTER DATABASE recovered ALLOW_CONNECTIONS true")
        assert postgres(container, "SELECT datallowconn FROM pg_database WHERE datname='original'").strip() == "f"
    else:
        with closing(sqlite3.connect(home / "simplex.sqlite")) as db, \
                closing(sqlite3.connect(other / "simplex.sqlite")) as target:
            db.backup(target)
    # The private cache, journal and original profile are outside the receiving home.
    home.rename(root / "offline")
    assert not home.exists()
    env["SIMPLEX_HOME"] = str(other)
    with patch.dict(os.environ, env):
        copy = bind(other, run)
        assert copy.destination != host.destination and copy.head()["pin"] == pin
        with TemporaryDirectory(dir=other) as new:
            copy.view = dict(host.view, generation="recovered", directory=new, destination=copy.destination)
            for repeat in (False, True):
                if repeat:
                    copy.native("rebuild-catalog")
                assert copy.native("changes", "--limit", "500", "--at", pin)["events"] == baseline["events"]
                assert read(copy, pin) == expected
        # An insertion on the restored destination tests a different claim.
        # An unchanged private cache cannot stand in for either reconstruction.
        prefix = copy.native("rebuild-catalog")["covered"]
        assert prefix == len(expected[0]) > 0
        old_copy = operations.client(other, old, backend, env.get("SIMPLEX_PG_PASSWORD"))
        args = ["--project", project, "--expect-destination", copy.destination]
        source = "restore/new-control"
        note = "Second monitor may start late. " + upkeep.execution_id(dict(WEST, attempt="2"))
        sent = old_copy(*args, "note", note, "--source", source, "--revision", "r10")
        assert sent["event"] == prefix + 1
        at = copy.head()["pin"]
        history = old_copy(*args, "changes", "--at", at, "--limit", "500")
        assert not history["next_cursor"] and history["events"][:-1] == expected[0]
        report = history["events"][-1]
        assert report["receipt"] == sent["receipt"] and report["finding"]["note"] == note
        scope = recovery("independent")
        scope["objections"] = {sent["receipt"]: [dict(source="monitor", atom="separate")]}
        before = None
        for repeat in (False, True):
            if repeat:
                assert copy.native("rebuild-catalog")["covered"] == sent["event"]
            native = copy.native("catalog", data=dict(at=at, keys=["source:" + source]))
            assert native["cost"]["indexed"] == (sent["event"] if repeat else prefix)
            assert native["cost"]["scanned"] == (0 if repeat else 1)
            assert native["result"]["reports"][0]["receipt"] == report["receipt"]
            assert old_copy(*args, "changes", "--at", at, "--limit", "500") == history
            with TemporaryDirectory(dir=other) as fresh:
                copy.view = dict(copy.view, directory=fresh, queries={"review": dict(
                    scope=scope, sql="SELECT event,receipt,body FROM events WHERE source=:file",
                    params={"file": source})})
                result = basis.handle(copy, "read", dict(op="query", name="review", at=at))
                assert not result["gaps"] and result["cost"]["passes"][0]["decoded"] == len(history["events"])
                assert result["matches"] == [dict(event=report["event"], receipt=report["receipt"], body=note)]
                raw = basis.handle(copy, "read", dict(op="query", sql="SELECT raw FROM events ORDER BY event",
                                                      at=at))
                assert [json.loads(r["raw"]) for r in raw["matches"]] == history["events"]
                checks = result["support"]["uses"]
                assert checks["retire"]["goal"]["impact"] == "lost_last"
                assert checks["presence"]["goal"]["impact"] == "survives"
                assert any(r["receipt"] == report["receipt"] and r["withhold"]
                           for r in result["support"]["leads"])
                result.pop("cost")
                if repeat:
                    assert result == before
                before = result
    print(backend, len(expected[0]), "events, old writer, current query and post-use copy verified")
    print(backend, "post-restore event", sent["event"], "verified on two empty views")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("old", type=Path)
    p.add_argument("exe", type=Path)
    p.add_argument("--postgres", action="store_true")
    args = p.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as fixture, TemporaryDirectory() as tmp:
        verify(Path(tmp), args.old.resolve(strict=True), args.exe.resolve(strict=True), fixture)
