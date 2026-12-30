"""Measure a completed owner journey with the same tool on a trusted earlier checkout."""
import argparse
from contextlib import nullcontext
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch


def run(host, checked, redo):
    from stewardship_run import seed, preview, approve, publish, basis, REPORT, MSG, size
    from application_case import prepare, verify_pair

    rows, handle = [], basis.handle

    def meter(h, role, command):
        before = h.cost.copy()
        start = monotonic()
        result = None
        h.application_cost = None
        try:
            result = handle(h, role, command)
            return result
        finally:
            rows.append(dict(role=role, op=command["op"], sent=size(command),
                             received=size(result) if result else 0,
                             ms=round((monotonic()-start)*1000), application=h.application_cost,
                             **{k: v-before[k] for k, v in h.cost.items()}))

    with patch.object(basis, "handle", meter):
        case = prepare(host) if checked else seed(host)
        if redo:
            draft = preview(host, case)
            assert host.leave("Unrelated note after preview.")["delivery"] == "received"
            try:
                approve(host, draft)
            except ValueError:
                pass
            else:
                raise AssertionError("accepted a stale candidate")
        pub = publish(host, case)
        current = host.stewardship["uses"]["waiver"]["binding"]
        args = dict(use="waiver", current=current, selection=dict(case["selector"], review=pub["revision"]))
        if checked:
            args.update(name="startup")
        start = len(rows)
        draft = meter(host, "use", dict(op="return-use", **args))
        assert not draft["hold"]
        if checked:
            verify_pair(draft["checked"])
        receipt = meter(host, "use", dict(op="log-return", **args, previous=draft["previous"],
                                          draft=draft["draft"], message=MSG, report=REPORT))
        assert receipt["delivery"] == "received" and not receipt["recheck"]
        for kind, extra in (("response", dict(answer="changed", reason="Qualified the first citation.")),
                            ("effect", dict(outcome="changed", reason="Observed in the fixture checklist."))):
            step = dict(REPORT, previous=receipt["receipt"], use="waiver", kind=kind, **extra)
            receipt = meter(host, "use", dict(op="record-use", current=current, record=step))
            assert receipt["delivery"] == "received"
            # A simulated response or effect records a report. It does not close the catalog gap.
            assert receipt["recheck"] and receipt["assessment"]["gaps"]
            rows[-1]["recheck"] = receipt["recheck"]
            rows[-1]["gap_count"] = len(receipt["assessment"]["gaps"])
        quiet = meter(host, "use", dict(op="return-use", **args))
        assert quiet["hold"] and quiet["repeat"] and not quiet["changed"]
        if checked:
            verify_pair(quiet["checked"])
        assert len(rows)-start == 5

    def disk(paths):
        return sum(p.stat().st_size for p in paths if p.is_file())

    directory = host.journal
    print(json.dumps(dict(checked=checked, redo=redo, policy=size([host.view, host.stewardship]),
                          rows=rows, totals=host.cost, owner_calls=sum(r["calls"] for r in rows[start:]),
                          outbox=disk(p for p in directory.iterdir() if len(p.name) == 36
                                      or p.name.startswith("rule-")),
                          private=disk((directory/"private").rglob("*")))), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--checkout", type=Path, default=Path(__file__).resolve().parents[1],
                        help="Trusted checkout supplying all product and test modules.")
    parser.add_argument("--postgres", action="store_true")
    args = parser.parse_args()
    root = args.checkout.resolve(strict=True)
    sys.path[:0] = [str(root), str(root / "tests")]
    from stewardship_run import basis, client, disposable_server
    assert Path(basis.__file__).resolve() == root / "basis.py"
    exe = args.client.resolve(strict=True)
    with (disposable_server() if args.postgres else nullcontext()) as server, TemporaryDirectory() as tmp:
        for i, (checked, redo) in enumerate(((False, False), (True, False), (True, True))):
            home = Path(tmp) / str(i)
            env = dict(SIMPLEX_HOME=str(home), COMMONBASIS_ACTIVITY="off")
            if server:
                env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
            with patch.dict(os.environ, env):
                _, call, _ = client(home, exe, server, "postgres")
                call("migrate")
                project = call("project", "create", "burden-" + str(i))["id"]
                dest = call("--project", project, "destination")["destination"]
                host = basis.Host(exe, "case" if server else "local", project, dest,
                                  journal=home, reporter="case")
                run(host, checked, redo)


if __name__ == "__main__":
    main()
