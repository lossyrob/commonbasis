"""Exercise a single-request packed participant in a new disposable project."""
import argparse
from contextlib import nullcontext
import os
from pathlib import Path
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from focus_cost import basis, client, disposable_server, fill, prepare, setup, upkeep, OBJECTION
from stewardship_case import ORIGINAL, READING, END
from participate_guard import checksum
from investigate import digest, encode


def write(path, value):
    with os.fdopen(os.open(path, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600), "wb") as stream:
        stream.write(encode(value))


def configure(home, program, host, *, grant="case", audience="team", generation="original",
              decision=None, writes=True):
    home.mkdir(mode=0o700, exist_ok=True)
    profile = home / "profile.json"
    access = home / "profile.grant.json"
    permissions = ["catalog"]
    p = dict(format=1, program=checksum(program), client=host.base[0], build=checksum(Path(host.base[0])),
             home=os.environ["SIMPLEX_HOME"], backend=host.base[2], project=host.project,
             destination=host.destination, actor=host.head()["actor"], reporter=host.reporter,
             audience=audience, grant=grant, generation=generation, activity="off", logging="off",
             secret=secrets.token_hex(32), permissions=permissions, external=str(access))
    auth = dict(until=END)
    if writes:
        outbox = home / "outbox"
        outbox.mkdir(mode=0o700)
        p["outbox"] = str(outbox)
        permissions.extend(["sentence", "findings"])
    if host.view:
        permissions.append("full-prefix")
        view = home / "profile.view.json"
        p["view"] = str(view)
        write(view, host.view)
        auth["view"] = digest(host.view)
    if decision:
        permissions.append("decision")
        if writes and p["actor"] in (decision["owner"], decision.get("recorder")):
            permissions.append("record")
        path = home / "profile.decision.json"
        p["decision"] = str(path)
        write(path, decision)
        auth["decision"] = digest(decision)
    write(profile, p)
    write(access, dict(auth, profile=digest(p)))
    return profile


def set_view(profile, view):
    update(profile, "view", view)


def update(profile, key, value):
    p = basis.strict(profile.read_bytes())
    access = Path(p["external"])
    write(profile if key == "profile" else Path(p[key]), value)
    write(access, dict(basis.strict(access.read_bytes()), **{key: digest(value)}))


def launch(program, profile, flag=None):
    return [sys.executable, "-I", str(program), "participate", "--profile", str(profile)] + (
        list(flag) if isinstance(flag, tuple) else [flag] if flag else [])


def environment():
    return dict(os.environ, COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")


def invoke(program, profile, command=None, *, flag=None, error=False):
    result = subprocess.run(launch(program, profile, flag), input=b"" if command is None else encode(command),
                            capture_output=True, timeout=180, env=environment())
    assert not result.stderr, result.stderr
    data = basis.strict(result.stdout)
    assert bool(result.returncode) == error, (command and command.get("op"), result.returncode, data)
    return data


# Run the actual archive. Stop the child abruptly at a native call boundary.
# No fault flags, alternate clients or arbitrary code are exposed by the adapter.
STOP = """
import json, os, runpy, sqlite3, subprocess, sys
from pathlib import Path
stage, directory = sys.argv[1:3]
sys.argv = sys.argv[3:]
original = subprocess.run
def intercepted(args, **kwargs):
    if stage == 'reserved' and 'catalog' in args:
        journal = Path(directory) / 'participation.sqlite'
        if journal.exists():
            with sqlite3.connect(journal) as db:
                if db.execute("SELECT id FROM notes WHERE state='reserved'").fetchone():
                    os._exit(71)
    if 'leave' not in args:
        return original(args, **kwargs)
    if stage == 'possible':
        os._exit(72)
    result = original(args, **kwargs)
    assert not result.returncode and json.loads(result.stdout)['event'] > 0
    os._exit(73)
subprocess.run = intercepted
runpy.run_path(sys.argv[0], run_name='__main__')
"""


def interrupts(program, profile, host, older):
    def call(command=None, **kwargs):
        return invoke(program, profile, command, **kwargs)

    initial = host.head()["pin"]
    p = basis.strict(profile.read_bytes())
    bad = dict(p, client=str(older)) if older else dict(p, build="0"*64)
    assert bad["client"] != p["client"] or bad["build"] != p["build"]
    update(profile, "profile", bad)
    assert call(flag="--validate", error=True)["attempt"] == "not_dispatched"
    update(profile, "profile", p)
    assert host.head()["pin"] == initial
    pending = {}
    for i, stage in enumerate(("reserved", "possible", "lost")):
        note = dict(op="preview", words="Probe " + stage, source="fixture/" + stage)
        submit = call(note)["submit"]
        request = submit["request"]
        command = [sys.executable, "-I", "-c", STOP, stage, p["outbox"], *launch(program, profile)[2:]]
        stopped = subprocess.run(command, input=encode(submit), env=environment(), capture_output=True, timeout=180)
        assert stopped.returncode == 71 + i and not stopped.stdout, (stopped.returncode, stopped.stderr)
        pending[stage] = request
        if stage == "lost":
            host.leave("Advance after losing a successful reply.")
        else:
            assert host.head()["pin"] == initial
        pending_ids = {r["request"] for r in call(flag="--pending")["pending"]}
        assert set(pending.values()) == pending_ids
        check = dict(op="recover", request=request)
        outcome = call(check)
        assert outcome["delivery"] == ["not_dispatched", "unknown", "received"][i], outcome
        if stage == "possible":
            retry = call(note)
            assert "submit" not in retry and retry["pending"] == outcome
            other = call(retry["recover"])
            assert other == outcome and host.head()["pin"] == initial
        elif stage == "lost":
            assert outcome["request"] == request
            assert outcome["event"] == int(initial.split(":")[-1]) + 1
            assert call(check) == outcome
            assert call(note)["repeats"] == [outcome["receipt"]]
    for stage in ("possible", "lost"):
        call(flag=("--close-unattempted", pending[stage]), error=True)
    closed = call(flag=("--close-unattempted", pending["reserved"]))
    assert closed["delivery"] == "not_dispatched"
    restarted = call(dict(op="preview", words="Probe reserved", source="fixture/reserved"))
    assert restarted["submit"]["request"] != pending["reserved"]
    assert call(restarted["submit"])["delivery"] == "received"
    assert call(dict(op="recover", request=pending["reserved"])) == closed
    # Inject a conflicting authoritative receipt into the isolated test store.
    ticket = host.ticket(basis.plain("Different payload."), actor=p["actor"])
    ticket["request"] = pending["possible"]
    assert host.send(ticket)["delivery"] == "received"
    conflict = call(dict(op="recover", request=ticket["request"]))
    assert conflict["delivery"] == "conflict"
    print("Pre-dispatch stop, unknown outcome, lost successful reply and conflicting receipt checked", flush=True)


def verify(host, program, older=None):
    initial = host.head()["pin"]
    actor = host.head()["actor"]
    root = host.journal / "participant"
    profile = configure(root, program, host)

    def call(command=None, **kwargs):
        return invoke(program, profile, command, **kwargs)

    assert call(flag="--validate")["at"] == initial
    assert call(flag="--register")["argv"] == launch(program, profile)
    call(dict(op="look", question="How?", clue="startup", project=host.project), error=True)
    call(dict(op="focus", query=dict(name="west")), error=True)
    call(dict(op="recover", retry=True, request="bad"), error=True)
    words = dict(op="preview", words="Check startup timing.", source="check/7", revision="v1")
    draft = call(words)
    assert call(draft["decline"])["delivery"] == "declined"
    assert host.head()["pin"] == initial and not list((root / "outbox").iterdir())
    call(dict(draft["submit"], draft=dict(words="Changed content")), error=True)
    assert not list((root / "outbox").iterdir())
    sentence = call(draft["submit"])
    assert sentence["delivery"] == "received"
    assert call(dict(op="recover", request=sentence["request"])) == sentence
    assert call(flag="--pending") == dict(pending=[])
    assert "submit" not in call(words)
    call(draft["submit"], error=True)
    observed = dict(op="preview", original=dict({k: v for k, v in ORIGINAL.items() if k != "kind"},
                                                execution=dict(ORIGINAL["execution"], run="wall"),
                                                conditions=["timing"]),
                    changes=dict(kind="observation"))
    before = call(observed)
    assert before["mode"] == "observe"
    result = call(before["submit"])
    assert result["delivery"] == "received"
    original = result["receipt"]
    measured = call(dict(op="look", clue="startup", question="Did isolation start early?"), flag="--measure")
    report = measured["result"]
    assert measured["work"]["native"]["calls"] > 0 and measured["work"]["response_bytes"] == len(encode(report))
    print("Catalog lookup", measured["work"], flush=True)
    assert original in [m["receipt"] for m in report["matches"]]
    found = [call(read) for read in report["reads"]]
    assert any(item["account"]["digest"] == result["finding"] for item in found)
    alternative = dict(op="preview", at=report["at"], mode="alternative", receipt=original, changes=READING)
    meaning = call(alternative)
    assert meaning["inherited"]["passage"] == ORIGINAL["passage"]
    assert meaning["record"]["previous"] is None
    proposal = call(meaning["submit"])["receipt"]
    prior = dict(op="preview", at=host.head()["pin"], mode="correct", receipt=proposal,
                 changes=dict(proposition="Late activation."))
    first = call(call(prior)["submit"])["receipt"]
    next_draft = call(dict(prior, at=host.head()["pin"], changes=dict(proposition="Monitor lag.")))
    assert next_draft["reach"]["successors"] == [first] and next_draft["reach"]["creates_fork"]
    second = call(next_draft["submit"])["receipt"]
    current = call(dict(op="look", clue="ambiguous", question="What happened?"))
    assert current["forks"][proposal] == [first, second]
    assert host.head()["actor"] == actor
    print("Catalog discovery, protected write, independent alternatives and fork checked", flush=True)
    interrupts(program, profile, host, older)
    investigate(host, program)


def investigate(host, program):
    root = host.journal / "focused"
    _, origins = prepare(host)
    view = setup(host, host.journal / "view", origins, "no-save")
    view.update(grant="case", generation="original")
    host.view = view
    decision = dict(use="waiver", question="west", owner=host.head()["actor"], recipient="recipient",
                    route="queue", source="checklist/waiver", revision="v1", authority="owners", until=END)
    profile = configure(root, program, host, decision=decision)

    def call(command, **kwargs):
        return invoke(program, profile, command, **kwargs)

    oriented = call(dict(op="orient", clue="west"))
    measured = invoke(program, profile, oriented["reads"][0], flag="--measure")
    first = measured["result"]
    assert measured["work"]["focus"]["calls"] <= measured["work"]["native"]["calls"]
    print("Focused lookup", measured["work"], flush=True)
    opened, refreshed = (call(read) for read in first["reads"])
    assert set(opened["originals"]) == set(origins) and refreshed["at"] == first["at"]
    query = dict(name="west")
    prepared = call(dict(op="prepare", query=query))["prepared"]
    check = dict(op="check", prepared=prepared)
    assert not call(check)["hold"]
    host.leave("Unrelated change.", "unrelated", "v2")
    assert not call(check)["hold"]
    item = dict(op="record", prepared=prepared,
                choice=dict(date=upkeep.clock(), position="provisional", grounds="Inspect first",
                            source="decision/4", revision="a", passage="Wait."))
    assert call(item)["recorded"]
    original = view["queries"]["west"]["scope"]
    view["queries"]["west"]["scope"] = view["focus"]["variants"]["west"]["independent"]
    set_view(profile, view)
    stale = call(check)
    assert stale["hold"] and "answer" not in stale
    new = call(stale["refresh"])
    view["queries"]["west"]["scope"] = original
    set_view(profile, view)
    assert call(dict(check, prepared=new["prepared"]))["hold"]
    assert upkeep.contribute(host, OBJECTION)["delivery"] == "received"
    assert call(check)["hold"]
    assert call(item)["hold"]
    fresh = call(stale["refresh"])
    assert fresh["answer"]["selected"]["route"]["impact"] != "survives"
    update(profile, "decision", dict(decision, route="moved"))
    assert call(dict(check, prepared=fresh["prepared"]))["reasons"] == ["mandate"]
    print("Focused selectors, owner report, quiet repeat, mandate, evidence and definitions checked", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--older-client", type=Path)
    parser.add_argument("--scale", action="store_true")
    args = parser.parse_args()
    exe = args.client.resolve(strict=True)
    with (disposable_server() if args.postgres else nullcontext()) as server, TemporaryDirectory() as tmp:
        root = Path(tmp)
        program = root / "reader.pyz"
        basis.pack(program)
        home = root / "project"
        env = dict(SIMPLEX_HOME=str(home))
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
        with patch.dict(os.environ, env):
            _, run, _ = client(home, exe, server, "postgres")
            run("migrate")
            project = run("project", "create", "participation")["id"]
            dest = run("--project", project, "destination")["destination"]
            host = basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="case")
            if args.scale:
                fill(home / "simplex.sqlite", server[0] if server else None, project, 0, 100000)
                assert host.native("rebuild-catalog")["covered"] == 100000
            verify(host, program, args.older_client and args.older_client.resolve(strict=True))


if __name__ == "__main__":
    main()
