"""Measure a retained plan and an engineering use on quiet and unrelated returns.

Run with the same native client on an earlier trusted pack and the candidate.
Counters cross a reader boundary once. Native traffic is reported separately.
"""
import argparse
from contextlib import nullcontext
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

from resume_case import basis, client, disposable_server, encode, seed_plan, seed_west


PLAN = ("Can we certify lookup continuity through the switch?",
        "Both endpoints passed. The intervening lookup still needs evidence. Check retention before cutover.")
WEST = ("Which West waiver citations still have witnesses?",
        "Both West citations still have witnesses under shared control. The empty search alone proves neither.")
NOTE = "Unrelated handbook edit."


# No instrumentation in either archive. Count subprocess traffic in this
# isolated harness without including counters in the reader response.
METER = """
import json, runpy, subprocess, sys
from pathlib import Path
cost, client = Path(sys.argv[1]), sys.argv[2]
sys.argv = sys.argv[3:]
run = subprocess.run
meter = dict(calls=0, native_bytes=0)
def counted(cmd, *args, **kw):
    row = run(cmd, *args, **kw)
    if str(cmd[0]) == client:
        meter['calls'] += 1
        meter['native_bytes'] += len(row.stdout)
    return row
subprocess.run = counted
runpy.run_path(sys.argv[0], run_name='__main__')
cost.write_text(json.dumps(meter))
"""


def packed(reader, host, request):
    with TemporaryDirectory(dir=host.journal) as tmp:
        view, meter = Path(tmp) / "view", Path(tmp) / "meter"
        view.write_bytes(encode(host.view))
        launch = [sys.executable, "-I", "-c", METER, meter, host.base[0], reader, "read", "--client",
                  *host.base, "--journal", host.journal, "--reporter", host.reporter, "--view-config", view]
        raw = encode(request)
        started = monotonic()
        p = subprocess.run(launch, input=raw, capture_output=True, timeout=120, cwd=tmp)
        assert not p.returncode and not p.stderr, p.stderr
        stats = json.loads(meter.read_bytes())
        assert stats["calls"] > 0
        stats.update(sent=len(raw), received=len(p.stdout), ms=round(1000 * (monotonic()-started)))
        return basis.strict(p.stdout), stats


def direct(host, *args):
    started = monotonic()
    call = subprocess.run([*host.base, *args], capture_output=True, timeout=120, check=True)
    assert not call.stderr
    return basis.strict(call.stdout), dict(sent=len(encode(args)), received=len(call.stdout),
                                         ms=round(1000 * (monotonic()-started)),
                                         calls=1, native_bytes=len(call.stdout))


def plan_answer(result):
    audit = result["consumers"]["audit"]
    assert audit["unproven"] == ["interval"] and audit["unmapped_dependencies"] == ["retention"]
    assert not audit["reconsider"] and result["results_through"] == 4
    return result["pin"]


def west_answer(result):
    assert not result["incomplete"] and result["rows"] == 0
    assert result["brief"]["status"] == "checked under supplied premises" and not result["brief"]["gaps"]
    alive = result["obligations"]["survives"]
    assert all(["waiver", name] in alive["citation"] for name in ("first", "second"))
    assert "waiver" in alive["route"] and ["waiver", "retire"] in alive["prerequisite"]
    return result["at"]


def returned(result, plan):
    a = result["answer"]
    assert not a["changed"], a
    work = a["work"]
    if plan:
        assert work["interval"]["state"] == "unverified" and "retention" in a["prerequisites"]
        assert all(work[k]["state"] == "observed" for k in ("forward", "reverse", "store"))
    else:
        assert all(work["cite:" + name]["state"] == "supported" for name in ("first", "second"))
    return result["at"]


def interval(host, baseline, unrelated):
    delta, stats = direct(host, "changes", "--after", baseline)
    assert delta["next_cursor"] is None and delta["read_through"] == delta["through"]
    assert delta["after"] == int(baseline.split(":")[-1])
    events = delta["events"]
    assert len(events) == int(unrelated)
    if events:
        item, = events
        assert item["kind"] == "receipt"
        assert item["finding"] == dict(note=NOTE, source="other/file", source_revision="r5", relation=None)
    return delta["pin"], stats


def journey(host, old, new, plan):
    title = "audit" if plan else "waiver"
    question, summary = PLAN if plan else WEST
    begin = monotonic()
    query = seed_plan(host) if plan else seed_west(host)
    # Start with zero background events, then one note after the quiet return.
    initial = host.head()["pin"]
    assert int(initial.split(":")[-1]) == (7 if plan else 4)
    print(json.dumps(dict(journey=title, background=0, setup_ms=round(1000*(monotonic()-begin)),
                          setup_host=host.cost, view_bytes=len(encode(host.view)))))
    # Distinct private views prevent the first runner warming the second.
    views = {}
    for key in ("existing", "candidate"):
        path = host.journal / key
        path.mkdir(mode=0o700)
        views[key] = dict(deepcopy(host.view), directory=str(path))
    totals = dict(existing=0, candidate=0)
    if not plan:
        totals["direct"] = 0
    baseline = reference = None

    def log(route, stats, charged=True):
        end = len(encode(summary)) + len(encode(question)) if stage != "cold" else 0
        total = stats["sent"] + stats["received"] + end
        if charged and stage != "cold":
            totals[route] += total
        storage = sum(p.stat().st_size for p in Path(host.view["directory"]).rglob("*") if p.is_file())
        print(json.dumps(dict(journey=title, stage=stage, route=route, storage=storage,
                              caller=end, reader=total, **stats)), flush=True)

    for stage in ("cold", "quiet", "unrelated"):
        if stage == "unrelated":
            assert host.leave(NOTE, "other/file", "r5")["delivery"] == "received"
        host.view = views["existing"]
        if plan:
            # The prior assessment includes the exact receipt, prefix and pin.
            # A complete, intelligible one-event delta can keep it standing.
            if baseline:
                through, shortcut = interval(host, baseline, stage == "unrelated")
                log("existing", shortcut)
            old_result, stats = direct(host, "reconcile", "--receipt", query["receipt"], "--results-through", "4")
            pin = plan_answer(old_result)
            if baseline:
                assert pin == through and old_result["prefix_sha256"] == prefix
                log("reconcile-control", stats, False)
            else:
                prefix = old_result["prefix_sha256"]
                log("existing", stats)
        else:
            # An investigator with the entire authoritative view locally can
            # check it independently. Charge the file read as internal work.
            config = host.journal / "authoritative-view"
            if not baseline:
                config.write_bytes(encode(host.view))
                version = sha256(config.read_bytes()).digest()
            else:
                started = monotonic()
                raw = config.read_bytes()
                assert sha256(raw).digest() == version and raw == encode(host.view)
                through, shortcut = interval(host, baseline, stage == "unrelated")
                shortcut.update(definition_bytes=len(raw), ms=round(1000*(monotonic()-started)))
                log("direct", shortcut)
            # Keep the named-only reader as a distinct access boundary.
            old_result, stats = packed(old, host, dict(op="focus", query=dict(name="west")))
            pin = west_answer(old_result)
            if baseline:
                assert through == pin
                for key in ("versions", "witnesses", "obligations", "leads", "inventory"):
                    assert old_result[key] == previous[key]
            else:
                previous = old_result
            log("existing", stats)
        assert int(pin.split(":")[-1]) == int(initial.split(":")[-1]) + int(stage == "unrelated")
        host.view = views["candidate"]
        request = dict(op="resume", query=query)
        if reference:
            request = dict(op="resume", before=reference) if plan else dict(op="resume", probe=short)
        result, stats = packed(new, host, request)
        if reference:
            if result.get("unchanged"):
                assert result == dict(at=pin, unchanged=True)
            else:
                assert returned(result, plan) == pin
        else:
            assert returned(result, plan) == pin
            reference, baseline = result["ref"], pin
            if not plan:
                short = result["probe"]
                stats["probe_bytes"] = len(encode(result)) - len(encode({k: v for k, v in result.items()
                                                                         if k != "probe"}))
        log("candidate", stats)
    print(json.dumps(dict(journey=title, **totals,
                          target=4*totals["candidate"] <= 3*min(totals.get("direct", totals["existing"]),
                                                               totals["existing"]))), flush=True)
    if not plan:
        # A new description outside the store makes the short request insufficient.
        stage = "changed-description"
        host.view["focus"]["descriptions"]["west"] = "Revisit the second witness."
        retry, first = packed(new, host, dict(op="resume", probe=short))
        assert retry["incomplete"] and "retry" in retry
        second, full = packed(new, host, dict(op="resume", before=reference))
        assert second["answer"]["changed"] == ["description"]
        print(json.dumps(dict(journey=title, stage=stage, first=first, full=full,
                              reader=sum(x["sent"] + x["received"] for x in (first, full)) +
                              len(encode(question)) + len(encode(summary)))), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--postgres", action="store_true")
    args = parser.parse_args()
    exe = args.client.resolve(strict=True)
    with (disposable_server() if args.postgres else nullcontext()) as db, TemporaryDirectory() as tmp:
        program = Path(tmp) / "current.pyz"
        basis.pack(program)
        for which in (True, False):
            home = Path(tmp) / ("audit" if which else "waiver")
            env = dict(SIMPLEX_HOME=str(home), COMMONBASIS_ACTIVITY="off")
            if db:
                env["SIMPLEX_PG_PASSWORD"] = db[1]["SIMPLEX_PG_PASSWORD"]
            with patch.dict(os.environ, env):
                _, call, _ = client(home, exe, db, "postgres")
                call("migrate")
                project = call("project", "create", home.name)["id"]
                dest = call("--project", project, "destination")["destination"]
                host = basis.Host(exe, "case" if db else "local", project, dest, journal=home, reporter="case")
                journey(host, args.baseline.resolve(strict=True), program, which)
