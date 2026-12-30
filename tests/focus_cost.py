"""Measure identical completed West investigations. See docs/decision-checks.md."""
import argparse
from contextlib import closing, nullcontext
from copy import copy
import json
import os
import sqlite3
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

from inquiry_cost import basis, client, disposable_server, fill, visits, SQL, WEST, OBJECTION, recovery, upkeep


SOURCES = ["log", "control", "wiring", "monitor"]
QUESTION = "Does a reported isolation issue affect West retirement or either waiver citation?"
QUERY = dict(sql=SQL, params={"id": upkeep.execution_id(WEST)}, key=["event"], proof="west")
BOUND = ("calls", "bytes", "authorization", "planning", "candidates", "decoded", "writes",
         "refresh_steps", "query_steps", "validation_steps", "comparison", "retrieved", "retained",
         "continuity", "continuity_bytes", "original_bytes", "pages")


def size(body):
    return len(basis.encode(body))


def setup(host, directory, origins, mode):
    directory.mkdir(mode=0o700)
    scopes = [dict(recovery(kind), origins=origins) for kind in ("shared", "independent")]
    config = dict(directory=str(directory), actor=host.head()["actor"], project=host.project,
                  destination=host.destination, generation="test", audience="team", grant="full",
                  author=True, queries={"west": dict(sql=SQL, params=QUERY["params"], scope=scopes[0])})
    if mode == "legacy":
        config["queries"]["independent"] = dict(config["queries"]["west"], scope=scopes[1])
    else:
        policy = dict(descriptions={"west": QUESTION}, variants={"west": {"independent": scopes[1]}})
        if mode == "retain":
            policy.update(ttl=3600, budget=4_000_000)
        config.update(focus=policy)
    return config


def packed(program, host, request, role="read", *, error=False):
    # Use the same canonical encoding and the actual zipapp dispatch.
    with TemporaryDirectory(dir=host.journal) as tmp:
        options = []
        for flag, data in (("--view-config", host.view), ("--stewardship-config", host.stewardship)):
            if data:
                path = Path(tmp) / flag
                path.write_bytes(basis.encode(data))
                options.extend([flag, str(path)])
        if host.use_id:
            options.extend(["--use-id", host.use_id])
        call = subprocess.run([sys.executable, "-I", str(program), role, "--client", *host.base,
                               "--journal", host.journal, "--reporter", host.reporter, *options],
                              cwd=tmp, capture_output=True, input=basis.encode(request), timeout=180)
        if error:
            assert call.returncode and not call.stdout
            return
        assert call.returncode == 0 and not call.stderr, call.stderr
        return json.loads(call.stdout)


def prepare(host):
    evidence = recovery()["evidence"]
    originals, origins = {}, {}
    for key, source in evidence["sources"].items():
        claims = {k: r["claims"][key] for k, r in evidence["records"].items() if key in r["claims"]}
        note = basis.encode(dict(source=source, claims=claims)).decode()
        saved = host.leave(note, "drill/" + key, "v1")
        assert saved["delivery"] == "received"
        originals[key] = note
        origins[key] = dict(receipt=saved["receipt"])
    return originals, origins


def measure(host, old, legacy, count, server, baseline, programs, packed_only):
    path = host.journal / "simplex.sqlite"
    container = server[0] if server else None
    fill(path, container, host.project, 0, count)
    originals, origins = prepare(host)
    cases = {}
    for mode in ("legacy", "retain", "no-save"):
        reader = copy(host)
        if mode == "legacy":
            reader.base = [str(old), *host.base[1:]]
        reader.view = setup(reader, host.journal / mode, origins, mode)
        cases[mode] = dict(reader=reader, traffic=size(QUESTION), steps=[], setup=size(reader.view))
    initial = host.head()["pin"]

    def call(mode, command):
        case = cases[mode]
        reader = case["reader"]
        before = monotonic()
        if mode == "legacy" or packed_only:
            answer = packed(legacy if mode == "legacy" else programs, reader, command)
        else:
            answer = basis.handle(reader, "read", command)
        step = dict(op=command["op"], request=size(command), answer=size(answer),
                    ms=round(1000*(monotonic()-before)))
        case["steps"].append(step)
        case["traffic"] += step["request"] + step["answer"]
        if mode != "legacy" and not packed_only:
            data = reader.focus_cost
            step.update({key: data[key] for key in BOUND})
            # Initial import is cold. Compare each warm step independently.
            if len(case["steps"]) > 1:
                ref = baseline.setdefault((mode, len(case["steps"])), step)
                for key in BOUND:
                    assert step[key] <= 2 * ref[key], (mode, count, key, ref, step)
        return answer

    def legacy_read(**args):
        return call("legacy", dict(op="query", **args))

    def args(mode, step):
        if mode == "retain":
            return dict(save=True, request_id=step)
        return dict(query=QUERY)

    # Give the old reader the question names up front. No artificial search burden.
    cases["legacy"]["traffic"] += size(dict(west=QUESTION, variant="independent"))
    legacy_read(sql="SELECT * FROM catalog WHERE name IN ('events','knowledge') ORDER BY name")
    first = legacy_read(**QUERY, save=True)
    assert not first["matches"] and first["at"] == initial
    events = {row["receipt"]: row["event"] for row in first["support"]["leads"]}
    keys = {k: events[origins[k]["receipt"]] for k in SOURCES}
    rows = legacy_read(sql="SELECT event,receipt,source,source_revision,body FROM events "
                           "WHERE event IN (:log,:control,:wiring,:monitor) ORDER BY event",
                       params=keys, at=initial)["matches"]
    assert {r["receipt"]: r["body"] for r in rows} == {origins[k]["receipt"]: originals[k] for k in SOURCES}
    other = legacy_read(**dict(QUERY, proof="independent"), at=initial)
    assert other["support"]["uses"]["retire"]["goal"]["impact"] == "survives"
    prior = first["reading"]
    for mode in ("retain", "no-save"):
        orientation = call(mode, dict(op="orient", clue="west"))
        assert orientation["questions"][0]["name"] == "west"
        answer = call(mode, dict(dict(op="focus", query=QUERY), **args(mode, "first")))
        assert not answer["incomplete"] and answer["at"] == initial and not answer["rows"]
        assert size(answer) <= 4096 and size(answer["brief"]) <= 2048
        cases[mode]["ref"] = answer["ref"]
        expanded = call(mode, dict(op="expand", before=answer["ref"], sources=SOURCES,
                                   uses=["waiver", "retire"], vary="independent",
                                   **({} if mode == "retain" else dict(query=QUERY))))
        for key, entry in originals.items():
            actual = expanded["originals"][key]
            assert actual["status"] == "opened" and actual["receipt"] == origins[key]["receipt"]
            assert actual["note"] == entry and actual["source"] == "drill/" + key and actual["revision"] == "v1"
        assert len(cases[mode]["steps"]) == 3
        assert expanded["variation"]["selected"]["retire"]["goal"]["impact"] == "survives"
        assert expanded["selected"]["waiver"]["citations"]["first"]["impact"] == "survives"

    for tail in (0, 501):
        if tail:
            fill(path, container, host.project, count+4, 500)
            assert host.dispatch(upkeep.finding(OBJECTION))["event"] == count+4+tail
            if not packed_only:
                # Discard the second page on the native route before the
                # measured success. Count the extra work independently.
                reader = cases["retain"]["reader"]
                command = dict(op="refresh-focus", before=cases["retain"]["ref"], **args("retain", "changed"))
                read_page = reader.native

                def interrupt(*params, **kw):
                    if params[0] == "changes" and "--cursor" in params:
                        raise InterruptedError("test interruption")
                    return read_page(*params, **kw)

                start = monotonic()
                with patch.object(reader, "native", interrupt):
                    try:
                        basis.handle(reader, "read", command)
                        raise AssertionError("accepted a partial interval")
                    except ValueError as exc:
                        assert isinstance(exc.__cause__, InterruptedError)
                        print(json.dumps(dict(count=count, interrupted=size(command)+len(str(exc).encode()),
                                              native_bytes=reader.focus_cost["bytes"], calls=reader.focus_cost["calls"],
                                              ms=round(1000*(monotonic()-start)))), flush=True)
                with closing(sqlite3.connect(Path(reader.view["directory"])/"facts.sqlite")) as db:
                    assert db.execute("SELECT pin FROM _state").fetchone() == (initial,)
        expected = legacy_read(**QUERY, before=prior, save=True)
        prior = expected["reading"]
        assert len(expected["matches"]) == int(bool(tail))
        effect = "lost_last" if tail else "survives"
        assert expected["support"]["uses"]["retire"]["goal"]["impact"] == effect
        for mode in ("retain", "no-save"):
            state = cases[mode]
            result = call(mode, dict(op="refresh-focus", before=state["ref"],
                                     **args(mode, "changed" if tail else "quiet")))
            assert result["at"] == expected["at"] and result["rows"] == len(expected["matches"])
            assert not result["incomplete"] and size(result["brief"]) <= 2048
            assert "retire" in result["obligations"][effect]["goal"]
            assert ["waiver", "first"] in result["obligations"][effect]["citation"]
            assert ["waiver", "second"] in result["obligations"][effect]["citation"]
            state["ref"] = result["ref"]
            state["parent"] = size(result["brief"])
        # Repeat native read plans. Also check the old last-row probe independently.
        for start, width in ((count+4, tail), (count+3, 1)):
            rows, _ = visits(path, container, host.project, start, width)
            ref = baseline.setdefault(("native", width), rows)
            assert rows <= 2*ref
            print(json.dumps(dict(count=count, width=width, probe_rows=rows)), flush=True)
    saved_ref, retained_reader = cases["retain"]["ref"], cases["retain"]["reader"]
    cases["legacy"]["parent"] = cases["retain"]["parent"]
    for mode, state in cases.items():
        reader = state.pop("reader")
        state.pop("ref", None)
        state["traffic"] += state["parent"]
        state["storage"] = sum(p.stat().st_size for p in Path(reader.view["directory"]).iterdir() if p.is_file())
        print(json.dumps(dict(count=count, mode=mode, **state)), flush=True)
        if mode != "legacy":
            assert len(state["steps"]) == 5
            assert state["traffic"] * 2 <= cases["legacy"]["traffic"]
    if not packed_only:
        reader = retained_reader
        recovered = basis.handle(reader, "read", dict(command, retry=True))
        assert recovered["ref"] == saved_ref
        print(json.dumps(dict(count=count, redelivery=size(dict(command, retry=True))+size(recovered),
                              native_bytes=reader.focus_cost["bytes"], calls=reader.focus_cost["calls"])), flush=True)
    assert not (host.journal / "no-save" / "focus.sqlite").exists()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("old", type=Path, help="ee3e7e76 client")
    p.add_argument("legacy", type=Path, help="ee3e7e76 packed reader")
    p.add_argument("exe", type=Path)
    p.add_argument("--small", action="store_true")
    p.add_argument("--postgres", action="store_true")
    p.add_argument("--packed", action="store_true", help="repeat through the zipapp, without host-only meters")
    args = p.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as server, TemporaryDirectory() as tmp:
        program = Path(tmp) / "new.pyz"
        basis.pack(program)
        baseline = {}
        for count in ([1000] if args.small else [1000, 10000, 100000]):
            home = Path(tmp) / str(count)
            env = dict(SIMPLEX_HOME=str(home))
            if server:
                env["SIMPLEX_PG_PASSWORD"] = server[1]["SIMPLEX_PG_PASSWORD"]
            with patch.dict(os.environ, env):
                exe = args.exe.resolve(strict=True)
                _, run, _ = client(home, exe, server, "postgres")
                run("migrate")
                project = run("project", "create", "west-" + str(count))["id"]
                dest = run("--project", project, "destination")["destination"]
                host = basis.Host(exe, "case" if server else "local", project, dest, journal=home)
                measure(host, args.old.resolve(strict=True), args.legacy.resolve(strict=True), count,
                        server, baseline, program, args.packed)


if __name__ == "__main__":
    main()
