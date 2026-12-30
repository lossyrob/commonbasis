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
    print(backend, len(expected[0]), "events, old writer, current query and post-use copy verified")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("old", type=Path)
    p.add_argument("exe", type=Path)
    p.add_argument("--postgres", action="store_true")
    args = p.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as fixture, TemporaryDirectory() as tmp:
        verify(Path(tmp), args.old.resolve(strict=True), args.exe.resolve(strict=True), fixture)
