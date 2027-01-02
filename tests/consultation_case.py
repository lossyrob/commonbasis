"""Run decision-first consultation from a registered tool. Disposable stores only."""
import argparse
from contextlib import closing, nullcontext
from copy import deepcopy
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import zipfile

from participate_case import (basis, client, disposable_server, END, environment, fill, invoke, launch,
                              STOP, encode)


ENTRY = dict(standing=[dict(source="purpose.md", revision="v1")],
             amendments=[dict(source="decisions.md", revision="v1")],
             claims=["direction"], terms=["dispatch"])


def setup(program, profile, data=None, *options, error=False):
    args = [sys.executable, "-I", str(program), "participant-setup", "--profile", str(profile), *options]
    run = subprocess.run(args, env=environment(), input=encode(data) if data else b"",
                         timeout=120, capture_output=True)
    if error:
        assert run.returncode and not run.stdout
        return
    assert not run.returncode and not run.stderr, run.stderr
    return basis.strict(run.stdout)


def register(program, profile, data, *options):
    proposal = setup(program, profile, data, *options)
    assert "secret" not in proposal["profile"] and not (profile.parent / "approval.json").exists()
    assert all(proposal["profile"][k] == value for k, value in data.items() if k != "until")
    assert proposal["profile"]["activity"] == proposal["profile"]["logging"] == "off"
    if "source-context" in proposal["profile"]["permissions"]:
        assert "thread reads" in proposal["access"] and "approved repository and history" in proposal["access"]
    assert setup(program, profile, None, "--inspect") == proposal
    invoke(program, profile, flag="--validate", error=True)
    setup(program, profile, None, "--authorize", "0"*64, error=True)
    setup(program, profile, None, "--authorize", proposal["approve"])
    assert invoke(program, profile, flag="--validate")["valid"]
    registration = invoke(program, profile, flag="--register")
    assert registration["argv"] == launch(program, profile)
    assert invoke(program, profile, flag="--exercise")["exercised"]

    def call(command, error=False):
        run = subprocess.run(registration["argv"], env=dict(os.environ, **registration["env"]),
                             input=encode(command), capture_output=True, timeout=180)
        assert not run.stderr and bool(run.returncode) == error, (command["op"], run.stderr, run.stdout[:200])
        return basis.strict(run.stdout)
    return call


def settings(host, grant):
    return dict(client=host.base[0], backend=host.base[2], home=os.environ["SIMPLEX_HOME"],
                project=host.project, destination=host.destination, actor=host.head()["actor"],
                reporter=host.reporter, audience="team", grant=grant, generation="original",
                until=END, entry=ENTRY)


def stdio(program, profile, expected, *, question="May we drop the contingency?", **context):
    descriptor = invoke(program, profile, flag="--register-stdio")["mcpServers"]["commonbasis"]
    command = [descriptor["command"], *descriptor["args"]]
    assert command[:-2] == launch(program, profile) and command[-2] == "--stdio"

    def talk(argv, requests):
        lines = [dict(jsonrpc="2.0", id=1, method="initialize", params=dict(protocolVersion="2025-11-25")),
                 dict(jsonrpc="2.0", method="notifications/initialized"),
                 dict(jsonrpc="2.0", id=2, method="tools/list", params={})]
        for name, arguments in requests:
            lines.append(dict(jsonrpc="2.0", id=len(lines), method="tools/call",
                              params=dict(name="commonbasis_" + name, arguments=arguments)))
        result = subprocess.run(argv, input=b"".join(encode(r) + b"\n" for r in lines), capture_output=True,
                                env=dict(os.environ, **descriptor["env"]), timeout=180, check=True)
        assert not result.stderr and str(profile).encode() not in result.stdout
        replies = [basis.strict(line) for line in result.stdout.splitlines()]
        assert [r["id"] for r in replies] == list(range(1, len(lines)))
        assert [t["name"] for t in replies[1]["result"]["tools"]] == ["commonbasis_consult", "commonbasis_read"]
        schema = replies[1]["result"]["tools"][0]["inputSchema"]
        assert schema["required"] == ["question"] and "work" in schema["properties"]
        return [r["result"] for r in replies[2:]]

    consult = ("consult", dict(question=question, **context))
    read = ("read", dict(request=encode(expected["reads"][0]).decode()))
    answer, follow, *errors = talk(command, [consult, read, ("read", dict(request='{"op":"submit"}')),
        ("consult", dict(question="Other project?", profile="other")), ("unknown", {})])
    assert basis.strict(answer["content"][0]["text"].encode()) == expected
    assert basis.strict(follow["content"][0]["text"].encode())["at"] == expected["at"]
    assert all(row["isError"] for row in errors)
    assert talk(command[:-1] + ["0" * 64], [consult])[0]["isError"]


def consulted(root, host, program, run):
    from margin_notes import exercise as margin_notes

    profile = root / "writer" / "profile.json"
    choice = dict(op="consult", question="How should we plan the order worker?")
    send = register(program, profile, dict(settings(host, "author"), permissions=["catalog", "sentence", "findings"]))
    first = send(choice)
    assert not first["gaps"] and not first["checked"]["available"]
    assert [r["group"] for r in first["sources"]] == ["standing", "amendments", "claims", "terms"]
    assert first["reads"][-1]["op"] == "search"
    assert send(first["decline"]) == dict(delivery="declined")
    assert host.head()["pin"] == first["at"]
    observation = dict(op="preview", original=dict(source="purpose.md", revision="v1", passage="Protect replay.",
                                                   subjects=["dispatch"]), changes={})
    preview = send(observation)
    assert preview["kind"] == "observation"
    receipt = send(preview["submit"])["receipt"]
    draft = send(dict(op="preview", kind="proposal", words="Retain one check.", source="decisions.md",
                      revision="v1"))
    assert draft["note"]["note"] == "[proposal] Retain one check."
    answer = send(draft["submit"])
    assert answer["delivery"] == "received"
    # Exercise real claim history independently of the task terms.
    path = root / "claim.json"
    path.write_bytes(encode(dict(project=host.project, base=0,
        claim=dict(id="direction", kind="decision", text="Protect replay", scope="local"),
        holds="Retain both", reason="Distinct clients", unknown="Other consumers", next="Inspect",
        inputs=[dict(receipt=answer["receipt"], disposition="incorporated", reason="Ordinary work")],
        evidence=[dict(source="decisions.md", revision="v1", passage="Retain one check.", sha256="auto")])))
    project = ["--project", host.project, "--expect-destination", host.destination]
    run(*project, "publish", path, "--digest", run(*project, "preview", path)["digest"])
    peer = register(program, root / "peer" / "profile.json", settings(host, "reader"))
    peer(observation, error=True)
    peer(dict(op="prepare", query=dict(name="anything")), error=True)
    later = peer(dict(op="consult", question="May we drop the contingency?"))
    assert later["at"] != first["at"]
    invoke(program, profile, flag="--register-stdio", error=True)
    stdio(program, root / "peer" / "profile.json", later)
    assert host.head()["pin"] == later["at"]
    purpose, amendment, claim, term = [peer(r["read"]) for r in later["sources"]]
    assert purpose["matches"][0]["receipt"] == receipt and term["matches"][0]["receipt"] == receipt
    assert amendment["matches"][0]["receipt"] == answer["receipt"]
    assert claim["history"][0]["change"]["claim"]["text"] == "Protect replay"
    assert peer(claim["reads"][0])["account"]["whole_reviewed"]
    assert peer(purpose["reads"][0])["original"]["receipt"] == receipt
    assert peer(purpose["reads"][1])["account"]["value"]["passage"] == "Protect replay."
    reference = send(dict(op="reference", at=later["at"], receipts=[receipt]))["reference"]
    assert choice["question"].encode() not in encode(reference) and b"secret" not in encode(reference)
    recheck = dict(op="recheck", reference=reference)
    assert not peer(recheck)["changes"]
    updated = deepcopy(ENTRY)
    updated["amendments"][0]["revision"] = "v2"
    amended = register(program, root / "new-guide" / "profile.json", dict(settings(host, "changed"), entry=updated))
    result = amended(recheck)
    assert result["changes"] == ["entry"] and result["at"] == reference["at"]
    assert amended(result["reads"][0])["sources"][1]["revision"] == "v2"
    assert host.leave("Independent change.", "unrelated", "v1")["delivery"] == "received"
    assert not peer(recheck)["changes"]
    challenge = send(dict(op="preview", mode="cite", receipt=receipt, at=host.head()["pin"],
                          changes=dict(kind="objection", proposition="One check may miss recovery.",
                                       scope="release", check="Exercise a separate store.")))
    assert challenge["kind"] == "objection"
    objection = send(challenge["submit"])["receipt"]
    result = peer(recheck)
    assert result["linked_changes"] == [objection] and any(c["kind"] == "objection" for c in result["causes"])
    margin_notes(host, send, peer, run)
    print("Two grants, decision-only entry, claim, literal lookup, named inputs, changed guide and objection checked",
          flush=True)
    return profile, send, receipt


def lose_reply(program, profile, submit):
    private = basis.strict(profile.read_bytes())
    command = [sys.executable, "-I", "-c", STOP, "lost", private["outbox"], *launch(program, profile)[2:]]
    stopped = subprocess.run(command, input=encode(submit), env=environment(), capture_output=True, timeout=180)
    assert stopped.returncode == 73 and not stopped.stdout


def interrupted(root, program, profile, send, host):
    note = dict(op="preview", words="Use the exact original.", source="lost", revision="v1")
    submit = send(note)["submit"]
    lose_reply(program, profile, submit)
    at = host.head()["pin"]
    # Distinct approved archive bytes. Keep the rollback route and journal intact.
    updated = root / "next.pyz"
    basis.pack(updated)
    with zipfile.ZipFile(updated, "a") as archive:
        archive.comment = b"upgrade exercise"
    new_profile = root / "upgrade" / "profile.json"
    upgraded = register(updated, new_profile, dict(client=host.base[0]), "--upgrade", str(profile))
    retry = upgraded(note)
    assert "submit" not in retry and retry["pending"] == dict(request=submit["request"], delivery="unknown")
    found = upgraded(retry["recover"])
    assert found["delivery"] == "received" and found["receipt"] in retry["repeats"]
    assert send(retry["recover"]) == found
    assert not invoke(updated, new_profile, flag="--pending")["pending"] and host.head()["pin"] == at
    print("Lost successful reply reconciled after archive upgrade and rollback", flush=True)


def count_index_entries(host):
    for note in ("dispatch replay", "dispatch"):
        assert host.leave(note)["delivery"] == "received"
    keys = ["word:dispatch", "word:replay", "term:upkeep:word:dispatch"]
    before = host.native("catalog", data=dict(keys=keys))
    assert before["cost"]["hits"] == 0 and len(before["result"]["reports"]) == 2
    host.native("rebuild-catalog")
    after = host.native("catalog", data=dict(keys=keys))
    assert after["cost"]["hits"] == 3 and after["result"] == before["result"]


def broad(root, program, host, server, older):
    call = register(program, root / "second" / "profile.json",
                    dict(settings(host, "second"), entry=dict(standing=[dict(source="brief", revision="1")],
                         amendments=[dict(source="amendment", revision="2")], terms=["orchard"])))
    assert call(dict(op="consult", question="Plan next year."))["sources"][-1]["words"] == "orchard"
    fill(host.journal / "simplex.sqlite", server[0] if server else None, host.project, 0, 513)
    assert host.native("rebuild-catalog")["covered"] == 513
    result = call(dict(op="search", words="background"))
    assert result["gaps"] and result["total"] is None
    exact = call(dict(op="locate", source="file/00000007"))
    assert exact["total"] == 1 and exact["matches"][0]["event"] == 7
    writer = basis.Host(older or host.base[0], host.base[2], host.project, host.destination, journal=host.journal)
    for i in range(7):
        assert writer.leave("orchard check", "brief", str(i))["delivery"] == "received"
    page = call(dict(op="locate", source="brief"))
    assert page["total"] == 7 and len(page["matches"]) == 6 and page["index"]["hits"] == 0
    continuation = page["reads"][-1]
    assert len(call(continuation)["matches"]) == 1
    host.native("rebuild-catalog")
    refreshed = call(dict(op="locate", source="brief"))
    assert page["matches"] == refreshed["matches"] and refreshed["index"]["hits"] == 7
    print("Second project, >512 candidates, exact lookup, paging and index counters checked",
          "(older writer)" if older else "(current writer)", flush=True)


def restore(root, program, host, server, receipt, older):
    """Capture after the challenge and a possible older append. Read independently in a new generation."""
    host.native("rebuild-catalog")
    writer = basis.Host(older or host.base[0], host.base[2], host.project, host.destination, journal=host.journal)
    extra = writer.leave("Recheck after restore.", "purpose.md", "v2")["receipt"]
    pin = host.head()["pin"]
    expected = host.read(pin, ["receipt:" + receipt, "receipt:" + extra])["reports"]
    first = invoke(program, root / "peer" / "profile.json", dict(op="reference", at=pin, receipts=[receipt]))
    copy = root / "copy"
    if server:
        subprocess.run(["docker", "exec", server[0], "sh", "-ec", """
            pg_dump -U postgres -Fc -f /tmp/consult.dump --exclude-table='simplex_catalog_v2*' postgres
            createdb -U postgres restored
            pg_restore --exit-on-error -U postgres -d restored /tmp/consult.dump
            psql -U postgres -d restored -v ON_ERROR_STOP=1 -c 'ALTER DATABASE postgres ALLOW_CONNECTIONS false'
        """], check=True)
    _, run, _ = client(copy, host.base[0], server, "restored")
    if not server:
        source = host.journal / "simplex.sqlite"
        with closing(sqlite3.connect(source)) as db, closing(sqlite3.connect(copy / source.name)) as dest:
            db.backup(dest)
            dest.executescript("DROP TABLE simplex_catalog_v2; DROP TABLE simplex_catalog_v2_head;")
        source.rename(host.journal / "offline.sqlite")
    destination = run("--project", host.project, "destination")["destination"]
    assert destination != host.destination
    with patch.dict(os.environ, SIMPLEX_HOME=str(copy)):
        restored = basis.Host(host.base[0], host.base[2], host.project, destination, journal=copy)
        assert restored.head()["pin"] == pin
        for i in range(2):
            settings_copy = dict(settings(restored, "isolated-" + str(i)), generation="restored")
            call = register(program, root / ("restored-" + str(i)) / "profile.json", settings_copy)
            call(dict(op="recheck", reference=first["reference"]), error=True)
            evidence = call(dict(op="locate", source="purpose.md"))
            assert {receipt, extra} <= {r["receipt"] for r in evidence["matches"]}
            assert [call(dict(op="original", at=pin, receipt=row["receipt"]))["original"]
                    for row in expected] == expected
            fresh = call(dict(op="reference", at=pin, receipts=[receipt, extra]))
            assert call(dict(op="recheck", reference=fresh["reference"]))["originals_verified"] == [receipt, extra]
            if i == 0:
                restored.native("rebuild-catalog")
    print("Isolated restore, generation rotation, authoritative receipts before and after rebuild checked", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--older-client", type=Path)
    args = parser.parse_args()
    exe = args.client.resolve(strict=True)
    with (disposable_server() if args.postgres else nullcontext()) as server, TemporaryDirectory() as tmp:
        root = Path(tmp)
        program, home = root / "reader.pyz", root / "project"
        basis.pack(program)
        env = dict(SIMPLEX_HOME=str(home))
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
        with patch.dict(os.environ, env):
            _, run, _ = client(home, exe, server, "postgres")
            run("migrate")

            def create(name):
                project = run("project", "create", name)["id"]
                dest = run("--project", project, "destination")["destination"]
                return basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="case")

            count_index_entries(create("index-example"))
            host = create("orders")
            profile, send, receipt = consulted(root, host, program, run)
            interrupted(root, program, profile, send, host)
            older = args.older_client and args.older_client.resolve(strict=True)
            broad(root, program, create("crop"), server, older)
            restore(root, program, host, server, receipt, older)


if __name__ == "__main__":
    main()
