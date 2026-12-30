"""Two registered waivers, one contested premise and a separate historical return."""
import argparse
from contextlib import closing, nullcontext
from copy import copy, deepcopy
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch

from focus_cost import basis, client, disposable_server, packed, recovery, upkeep
from inquiry_cost import postgres
from stewardship_case import ORIGINAL, READING, seed, publish, preview, approve
import application
import stewardship


def prepare(host):
    case = seed(host)
    scope = recovery("independent")
    scope["population"]["control"] = dict(scope["population"]["waiver"], source="checklist/control")
    scope["checks"]["control"] = deepcopy(scope["checks"]["waiver"])
    treatments = {case["accepted"]: "isolated", case["rival"]: None}
    selector = case["selector"]
    definition = application.definition(scope, selector, treatments)
    host.stewardship["uses"]["waiver"]["mandates"][0]["definition"] = definition
    policy = dict(question="west", selector=selector, treatments=treatments)
    directory = host.journal / "private"
    directory.mkdir(mode=0o700)
    host.view = dict(project=host.project, destination=host.destination, actor=host.head()["actor"],
                     generation="original", directory=str(directory), audience="team", grant="owner",
                     queries={"west": dict(sql="SELECT event FROM events WHERE 0", scope=scope)},
                     focus=dict(applications={"startup": policy}))
    return case


def older(host, old):
    past = copy(host)
    past.base = [str(old), *host.base[1:]]
    past.stewardship = None
    past.use_id = None
    past.view = {k: v for k, v in host.view.items() if k != "focus"}
    return past


def verify_pair(result):
    assert result["applied"] and not result["remaining"], result["reasons"]
    off, on = result["original"], result["under"]
    assert off["control"] == on["control"]
    for k in ("retire", "presence", "seed", "east"):
        assert off[k] == on[k]
    assert off["waiver"]["requires"] == on["waiver"]["requires"]
    assert off["waiver"]["goal"] == on["waiver"]["goal"]
    assert off["waiver"]["citations"]["second"] == on["waiver"]["citations"]["second"]
    assert off["waiver"]["citations"]["first"]["impact"] == "unknown"
    assert on["waiver"]["citations"]["first"]["impact"] == "lost_last"
    assert on["waiver"]["route"]["impact"] == "lost_last"
    assert on["control"]["route"]["impact"] == "unknown"
    assert on["retire"]["goal"]["witnesses"] and on["retire"]["goal"]["impact"] == "unknown"


def competing(host):
    def send(value):
        return upkeep.contribute(host, value)["receipt"]

    obs = dict(ORIGINAL, source="other/log", subjects=["another"])
    original = send(obs)
    reading = dict(obs, refs=[original], **READING)
    anchor = send(reading)
    for choice in ("late", "early"):
        send(dict(reading, previous=anchor, kind="refinement", proposition=choice))


def exercise(host, old, legacy, program):
    case = prepare(host)
    before = host.head()["pin"]
    earlier = older(host, old)
    # An old client must refuse a guarded publication. Send a valid exact
    # preview including a real digest to isolate support for the new flags.
    p = preview(host, case)
    native = host.native

    def old_publish(*args, **kwargs):
        return (earlier.native if args[0] == "publish" else native)(*args, **kwargs)

    with patch.object(host, "native", old_publish):
        result = approve(host, p)
    assert result["delivery"] == "unknown" and host.head()["pin"] == before
    pub = publish(host, case)
    rev = pub["revision"]
    assert stewardship.recover(host, request=result["request"])["delivery"] == "not_published"
    at = host.head()["pin"]
    cmd = dict(op="apply-review", name="startup", review=rev)
    first = packed(program, host, cmd)
    verify_pair(first)
    assert first == basis.handle(host, "read", cmd)
    assert host.head()["pin"] == at
    request = dict(use="waiver", current=host.stewardship["uses"]["waiver"]["binding"],
                   selection=dict(case["selector"], review=rev), name="startup")
    draft = basis.handle(host, "use", dict(op="return-use", **request))
    verify_pair(draft["checked"])
    assert not draft["hold"]
    sent = basis.handle(host, "use", dict(op="log-return", previous=draft["previous"], draft=draft["draft"],
        message=dict(survives="Separate monitor", uncertainty="First timing", check="Repair the citation"),
        report=dict(date="2026-12-30T12:05:00Z", authority=request["current"]["authority"],
                    source="controlled-return", revision="r1", passage="Simulated delivery"), **request))
    assert sent["delivery"] == "received" and not sent["recheck"]
    after = host.head()["pin"]
    quiet = basis.handle(host, "use", dict(op="return-use", **request))
    assert quiet["repeat"] and quiet["hold"] and not quiet["changed"], quiet["changed"]
    assert host.head()["pin"] == after
    with TemporaryDirectory(dir=host.journal) as empty, patch.dict(earlier.view, directory=empty):
        unchanged = packed(legacy, earlier, dict(op="query", name="west", at=at))
        assert unchanged["at"] == at and unchanged["gaps"] == first["gaps"]
        assert unchanged["support"]["uses"]["waiver"]["route"]["impact"] == "unknown"
    with TemporaryDirectory(dir=host.journal) as empty, patch.dict(host.view, directory=empty):
        rebuilt = basis.handle(host, "use", dict(cmd, at=at))
        assert rebuilt["historical"] and first["under"] == rebuilt["under"]
    # Authority to read an ordinary query alone gives no new review authority.
    with patch.object(host, "use_id", "control"):
        packed(program, host, cmd, error=True)
    mapping = host.view["focus"]["applications"]["startup"]["treatments"]
    with patch.dict(mapping, {case["accepted"]: None}):
        packed(program, host, cmd, error=True)
    publish(host, case, "withdraw")
    inactive = basis.handle(host, "read", cmd)
    assert not inactive["applied"] and inactive["reasons"]
    historical = packed(program, host, dict(cmd, at=at))
    verify_pair(historical)
    assert historical["historical"] and historical["under"] == first["under"]
    new = publish(host, case)
    cmd.update(review=new["revision"])
    verify_pair(basis.handle(host, "use", cmd))
    assert host.native("rebuild-catalog")["covered"] == new["event"]
    verify_pair(basis.handle(host, "use", cmd))
    print("Guard refusal, paired result, old reader, withdrawal and reapproval", host.base[2],
          host.cost, flush=True)
    return cmd


def run(root, old, legacy, exe, server):
    program = root / "reader.pyz"
    basis.pack(program)
    env = {}
    if server:
        container, settings, _ = server
        env["SIMPLEX_PG_PASSWORD"] = settings["SIMPLEX_PG_PASSWORD"]
        postgres(container, "CREATE DATABASE original")
    home = root / "source"
    _, writer, _ = client(home, exe, server, "original")
    writer("migrate")
    project = writer("project", "create", "waivers")["id"]
    backend = "case" if server else "local"
    with patch.dict(os.environ, dict(env, SIMPLEX_HOME=str(home))):
        dest = writer("--project", project, "destination")["destination"]
        host = basis.Host(exe, backend, project, dest, journal=home, reporter="operator")
        command = exercise(host, old, legacy, program)
        checkpoint = host.head()["pin"]
        original = older(host, old).native("changes", "--at", checkpoint)
        assert not original["next_cursor"]
        restored = root / "copy"
        _, reader, _ = client(restored, exe, server, "restored")
        if server:
            postgres(container, "ALTER DATABASE original ALLOW_CONNECTIONS false")
            postgres(container, "CREATE DATABASE restored TEMPLATE original")
            postgres(container, "ALTER DATABASE restored ALLOW_CONNECTIONS true")
            assert postgres(container, "SELECT datallowconn FROM pg_database WHERE datname='original'").strip() == "f"
        else:
            with closing(sqlite3.connect(home/"simplex.sqlite")) as source, \
                    closing(sqlite3.connect(restored/"simplex.sqlite")) as target:
                source.backup(target)
        home.rename(root/"offline")
    with patch.dict(os.environ, dict(env, SIMPLEX_HOME=str(restored))):
        dest = reader("--project", project, "destination")["destination"]
        assert dest != host.destination and not home.exists()
        other = basis.Host(exe, backend, project, dest, journal=restored, reporter="successor",
                           use_id=host.use_id)
        # Reauthorizing access to the restored store cannot transplant a ruling.
        other.stewardship = dict(host.stewardship, destination=dest, generation="restored")
        other.view = dict(host.view, destination=dest, generation="restored")
        prior = older(other, old)
        assert prior.native("changes", "--at", checkpoint) == original
        with TemporaryDirectory(dir=restored) as view, patch.dict(other.view, directory=view):
            assert not packed(program, other, command)["applied"]
            # Require a new preview and authorized publication on this destination.
            which = other.view["focus"]["applications"]["startup"]["selector"]
            terms = stewardship.decode(original["events"][-1])
            spec = {**which, **{k: terms[k] for k in ("proposal", "branches", "grounds", "unknown", "next", "until")}}
            renewed = publish(other, dict(review=spec))
            command.update(review=renewed["revision"])
            verify_pair(packed(program, other, command))
        prefix = other.native("rebuild-catalog")["covered"]
        competing(prior)
        tail = prior.leave("Earlier client sees a new timing issue.", "control/late", "v3")
        assert tail["event"] > prefix
        pin = other.head()["pin"]
        expected = prior.native("changes", "--at", pin)
        assert expected["events"][:len(original["events"])] == original["events"]
        assert not expected["next_cursor"] and expected["events"][-1]["receipt"] == tail["receipt"]
        baseline = None
        for rebuilt in (False, True):
            if rebuilt:
                assert other.native("rebuild-catalog")["covered"] == tail["event"]
            with TemporaryDirectory(dir=restored) as empty, patch.dict(other.view, directory=empty):
                page = other.native("catalog", data=dict(at=pin, keys=["source:control/late"]))
                assert page["cost"]["indexed"] == (tail["event"] if rebuilt else prefix)
                result = packed(program, other, dict(command, at=pin))
                assert not result["applied"] and sum("competing successors" in s for s in result["gaps"]) == 2
                assert result["reasons"] and result["at"] == pin
                with closing(sqlite3.connect(Path(empty)/"facts.sqlite")) as db:
                    assert [json.loads(row[0]) for row in db.execute(
                        "SELECT raw FROM events ORDER BY event")] == expected["events"]
                if rebuilt:
                    assert result == baseline
                baseline = result
        print("Post-selection restore, new authority, second fork, independent views at", tail["event"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("old", "legacy", "exe"):
        p.add_argument(name, type=Path)
    p.add_argument("--postgres", action="store_true")
    args = p.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as server, TemporaryDirectory() as tmp:
        run(Path(tmp), *(v.resolve(strict=True) for v in (args.old, args.legacy, args.exe)), server)
