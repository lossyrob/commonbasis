"""Exercise the installed specialist and project records in disposable stores."""
import json
import os
from pathlib import Path
import subprocess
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
    args, record, write = derivation.prepare(home, run, load(D / "proposal.json"), name="knowledge")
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
                    words=["TLS", "debug", "installed", "launcher"])
    review(host, ref["receipt"])
    return config, host, write, record


def review(host, receipt, **extra):
    request = dict(name="launcher", receipt=receipt, reason="Read steps 8 and 10 separately.", **extra)
    p = host.review(**request)
    return host.review(**request, approve=p["digest"], base=p["base"])


def verify(home, exe, run, backend="local", password=None):
    env = dict(SIMPLEX_HOME=str(home))
    if password:
        env["SIMPLEX_PG_PASSWORD"] = password
    with patch.dict(os.environ, env):
        exercise(home, exe, run, backend)


def exercise(home, exe, run, backend):
    config, host, write, record = fixture(home, exe, run, backend)
    program = home / "reader.pyz"
    basis.pack(program)

    def call(role, op, error=False, **body):
        result = subprocess.run(
            [sys.executable, "-I", str(program), role, "--backend", backend, "--project", config[2],
             "--client", exe, "--expect-destination", config[3], "--journal", home, "--reporter", "caller"],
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
    call("read", "ask", name="launcher", project="other", error=True)
    assert host.head()["pin"] == pin
    host.native("rebuild-catalog")
    note = "TLS ran a debug client. I suspect the guide counts it as installed."
    ack = call("submit", "leave", words=note)
    assert ack["delivery"] == "received"
    assert call("submit", "recover", request=ack["request"]) == ack
    assert "launcher" in call("read", "find", clue=".github/workflows/cli.yml")["candidates"]
    initial = call("read", "ask", name="launcher", check="guide")
    assert initial["leads"][0]["words"] == note and not initial["leads"][0]["evaluations"]
    assert list(initial["checks"]) == ["guide"]
    assert initial["checks"]["guide"]["owed"] == []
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
    assert reading["leads"][0]["evaluations"][0]["disposition"] == "no_change"
    assert reading["cost"]["scanned"] == 0 and len(reading["excluded"]) == 2
    for check in ["guide", "either", "windows", "both"]:
        assert check in reading["checks"][check]["owed"]
    call("read", "ask", name="launcher", remove="unknown", error=True)
    host.native("rebuild-catalog")
    assert call("read", "ask", name="launcher", remove="native") == reading
    # An older producer writes through the ordinary note operation only.
    late = write("note", "TLS invocation needs another look.")["receipt"]
    assert late in {r["receipt"] for r in host.ask("launcher")["leads"]}
    exact = host.inputs("launcher")
    parent = exact["version"]
    changes = {"model": dict(exact["parts"]["model"], **load(D / "objection.json"))}
    draft = host.amend("launcher", changes, parent)
    prior = host.ask("launcher", at=before)
    after = host.ask("launcher", draft=draft["receipt"], before=before)
    assert after["checks"]["guide"]["owed"] == ["guide"]
    for key in ("windows", "either"):
        assert not after["checks"][key]["owed"]
    assert after["changes"]["now_owed"] == ["both", "guide"], after["changes"]
    assert host.ask("launcher")["checks"] == prior["checks"]
    review(host, draft["receipt"])
    assert host.ask("launcher")["checks"] == after["checks"]
    assert host.ask("launcher", at=before)["checks"] == prior["checks"]
    reverse = host.amend("launcher", {"model": exact["parts"]["model"]}, draft["receipt"])
    review(host, reverse["receipt"])
    assert host.ask("launcher")["checks"] == prior["checks"]
    assert len(host.consumers(exact["manifest"]["parts"]["use:guide"]["receipt"])) == 3
    host.native("rebuild-catalog")
    focused = call("read", "ask", name="launcher", check="guide")
    for i in range(12):
        write("note", f"unrelated margin {i}")
    host.native("rebuild-catalog")
    grown = call("read", "ask", name="launcher", check="guide")
    for field in ("loaded", "scanned", "keys", "hits", "calls"):
        assert focused["cost"][field] == grown["cost"][field]
    assert grown["checks"] == focused["checks"]
    print("Knowledge round trip", backend, grown["cost"], flush=True)

