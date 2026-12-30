"""Exercise the installed specialist and project records in disposable stores."""
import json
import os
from pathlib import Path
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import sqlite3
import subprocess
from contextlib import closing
from tempfile import TemporaryDirectory
import sys
from unittest.mock import patch

import derivation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import basis

D = ROOT / "tools/derivation"


def load(path):
    return json.loads(path.read_bytes())


def fixture(home, exe, run, backend):
    prerequisites = []
    args, record, write = derivation.prepare(home, run, load(D / "proposal.json"), reviewed=True,
                                             name="knowledge", prerequisites=prerequisites)
    config = [str(exe), backend, args[1], args[3]]
    host = basis.Host(*config, journal=home, reporter="caller")
    model = load(D / "guide.json")
    for name, change in load(D / "current.json")["checks"].items():
        model["checks"][name].update(change)
    evidence = load(ROOT / "tools/investigation/p13.json")
    members = [k for k, target in evidence["inventory"].items()
               if target == model["target"] and "/8/" in k]
    assert len(members) == 2
    actions = {"native": dict(target=model["target"], members=members,
                              why=".github/workflows/cli.yml runs tests/operations.py on both platforms.")}
    parts = basis.split(model, evidence, [load(D / "launcher.json")], load(D / "material.json"), actions)
    ref = host.save("launcher", int(args[5]), args[7], parts, aliases=[".github/workflows/cli.yml"],
                    words=["TLS", "debug", "installed", "launcher", "किताब"])
    review(host, ref["receipt"])
    return config, host, write, prerequisites[0]


def review(host, receipt, **extra):
    request = dict(name="launcher", receipt=receipt, reason="Read steps 8 and 10 separately.", **extra)
    p = host.review(**request)
    return host.review(**request, approve=p["digest"], base=p["base"])


def verify(home, exe, run, backend="local", password=None, *, postgres=None):
    env = dict(SIMPLEX_HOME=str(home))
    if password:
        env["SIMPLEX_PG_PASSWORD"] = password
    with patch.dict(os.environ, env):
        config, old, current = exercise(home, exe, run, backend)
        if postgres:
            container, url, ca = postgres
            postgres_restore(home, exe, container, url, ca, config, old, current)
        elif backend == "local":
            sqlite_restore(home, config, old, current)


def exercise(home, exe, run, backend):
    config, host, write, prerequisite = fixture(home, exe, run, backend)
    program = home / "reader.pyz"
    basis.pack(program)

    def call(role, op, error=False, view=None, **body):
        options = ["--view-config", view] if view else []
        result = subprocess.run(
            [sys.executable, "-I", str(program), role, "--backend", backend, "--project", config[2],
             "--client", exe, "--expect-destination", config[3], "--journal", home, "--reporter", "caller",
             *options],
            input=basis.encode(dict(op=op, **body)), cwd=home, capture_output=True, timeout=90)
        if error:
            assert result.returncode and not result.stdout, result.stdout[:100]
            return
        assert result.returncode == 0 and not result.stderr, result.stderr
        return json.loads(result.stdout)

    pin = host.head()["pin"]
    for op in ["leave", "review", "index", "recover", "save", "retry"]:
        call("read", op, error=True)
    call("submit", "ask", error=True)
    call("submit", "leave", words="commonbasis:workstream:v1\n{}", error=True)
    reserved = "commonbasis:relevance:v1:" + prerequisite + ":topic:release"
    call("submit", "leave", words="A sentence.", source=reserved, error=True)
    denied = host.send(host.ticket(basis.finding("A sentence.", reserved)))
    assert denied["delivery"] == "unknown"
    call("read", "ask", name="launcher", project="other", error=True)
    assert host.head()["pin"] == pin
    host.native("rebuild-catalog")
    note = "TLS ran a debug client. I suspect the guide counts it as installed."
    ack = call("submit", "leave", words=note)
    assert ack["delivery"] == "received"
    assert call("submit", "recover", request=ack["request"]) == ack
    assert "launcher" in call("read", "find", clue=".github/workflows/cli.yml")["candidates"]
    initial = call("read", "ask", name="launcher", check="guide")
    def ordinary(answer):
        return next(row for row in answer["leads"] if row["receipt"] == ack["receipt"])

    assert ordinary(initial)["words"] == note and not ordinary(initial)["evaluations"]
    assert list(initial["checks"]) == ["guide"]
    assert initial["checks"]["guide"]["owed"] == []
    why = call("read", "why", name="launcher", at=initial["at"], check="guide")
    assert why["proofs"] and why["inputs"]
    assert initial["cost"]["scanned"] > 0
    assert not initial["incomplete"]
    # A lost reply, a changed locator, and an attempt under a different identity.
    ticket = host.ticket(basis.plain("ordinary text", "x", "v1"))
    path = home / ticket["request"]
    path.write_bytes(basis.encode(ticket))
    host.send(ticket)
    pin = host.head()["pin"]
    assert host.recover(ticket["request"], retry=True)["delivery"] == "received"
    ticket["finding"]["source_revision"] = "v2"
    path.write_bytes(basis.encode(ticket))
    assert host.recover(ticket["request"], retry=True)["delivery"] == "conflict"
    ticket["actor"] = "another principal"
    path.write_bytes(basis.encode(ticket))
    assert host.recover(ticket["request"], retry=True)["delivery"] == "unknown"
    assert host.head()["pin"] == pin
    review(host, ack["receipt"], use="guide", revision="WS2-v2")
    # Settle the setup proposal and the recovery probe to empty the entire queue.
    for row in write("reports", "--pending", "--limit", "500")["reports"]:
        review(host, row["arrival"]["receipt"], use="setup", revision="fixture-1")
    assert not write("reports", "--pending")["reports"]
    host.native("rebuild-catalog")
    before = host.head()["pin"]
    reading = call("read", "ask", name="launcher", remove="native")
    assert ordinary(reading)["evaluations"][0]["disposition"] == "no_change"
    assert reading["cost"]["scanned"] == 0 and len(reading["excluded"]) == 2
    for check in ["guide", "either", "windows", "both"]:
        assert check in reading["checks"][check]["owed"]
    call("read", "ask", name="launcher", remove="unknown", error=True)
    host.native("rebuild-catalog")
    assert call("read", "ask", name="launcher", remove="native") == reading
    import upkeep_case
    upkeep_case.verify(host, home, run, call)
    import exchange_case
    exchange_case.verify(host, home, run, call)
    import inquiry_case
    inquiry_case.verify(host, home, call, write)
    # No package claim appears on the proposal. Native reconciliation
    # still follows the dispatch dependency and its incoming challenges.
    assert reading["alerts"]["guide"] == {"unmapped": ["package"], "reconsider": []}
    objection = write("note", "Check the build order.", "--challenges", prerequisite)["receipt"]
    for _ in range(2):
        challenged = host.ask("launcher")
        assert challenged["alerts"]["guide"]["reconsider"] == ["package"], challenged["alerts"]
        assert "windows" not in challenged["alerts"]
        grounds = call("read", "why", name="launcher", at=challenged["at"], check="guide")
        claim = grounds["records"]["package"]
        assert claim["challenges"][0]["receipt"] == objection
        assert claim["change"]["evidence"][0]["source"] == "build"
        host.native("rebuild-catalog")
    # Include malformed work entries even if there is no usable link.
    # Keep the original cutoff clean and match Unicode prose on both paths.
    valid = host.head()["pin"]
    broken = write("note", "commonbasis:workstream:v1\nmalformed", "--source", "bad.md")["event"]
    unicode_note = write("note", "एक किताब")["receipt"]
    for _ in range(2):
        incomplete = call("read", "ask", name="launcher", check="guide")
        assert incomplete["incomplete"] and incomplete["invalid"] == [broken]
        detail = call("read", "why", name="launcher", at=incomplete["at"], check="guide")
        assert detail["invalid"] == [broken]
        assert unicode_note in {r["receipt"] for r in detail["leads"]}
        assert not host.ask("launcher", check="guide", at=valid)["invalid"]
        host.native("rebuild-catalog")
    # An older producer writes through the ordinary note operation only.
    late = write("note", "TLS invocation needs another look.")["receipt"]
    latest = host.ask("launcher")
    assert latest["leads"][0]["receipt"] == late and latest["incomplete"]
    assert len(host.why("launcher", latest["at"], "guide")["leads"]) == latest["lead_count"] > 4
    exact = host.inputs("launcher")
    parent = exact["version"]
    changes = {"model": dict(exact["parts"]["model"], **load(D / "objection.json"))}
    # Revisit the inventory, including candidates that were excluded from
    # all the proofs for this use.
    inputs = exact["parts"]
    candidate = next(k for k in inputs if k.endswith("162363137091/10/verify"))
    alternate = deepcopy(inputs[candidate])
    alternate["claims"]["98b62d9-pg"] = ["installed", "tls"]
    assert host.ask("launcher", check="joint", changes={candidate: alternate})["checks"]["joint"]["goal"] == "supported"
    assertion = "record:" + inputs["use:guide"]["cite"]
    withheld = deepcopy(inputs[assertion])
    withheld["claims"]["98b62d9-local"].remove("installed")
    withheld["unknown"] = {"installed": "unavailable"}
    limited = host.ask("launcher", changes={assertion: withheld})["checks"]
    assert limited["guide"]["citation"] == "unknown" and limited["windows"]["goal"] == "supported"
    shared = {"model": dict(inputs["model"], **load(D / "shared.json"))}
    assert host.ask("launcher", changes=shared)["checks"]["windows"]["owed"] == ["windows"]
    stricter = dict(inputs["use:either"], goal="both-v1")
    strict = host.ask("launcher", changes=dict(changes, **{"use:either": stricter}))
    assert strict["checks"]["either"]["owed"] == ["either"]
    policy = host.ask("launcher", changes=dict(changes, policy=None))
    assert policy["checks"]["windows"]["owed"] == []
    exported = basis.handle(host, "maintain", dict(op="export", name="launcher"))
    assert basis.split(**exported) == inputs
    draft = host.amend("launcher", changes, parent)
    prior = host.ask("launcher", at=before)
    after = host.ask("launcher", draft=draft["receipt"], before=before)
    assert after["checks"]["guide"]["owed"] == ["guide"]
    for key in ("windows", "either"):
        assert not after["checks"][key]["owed"]
    assert after["changes"]["now_owed"] == ["both", "guide"], after["changes"]
    assert host.ask("launcher")["checks"] == prior["checks"]
    review(host, draft["receipt"])
    assert host.ask("launcher", before=before)["checks"] == after["checks"]
    assert host.ask("launcher", at=before)["checks"] == prior["checks"]
    reverse = host.amend("launcher", {"model": exact["parts"]["model"]}, draft["receipt"])
    review(host, reverse["receipt"])
    assert host.ask("launcher")["checks"] == prior["checks"]
    assert len(host.consumers(exact["manifest"]["parts"]["use:guide"]["receipt"])) == 3
    # A move changes attention even when the work owed stays the same.
    stable = host.head()["pin"]
    use = inputs["use:guide"]
    moved = dict(use, source="guide/replacement", revision="WS3-v3")
    next_version = host.amend("launcher", {"use:guide": moved}, reverse["receipt"])
    preview = host.ask("launcher", draft=next_version["receipt"], check="guide", before=stable)
    review(host, next_version["receipt"])
    changed = call("read", "ask", name="launcher", check="guide", before=stable)
    assert changed["checks"] == preview["checks"]
    guide = changed["checks"]["guide"]
    assert "moved" in guide["signals"] and guide["attention"] == "inspect"
    assert not changed["changes"]["now_owed"] and not changed["changes"]["spared"]
    detail = call("read", "why", name="launcher", check="guide", at=changed["at"], before=stable)
    assert detail["changes"]["previous_use"] == use and detail["priority"]["attention"] == "inspect"
    # An objection can arrive at an older binding after the citation moves.
    old_use = exact["manifest"]["parts"]["use:guide"]["receipt"]
    late = write("note", "Still applies after the move.", "--challenges", old_use)["receipt"]
    for _ in range(2):
        disputed = call("read", "ask", name="launcher", check="guide")
        assert disputed["incomplete"] and late in disputed["replies"]
        assert disputed["challenges"] == [dict(target=old_use, receipt=late, input="use:guide")]
        details = call("read", "why", name="launcher", at=disputed["at"], check="guide")
        assert details["replies"][0]["receipt"] == late
        assert not host.ask("launcher", check="windows")["checks"]["windows"]["owed"]
        assert not host.ask("launcher", at=changed["at"])["challenges"]
        host.native("rebuild-catalog")
    returned = host.amend("launcher", {"use:guide": use}, next_version["receipt"])
    review(host, returned["receipt"])
    assert "moved" in host.ask("launcher", check="guide", before=changed["at"])["checks"]["guide"]["signals"]
    assert not host.ask("launcher", check="guide", before=stable)["changes"]["changed"]
    host.native("rebuild-catalog")
    focused = call("read", "ask", name="launcher", check="guide")
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(write, "note", f"unrelated margin {i}") for i in range(12)]
        assert len({f.result()["receipt"] for f in futures}) == len(futures)
    host.native("rebuild-catalog")
    grown = call("read", "ask", name="launcher", check="guide")
    for field in ("loaded", "scanned", "keys", "hits", "calls"):
        assert focused["cost"][field] == grown["cost"][field]
    assert grown["checks"] == focused["checks"]
    print("Knowledge round trip", backend, grown["cost"], flush=True)
    return config, prior, grown


def interrupted(host, before, active):
    try:
        host.native("rebuild-catalog")
        raise AssertionError("expected interrupted catalog update")
    except basis.NativeError as error:
        assert "stop index" in str(error), error
    here = host.ask("launcher", check="guide")
    assert active["checks"] == here["checks"] and not here["cost"]["scanned"]
    assert host.ask("launcher", at=before["at"])["checks"] == before["checks"]


def restored(host, old, current):
    from tools.exchange.example import request
    history = request(host, "exchanges", edition="a")
    assert history["latest"] == "e" and history["reports"][-1]["packet"]["id"] == "one"
    # Rebind to an explicitly verified copy. Restore is never a retry route.
    raw = host.ask("launcher", check="guide")
    assert raw["cost"]["scanned"] and raw["checks"] == current["checks"]
    assert raw["alerts"] == current["alerts"] and raw["challenges"] == current["challenges"]
    assert raw["selection"] == current["selection"] and raw["leads"] == current["leads"]
    assert raw["at"] == current["at"]
    host.native("rebuild-catalog")
    assert request(host, "exchanges", edition="a") == history
    answer = host.ask("launcher", check="guide")
    assert answer["alerts"] == current["alerts"]
    assert answer["checks"] == current["checks"] and not answer["cost"]["scanned"]
    assert host.ask("launcher", at=old["at"])["checks"] == old["checks"]
    import upkeep_case
    import inquiry_case
    upkeep_case.restored(host)
    inquiry_case.restored(host)
    print("Verified restored investigation on", host.base[2], flush=True)


def sqlite_restore(home, config, old, current):
    import operations
    with TemporaryDirectory() as tmp, closing(sqlite3.connect(home / "simplex.sqlite")) as db:
        db.executescript("""
            CREATE TRIGGER block_index BEFORE INSERT ON simplex_catalog_v2
            BEGIN SELECT RAISE(ABORT, 'stop index'); END;
        """)
        interrupted(basis.Host(*config), old, current)
        db.executescript("DROP TRIGGER block_index;")
        with closing(sqlite3.connect(Path(tmp) / "simplex.sqlite")) as copy:
            db.backup(copy)
            copy.executescript("DROP TABLE simplex_catalog_v2; DROP TABLE simplex_catalog_v2_head;")
        exe, backend, project, original = config
        dest = operations.client(Path(tmp), exe)("--project", project, "destination")["destination"]
        assert dest != original
        with patch.dict(os.environ, SIMPLEX_HOME=tmp):
            restored(basis.Host(exe, backend, project, dest), old, current)


def postgres_restore(home, exe, container, url, ca, config, old, current):
    import operations

    def sql(script):
        subprocess.run(["docker", "exec", container, "psql", "-U", "postgres", "-v", "ON_ERROR_STOP=1",
                        "-c", script], check=True, stdout=subprocess.DEVNULL)

    sql("""
        CREATE FUNCTION block_index() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN RAISE EXCEPTION 'stop index'; END $$;
        CREATE TRIGGER stop_before_insert BEFORE INSERT ON simplex_catalog_v2
        FOR EACH ROW EXECUTE FUNCTION block_index();
    """)
    interrupted(basis.Host(*config), old, current)
    sql("DROP TRIGGER stop_before_insert ON simplex_catalog_v2; DROP FUNCTION block_index();")
    subprocess.run(["docker", "exec", container, "sh", "-ec", """
        pg_dump -U postgres -Fc -f /tmp/knowledge.dump --exclude-table='simplex_catalog_v2*' postgres
        createdb -U postgres recovered_reading
        pg_restore --exit-on-error -U postgres -d recovered_reading /tmp/knowledge.dump
    """], check=True)
    operations.client(home, exe)("backend", "add", "recovered", "--postgres",
                                 url.rsplit("/", 1)[0] + "/recovered_reading", "--ca-cert", ca)
    copy = operations.client(home, exe, "recovered", os.environ["SIMPLEX_PG_PASSWORD"])
    dest = copy("--project", config[2], "destination")["destination"]
    assert dest != config[3]
    restored(basis.Host(exe, "recovered", config[2], dest), old, current)
