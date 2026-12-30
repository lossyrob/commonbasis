"""Disposable account-reader scaling check. Invoke from work root with Python -B."""
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch
import argparse
import json
import os
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from focus_cost import basis, client, disposable_server, fill, visits, size
from test_evidence import RUN, capture, declaration, rule_change, attempt
from investigate import digest
import inquiry


def run(home, exe, server, count):
    _, call, _ = client(home, exe, server, "postgres")
    call("migrate")
    project = call("project", "create", "scale-" + str(count))["id"]
    dest = call("--project", project, "destination")["destination"]
    backend, container = ("case", server[0]) if server else ("local", None)
    host = basis.Host(exe, backend, project, dest, journal=home, reporter="fixture")
    storage = home / "simplex.sqlite"
    fill(storage, container, project, 0, count)

    def send(finding):
        sent = host.dispatch(finding)
        assert sent["delivery"] == "received"
        return dict(sent, finding=finding)

    originals = [send(capture(k, RUN if k != "C" else dict(RUN, attempt="2"))) for k in "ABC"]
    scope = declaration(originals)
    policy = scope["accounts"]
    view = home / "view"
    view.mkdir(mode=0o700)
    cfg = host.view = dict(project=project, destination=dest, actor=host.head()["actor"],
                           directory=str(view), generation="1", audience="team", grant="full",
                           queries=dict(guide=dict(sql="SELECT event FROM events WHERE 0", key=["event"], scope=scope)),
                           focus=dict(ttl=3600, budget=4_000_000, history=[]))

    def obtain(label, **cmd):
        start = monotonic()
        answer = basis.handle(host, "read", cmd)
        cost = host.focus_cost
        print(json.dumps(dict(label=label, count=count, backend=backend, sent=size(cmd),
            received=size(answer), ms=round(1000 * (monotonic() - start)),
            policy=size(cfg), storage=sum(p.stat().st_size for p in view.iterdir() if p.is_file()),
            **cost)), flush=True)
        return answer

    query = dict(name="guide")
    origin = obtain("cold", op="focus", query=query, save=True, request_id="first")
    assert not origin["incomplete"]
    unchanged = obtain("quiet", op="refresh-focus", before=origin["ref"])
    assert not unchanged["changes"]["accounts"]["reasons"]
    opened = obtain("open", op="expand", before=origin["ref"], uses=["guide"], sources=["A", "B", "C"])
    assert attempt(opened["selected"])["state"] == "supported"
    cfg["focus"]["history"].append(digest(inquiry.recipe(cfg, "guide")))
    fill(storage, container, project, count + 3, 500)
    fix = send(capture("fix", previous=originals[1]["receipt"]))
    assert fix["event"] == count + 504
    scope["accounted"] = {fix["receipt"]:"Correct the origin of B"}
    b = policy["bindings"]["B"]
    b.append(dict(b[0], at=fix["event"], correction=fix["receipt"],
                  correction_finding=digest(fix["finding"]), origins=dict(capture="A")))
    amended = obtain("amended", op="refresh-focus", before=origin["ref"], save=True, request_id="later")
    cell = amended["changes"]["matrix"]["current"]["uses"]
    assert attempt(cell)["failed"] == ["capture"] and cell["guide"]["goal"]["impact"] == "survives"
    cfg["focus"]["history"].append(digest(inquiry.recipe(cfg, "guide")))
    rule_change(scope)
    changed = obtain("policy", op="refresh-focus", before=amended["ref"])
    assert attempt(changed["changes"]["matrix"]["current"]["uses"])["failed"] == ["capture", "execution"]
    assert changed["changes"]["accounts"]["versions"] == ["rule"]
    for start, width in ((count + 3, 0), (count + 3, 501), (count + 2, 1), (count + 503, 1)):
        rows, plans = visits(storage, container, project, start, width)
        print(json.dumps(dict(count=count, start=start, width=width, rows=rows, plans=plans)), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("exe", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--sizes", type=int, nargs="+", default=[1000, 10000, 100000])
    args = parser.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as server:
        for n in args.sizes:
            with TemporaryDirectory() as tmp:
                home = Path(tmp) / "case"
                env = dict(COMMONBASIS_ACTIVITY="off", SIMPLEX_HOME=str(home))
                if server:
                    env["SIMPLEX_PG_PASSWORD"] = server[1]["SIMPLEX_PG_PASSWORD"]
                with patch.dict(os.environ, env):
                    run(home, args.exe.resolve(strict=True), server, n)
