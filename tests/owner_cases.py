"""Verify the scope of the restored waiver at each cutoff on disposable stores."""

import argparse
from contextlib import closing, nullcontext
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch

from application_case import competing, older, prepare, verify_pair
from focus_cost import basis, client, disposable_server, packed, upkeep
from inquiry_cost import postgres
from stewardship_case import publish
from stewardship_run import MSG, REPORT


def source(host, program):
    case = prepare(host)
    selector = case["selector"]
    pub = publish(host, case)
    grant = host.stewardship["uses"]["waiver"]
    request = dict(use="waiver", current=grant["binding"], name="startup",
                   selection=dict(selector, review=pub["revision"]))
    legacy = packed(program, host, dict(op="return-use", **request), "use")
    typed = packed(program, host, dict(op="return-use", evidence=True, **request), "use")
    assert typed["assessment"] == legacy["assessment"] and typed["draft"] == legacy["draft"]
    verify_pair(typed["checked"])
    report = dict(op="log-return", message=MSG, report=REPORT, previous=legacy["previous"],
                  draft=legacy["draft"], **request)
    assert packed(program, host, report, "use")["event"] == 8
    repeat = packed(program, host, dict(op="return-use", evidence=True, **request), "use")
    assert repeat["hold"] and repeat["repeat"] and repeat["changes"]["inputs"] == []
    withdrawal = publish(host, case, "withdraw")
    command = dict(op="apply-review", name="startup", evidence=True)
    result = packed(program, host, dict(command, review=withdrawal["revision"]))
    assert not result["applied"] and result["catalog"]["blocked_by"] == "withdrawal"
    renewed = publish(host, case)
    assert renewed["event"] == 10
    return case, dict(command, review=renewed["revision"])


def inspect(host, program, command, events):
    """Compare against the native original, independently of catalog and proof output."""
    assert len(events) == 16
    selector = host.view["focus"]["applications"]["startup"]["selector"]
    reg = host.stewardship["uses"]["waiver"]
    selected = dict(selector, review=command["review"])
    answer = None
    for cutoff in (11, 12, 15, 16):
        at = f"at:{host.project}:{events[10]['revision']}:{cutoff}"
        result = packed(program, host, dict(command, at=at))
        status = packed(program, host, dict(op="standing", evidence=True, at=at, **selected))
        catalog = result["catalog"]
        assert status["catalog"] == catalog
        assert catalog["current_authority"] is False
        assert status["effective"] == result["applied"] == (cutoff == 11)
        assert result["historical"] == (cutoff != 16)
        assert catalog["interval"]["checked"] == cutoff - 10
        assert catalog["interval"]["outside_inventory"] == ([16] if cutoff == 16 else [])
        assert len(catalog["approved"]["reached"]) == 4
        reached = catalog["current"]["reached"]
        assert sorted(x["identity"]["event"] for x in reached.values()) == [
            i for i in (1, 2, 3, 4, 12, 13, 14, 15) if i <= cutoff]
        for key, row in reached.items():
            identity = row["identity"]
            original = events[identity["event"] - 1]
            assert identity == dict(project=host.project, destination=host.destination,
                                    generation="restored", actor=original["actor"],
                                    event=original["event"], receipt=original["receipt"],
                                    digest=basis.digest(original["finding"]))
            assert result["accounts"]["reached"][key]["identity"] == identity
            value = upkeep.decode(original)
            for field in ("source", "revision", "passage", "execution", "conditions", "refs", "previous"):
                assert row[field] == value[field]
        if cutoff == 11:
            verify_pair(result)
            assert not catalog["arrivals"]
            continue
        first = catalog["arrivals"][0]
        assert first["kind"] == "membership" and first["event"] == 12
        assert first["receipt"] == events[11]["receipt"]
        assert "term:upkeep:condition:isolation" in first["matched"]
        forks = [c for c in catalog["arrivals"] if c["kind"] == "fork"]
        if cutoff == 12:
            assert not forks and catalog["blocked_by"] == "membership"
        else:
            assert len(forks) == 1 and forks[0]["event"] == 15
            assert forks[0]["anchor"] == events[12]["receipt"]
            assert catalog["blocked_by"] == "contest"
            assert events[15]["receipt"] not in result["accounts"]["reached"]
            if answer:
                assert answer["arrivals"] == catalog["arrivals"]
            answer = catalog
    owner = packed(program, host, dict(op="return-use", selection=selected, current=reg["binding"],
                                       name="startup", use="waiver", evidence=True), "use")
    assert owner["checked"]["catalog"] == answer and not owner["checked"]["applied"]
    return answer


def compare(host, program, events, keyed):
    """A separate saved question. Empty matches cannot establish standing or support."""
    query = dict(host.view["queries"]["west"])
    if keyed:
        query["key"] = ["event"]
    config = dict(host.view["focus"], ttl=3600, budget=4_000_000, history=[])
    with TemporaryDirectory(dir=host.journal) as directory, patch.dict(
            host.view, directory=directory, queries={"west": query}, focus=config):
        first = card = None
        observations = []
        for cut in (11, 12, 15, 16):
            at = f"at:{host.project}:{events[10]['revision']}:{cut}"
            args = dict(op="query", name="west", at=at, save=True)
            if first and keyed:
                args.update(before=first)
            saved = packed(program, host, args)
            assert not saved["matches"] and saved["at"] == at
            replay = packed(program, host, dict(op="replay", reading=saved["reading"]))
            assert replay["support"] == saved["support"] and replay["at"] == at
            if not keyed:
                continue
            focused = dict(query=dict(name="west"), at=at)
            if first:
                focused.update(op="refresh-focus", before=card)
                for axis in ("evidence", "meaning"):
                    assert not any(saved["changes"][axis][k] for k in ("added", "lost", "changed"))
            else:
                focused.update(op="focus", save=True, request_id="first")
            result = packed(program, host, focused)
            if not first:
                first, card = saved["reading"], result["ref"]
            detail = packed(program, host, dict(op="expand", query=dict(name="west"),
                                                before=result["ref"], uses=["waiver", "control"]))
            assert detail["at"] == at and detail["gaps"] == saved["gaps"]
            observations.append((detail["selected"], detail["gaps"]))
        return observations


def run(root, exe, old, server, baseline):
    program = root / "reader.pyz"
    basis.pack(program)
    home, restored = root / "source", root / "restored"
    settings = {}
    if server:
        container, env, _ = server
        settings.update(SIMPLEX_PG_PASSWORD=env["SIMPLEX_PG_PASSWORD"])
        postgres(container, "CREATE DATABASE original")
    _, write, _ = client(home, exe, server, "original")
    _, read, _ = client(restored, exe, server, "restored")
    write("migrate")
    project = write("project", "create", "renewal")["id"]
    backend = "case" if server else "local"
    with patch.dict(os.environ, dict(settings, SIMPLEX_HOME=str(home))):
        dest = write("--project", project, "destination")["destination"]
        host = basis.Host(exe, backend, project, dest, journal=home, reporter="reviewer")
        case, command = source(host, program)
        checkpoint = host.head()["pin"]
        original = host.native("changes", "--at", checkpoint)
        if server:
            postgres(container, "ALTER DATABASE original ALLOW_CONNECTIONS false")
            postgres(container, "CREATE DATABASE restored TEMPLATE original")
            postgres(container, "ALTER DATABASE restored ALLOW_CONNECTIONS true")
            assert postgres(container, "SELECT datallowconn FROM pg_database WHERE datname='original'").strip() == "f"
        else:
            with closing(sqlite3.connect(home/"simplex.sqlite")) as db, \
                    closing(sqlite3.connect(restored/"simplex.sqlite")) as copy:
                db.backup(copy)
        home.rename(root / "offline")
    with patch.dict(os.environ, dict(settings, SIMPLEX_HOME=str(restored))):
        dest = read("--project", project, "destination")["destination"]
        assert dest != host.destination and not home.exists()
        other = basis.Host(exe, backend, project, dest, journal=restored, reporter="new reviewer",
                           use_id=host.use_id)
        other.stewardship = dict(host.stewardship, destination=dest, generation="restored")
        other.view = dict(host.view, destination=dest, generation="restored")
        assert other.native("changes", "--at", checkpoint) == original
        with TemporaryDirectory(dir=restored) as directory, patch.dict(other.view, directory=directory):
            expired = packed(program, other, command)
            assert not expired["applied"] and expired["catalog"]["blocked_by"] == "authority"
            renewed = publish(other, case)
            command.update(review=renewed["revision"])
            assert renewed["event"] == 11
            verify_pair(packed(program, other, command))
        assert other.native("rebuild-catalog")["covered"] == 11
        prior = older(other, old)
        competing(prior)
        assert prior.leave("Earlier client sees a new timing issue.", "control/late", "v3")["event"] == 16
        events = prior.native("changes", "--at", prior.head()["pin"])["events"]
        compare(other, program, events, False)
        checked = compare(other, program, events, True)
        if baseline:
            compare(other, baseline, events, False)
            assert compare(other, baseline, events, True) == checked
        baseline = None
        for rebuilt in (False, True):
            if rebuilt:
                assert other.native("rebuild-catalog")["covered"] == 16
            with TemporaryDirectory(dir=restored) as directory, patch.dict(other.view, directory=directory):
                result = inspect(other, program, command, events)
                if rebuilt:
                    assert result == baseline
                baseline = result
        print(backend, "restored waiver at 11, changed membership at 12, second fork at 15, unrelated at 16")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--old", type=Path, help="Optional earlier writer for events 12–16")
    parser.add_argument("--baseline", type=Path, help="Trusted prior packed host for a matched comparison")
    parser.add_argument("--postgres", action="store_true")
    args = parser.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as server, TemporaryDirectory() as tmp:
        run(Path(tmp), args.client.resolve(strict=True), (args.old or args.client).resolve(strict=True),
            server, args.baseline)
