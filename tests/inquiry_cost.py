"""Fixed workload for changes, projection, SELECT and support. Disposable stores only."""
import argparse
from contextlib import closing, nullcontext
import csv
import io
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch
from uuid import UUID

from postgres import disposable_server
from workstream_cost import client

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import basis
import projection
import upkeep
from test_support import WEST, OBJECTION, recovery


SQL = "SELECT event FROM knowledge WHERE execution_id=:id AND kind='objection' ORDER BY event"
QUERY = dict(sql=SQL, params={"id": upkeep.execution_id(WEST)}, key=["event"], scope=recovery())
WIDTH = 500
COUNTERS = ("native", "bytes", "decoded", "writes", "refresh_steps", "query_steps",
            "candidates", "validation_steps", "answer_bytes")


def postgres(container, sql, data=None):
    return subprocess.check_output(["docker", "exec", "-i", container, "psql", "-qAtX",
                                    "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-c", sql],
                                   input=data, text=True)


def fill(path, container, project, old, count, *, finding=None):
    # Bulk-load disposable fixtures only. The inquiry workload uses unrelated
    # notes by default. The design scan supplies matching receipts instead.
    # Later corrections and objections use ordinary product paths.
    columns = "(project_id,id,event,actor,request_id,run_id,client_build,finding,received_under,received_at)"

    def rows():
        for i in range(old+1, old+count+1):
            yield (project, str(UUID(int=i)), i, "fixture", str(UUID(int=i)), "bulk", "seed",
                   json.dumps(finding(i) if finding else {"note": "background", "source": f"file/{i:08d}"}), 0, "2026-01-01 00:00:00")

    advance = f"UPDATE simplex_project SET last_event={old+count} WHERE id='{project}'"
    if container:
        buf = io.StringIO()
        csv.writer(buf).writerows(rows())
        postgres(container, f"COPY simplex_receipt{columns} FROM STDIN CSV", buf.getvalue())
        postgres(container, advance + "; ANALYZE simplex_receipt; ANALYZE simplex_revision;")
    else:
        with closing(sqlite3.connect(path)) as db, db:
            db.executemany(f"INSERT INTO simplex_receipt{columns} VALUES(?,?,?,?,?,?,?,?,?,?)", rows())
            db.execute(advance)


def probes(project, count, tail, container):
    """Repeat data reads with scan instrumentation, including both host head checks."""
    p = "'" + str(UUID(project)) + "'"
    end = count + tail

    def head(at):
        return (f"SELECT revision FROM simplex_revision WHERE project_id={p} "
                f"AND event<={at} ORDER BY event DESC LIMIT 1")

    def init():
        yield "SELECT version,checksum FROM simplex_schema ORDER BY version"
        yield f"SELECT id,name,last_event FROM simplex_project WHERE name={p} OR id={p}"

    for _ in range(2):
        yield from init()
        yield head(end)
    for after in [count] + ([count+WIDTH] if tail > WIDTH else []):
        yield from init()
        yield head(end)
        yield head(after)
        yield " UNION ALL ".join(f"SELECT event FROM simplex_{t} WHERE project_id={p} "
                                 f"AND event IN ({after},{end})" for t in ("receipt", "revision"))
        through = min(after+WIDTH, end)
        if container:
            for table in ("receipt", "revision"):
                yield (f"SELECT r.* FROM generate_series(1::bigint, {through}::bigint - {after}::bigint) s(i) "
                       f"CROSS JOIN LATERAL (SELECT * FROM simplex_{table} "
                       f"WHERE project_id={p} AND event={after}+s.i OFFSET 0) r")
            continue
        yield (f"SELECT * FROM simplex_receipt WHERE project_id={p} "
               f"AND event>{after} AND event<={through} ORDER BY event LIMIT 501")
        yield (f"SELECT * FROM simplex_revision WHERE project_id={p} "
               f"AND event>{after} AND event<={through}")


def visits(path, container, project, count, tail):
    # Count application-table rows visited, including residual filtering and
    # repeated probes. System catalogs, connection setup and B-tree pages are
    # outside this metric. Their elapsed time is in the native timings.
    queries = list(probes(project, count, tail, container))
    total = 0
    plans = set()
    if container:
        raw = postgres(container, ";".join("EXPLAIN (ANALYZE, FORMAT JSON) " + s for s in queries))
        for sql in queries:
            statement, pos = json.JSONDecoder().raw_decode(raw.lstrip())
            raw = raw.lstrip()[pos:]
            queue = [statement[0]["Plan"]]
            for node in queue:
                queue.extend(node.get("Plans", []))
                table = node.get("Relation Name")
                if not table:
                    continue
                kind = node["Node Type"]
                rows = sum(node.get(k, 0) for k in ("Actual Rows", "Rows Removed by Filter",
                                                    "Rows Removed by Index Recheck")) * node["Actual Loops"]
                if table == "simplex_receipt":
                    assert kind != "Seq Scan", (kind, rows, count, sql, node)
                plans.add(table + "/" + kind)
                total += rows
        assert not raw.strip() and plans
    else:
        for sql in queries:
            output = subprocess.check_output(["sqlite3", "-readonly", str(path), ".scanstats on", sql],
                                             text=True, stderr=subprocess.STDOUT)
            assert "QUERY PLAN" in output and "SCAN simplex_receipt" not in output, output[-500:]
            stats = re.findall(r"(SCAN|SEARCH) (simplex_\w+).*?\brows=(\d+)", output)
            assert stats, "requires SQLite shell with ENABLE_STMT_SCANSTATUS"
            for kind, table, rows in stats:
                total += int(rows)
                plans.add(table + "/" + kind)
    return total, sorted(plans)


def exercise(home, exe, count, server):
    container = server[0] if server else None
    _, run, select = client(home, exe, server, "postgres")
    run("migrate")
    project = run("project", "create", f"case-{count}")["id"]
    dest = run("--project", project, "destination")["destination"]
    select(project)
    store = home / "simplex.sqlite"
    directory = home / "view"
    directory.mkdir(mode=0o700)
    host = basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="fixture")
    host.view = dict(directory=str(directory), actor=host.head()["actor"], project=project, destination=dest,
                     generation="test", audience="team", grant="full", queries={"west": QUERY})

    def read():
        return basis.handle(host, "read", {"op": "query", "name": "west"})

    fill(store, container, project, 0, count)
    start = monotonic()
    initial = read()
    print(json.dumps(dict(cold=count, ms=round(1000*(monotonic()-start)),
                          bytes=(directory/"facts.sqlite").stat().st_size,
                          calls=initial["cost"]["calls"])), flush=True)
    assert not initial["matches"] and not initial["gaps"]
    for tail in (0, 501):
        if tail:
            fill(store, container, project, count, WIDTH)
            sent = host.dispatch(upkeep.finding(OBJECTION))
            assert sent["delivery"] == "received" and sent["event"] == count + tail, sent
            native = host.native

            def interrupt(*args, **kwargs):
                if args[0] == "changes" and "--cursor" in args:
                    raise InterruptedError()
                return native(*args, **kwargs)

            with patch.object(host, "native", interrupt):
                try:
                    read()
                    raise AssertionError("accepted a partial page")
                except ValueError as exc:
                    assert isinstance(exc.__cause__, InterruptedError), exc
            with closing(projection.store(directory/"facts.sqlite")) as db:
                assert db.execute("SELECT pin FROM _state").fetchone() == (initial["at"],)

        # Meter host-side validation including lock/metadata, gaps and proof.
        # The refresh handler replaces this callback during the write pass.
        connect = projection.store
        steps = 0

        def progress():
            nonlocal steps
            steps += 1
            return 0

        def meter(path):
            db = connect(path)
            db.set_progress_handler(progress, 1)
            return db

        start = monotonic()
        with patch.object(projection, "store", meter):
            result = read()
        elapsed = round((monotonic()-start)*1000, 2)
        assert not result["gaps"], result["gaps"]
        assert result["matches"] == ([{"event": count + tail}] if tail else [])
        impact = result["support"]["uses"]["retire"]["goal"]["impact"]
        assert impact == ("lost_last" if tail else "survives"), impact
        costs = result["cost"]
        data, = costs["passes"]
        assert not data["rebuild"] and data["pages"] == 1 + bool(tail) and data["decoded"] == tail
        assert costs["calls"] == data["pages"]+2 and steps
        rows, plans = visits(store, container, project, count, tail)
        # Separate, unmetered catalog-reader continuity check on the same feed.
        if tail:
            assert upkeep.interval(host, initial["at"], result["at"]) == tail
        result = dict(count=count, tail=tail, native=rows, plans=plans, validation_steps=steps,
                      answer_bytes=len(basis.encode(result)), bytes=costs["bytes"], ms=elapsed,
                      calls=costs["calls"], **data)
        print(json.dumps(result), flush=True)
        yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--small", action="store_true")
    args = parser.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as server:
        baseline = {}
        for count in ([1000] if args.small else [1000, 10000, 100000]):
            with TemporaryDirectory() as tmp:
                home = Path(tmp) / "home"
                env = dict(SIMPLEX_HOME=str(home))
                if server:
                    env["SIMPLEX_PG_PASSWORD"] = server[1]["SIMPLEX_PG_PASSWORD"]
                with patch.dict(os.environ, env):
                    for result in exercise(home, args.exe.resolve(strict=True), count, server):
                        ref = baseline.setdefault(result["tail"], result)
                        for k in COUNTERS:
                            assert result[k] <= 2*ref[k], (k, ref[k], result[k])


if __name__ == "__main__":
    main()
