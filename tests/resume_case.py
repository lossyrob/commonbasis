"""Two repeat decisions and their protected return on a disposable project."""
import argparse
from contextlib import nullcontext
from copy import deepcopy
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from focus_cost import basis, client, disposable_server, packed, prepare, setup, upkeep, OBJECTION
from participate_case import configure, invoke, set_view, update
from stewardship_case import END
from investigate import digest, encode
import inquiry


def seed_plan(host):
    """The endpoint and transition obligations from tests/reconcile.py."""
    source = "src/return.rs"
    root = host.journal / "plan"
    root.mkdir(mode=0o700)
    if not host.view:
        host.view = dict(directory=str(root), project=host.project, destination=host.destination,
                         actor=host.head()["actor"], grant="case", audience="team",
                         generation="original", focus={})
    path = root / "entry.json"

    def publish(key, text, links=()):
        note = host.leave(text, "decisions")["receipt"]
        base = int(host.head()["pin"].split(":")[2])
        draft = dict(
            project=host.project, base=base, claim=dict(id=key, kind="condition", text=text,
                                                       scope="cutover", links=links),
            holds="Retain both clients.", reason=text, unknown="Other clients", next="Check builds.",
            inputs=[dict(receipt=note, disposition="incorporated", reason=text)],
            evidence=[dict(source=source, revision=str(base + 1), passage=text, sha256="auto")])
        path.write_bytes(encode(draft))
        preview = host.native("preview", str(path))
        host.native("publish", str(path), "--digest", preview["digest"])
        return base + 1

    retention = publish("retention", "Keep the original database until the second reader returns.")
    context = publish("context", "An older rehearsal.")
    links = [dict(target="retention", revision=retention, kind="depends_on", reason="Allow rollback."),
             dict(target="context", revision=context, kind="mentions", reason="Background only.")]
    publish("two-way", "Lookups are visible from both clients.", links)
    pin = host.head()["pin"]

    def result(key, revision, state="observed", **kw):
        return dict(outcome=key, source="release/log", revision=revision, state=state,
                    by="release owner", reason="See the dated cutover entry.", **kw)

    plan = dict(
        basis=pin, source=source, intent="Account for lookups while changing clients.",
        outcomes=[
            dict(id="reverse", change="B sees A.", requires=["store"], claims=["two-way"],
                 check="Compare A's returned digest on B."),
            dict(id="store", change="The store accepts lookups.", check="Match a read locally."),
            dict(id="forward", change="A sees B.", requires=["store"], check="Match B on A."),
            dict(id="interval", change="The intervening lookup is recorded.",
                 check="Match the caller output during the switch, including older clients.")],
        uses=[dict(consumer="local", needs=["store"]),
              dict(consumer="both", needs=["forward", "reverse"]),
              dict(consumer="audit", needs=["interval", "forward", "reverse"])],
        proposals=[dict(id="upgraded", offers=["store", "forward", "reverse", "interval"]),
                   dict(id="rolling", offers=["store", "forward", "reverse"])],
        results=[result("store", "00:01"), result("forward", "00:02"),
                 result("reverse", "00:03", "deferred"), result("reverse", "00:04", replaces=3)])
    path.write_bytes(encode(plan))
    recorded = subprocess.run([*host.base, "note", "Proposed cutover and return", "--source", source,
                               "--revision", "v1", "--basis", pin, "--retain", str(path)],
                              capture_output=True, check=True, timeout=90,
                              env=dict(os.environ, COMMONBASIS_ACTIVITY="off"))
    receipt = basis.strict(recorded.stdout)["receipt"]
    path.unlink()
    return dict(receipt=receipt, consumer="audit", through=4)


def seed_west(host):
    _, origins = prepare(host)
    host.view = setup(host, host.journal / "west", origins, "no-save")
    host.view.update(grant="case", generation="original")
    host.view["queries"]["west"]["key"] = ["event"]
    return dict(name="west", use="waiver")


def mandate(host, query):
    return dict(use=query.get("use", query.get("consumer")), question=query.get("name", query.get("receipt")),
                owner=host.head()["actor"], recipient="receiver", route="queue",
                source="src/return.rs" if "receipt" in query else "checklist/waiver",
                revision="v1", authority="owners", until=END,
                **(dict(results_through=query["through"]) if "receipt" in query else {}))


def exercise(host, program, query):
    decision = mandate(host, query)
    profile = configure(host.journal / ("reader-" + decision["question"]), program, host, decision=decision)
    request = dict(op="resume", query=query)
    initial = packed(program, host, request)
    assert not initial["answer"]["assessment"]
    again = dict(request, before=initial["ref"])
    assert packed(program, host, again)["answer"]["changed"] == []
    repeat = dict(op="resume", before=initial["ref"])
    assert packed(program, host, repeat) == dict(at=initial["at"], unchanged=True)
    invalid = dict(repeat, before=dict(initial["ref"], digest="a" * 64))
    assert packed(program, host, invalid)["answer"]["incomplete"]
    originals = packed(program, host, dict(request, op="expand-return", cell="sources"))
    assert originals["events"] and "answer" not in originals

    def call(command, **kwargs):
        return invoke(program, profile, command, **kwargs)

    prepare_read = dict(op="prepare-return", query=query)
    first = call(prepare_read)
    assert not first["hold"], first
    token = dict(op="check-return", prepared=first["prepared"], answer=first["answer"])
    assert not call(token)["hold"]
    assert call(dict(token, answer=dict(first["answer"], work={})))["reasons"] == ["display"]
    update(profile, "decision", dict(decision, recipient="moved"))
    assert call(token)["reasons"] == ["mandate"]
    update(profile, "decision", decision)
    assert host.leave("Handbook annotation.", "other", "v2")["delivery"] == "received"
    assert not call(token)["hold"]
    assert packed(program, host, repeat) == dict(at=host.head()["pin"], unchanged=True)
    wrong = dict(repeat, before=dict(initial["ref"], at=host.head()["pin"]))
    assert packed(program, host, wrong)["answer"]["incomplete"]
    choice = dict(date=upkeep.clock(), position="provisional", grounds="Confirm coverage.",
                  source="decision/7", revision="a", passage="Owner review remains open.")
    saved = call(dict(token, op="record-return", choice=choice))
    checked = call(prepare_read)
    assert checked["answer"]["assessment"]["recorded"] == saved["recorded"]
    assert checked["answer"]["assessment"]["at"] == first["at"]
    assert checked["answer"]["changed"] == [], checked
    now = dict(op="check-return", prepared=checked["prepared"], answer=checked["answer"])
    assert not call(now)["hold"]
    if "receipt" in query:
        work = checked["answer"]["work"]
        assert work["interval"]["state"] == "unverified" and work["reverse"]["state"] == "observed"
        assert checked["answer"]["missing_from"] == dict(rolling=["interval"], upgraded=[])
        assert "retention" in checked["answer"]["prerequisites"]
        earlier = packed(program, host, dict(request, query=dict(query, through=3)))
        changed = packed(program, host, dict(request, before=earlier["ref"]))
        assert changed["answer"]["previous"]["reverse"]["state"] == "deferred"
        assert set(changed["answer"]["previous"]) == {"reverse"}
        subprocess.run([*host.base, "note", "Use the later plan.", "--withdraws", query["receipt"]],
                       capture_output=True, check=True, timeout=90, env=dict(os.environ, COMMONBASIS_ACTIVITY="off"))
        assert call(now)["hold"]
        assert "replies" in packed(program, host, repeat)["answer"]["changed"]
        for _ in range(2):
            reply = call(prepare_read)
            assert reply["hold"] and reply["answer"]["replies"] and "replies" in reply["answer"]["changed"]
        print("Plan prefixes, assessment, withdrawal and transition checks", host.base[2], flush=True)
        return
    assert checked["answer"]["rows"] == 0
    short = dict(op="resume", probe=initial["probe"])
    assert call(short) == dict(at=host.head()["pin"], unchanged=True)
    # A different interpretation of the second drill changes the reason for keeping the goal.
    view = host.view
    view["focus"]["history"] = [digest(inquiry.recipe(view, "west"))]
    view["queries"]["earlier"] = deepcopy(view["queries"]["west"])
    view["queries"]["west"]["scope"] = view["focus"]["variants"]["west"]["independent"]
    set_view(profile, view)
    assert call(now)["hold"]
    assert call(short)["incomplete"]
    assert "evidence" in packed(program, host, repeat)["answer"]["changed"]
    changed = call(prepare_read)
    assert "evidence" in changed["answer"]["changed"] and changed["at"] == checked["at"]
    use = upkeep.contribute(host, OBJECTION)
    assert use["delivery"] == "received"
    assert call(dict(now, prepared=changed["prepared"], answer=changed["answer"]))["hold"]
    for _ in range(2):
        reply = call(prepare_read)
        answer = reply["answer"]
        assert answer["assessment"]["at"] == first["at"] and "search" in answer["changed"]
        assert answer["previous_rows"] == 0 and answer["rows"] == 1
        assert answer["work"]["goal"]["state"] == "supported" and answer["work"]["goal"]["by"] == [["second"]]
        assert answer["work"]["cite:first"]["state"] != "supported"
        assert answer["work"]["cite:second"]["state"] == "supported"
    for cell in ("old/old", "new/old", "old/new", "new/new"):
        pair = call(dict(again, op="expand-return", cell=cell))
        assert pair["originals"]["wiring"]["status"] == "opened"
        assert bool(pair["reading"]["matches"]) == cell.startswith("new/")
    for action in ("challenges", "withdraws", "corrects", "unreadable"):
        rid = host.leave("Accept one witness.", "mandate/owner", "rev-1")["receipt"]
        row, = host.read(host.head()["pin"], ["receipt:" + rid])["reports"]
        source = dict(source="mandate/owner", revision="rev-1", digest=digest("Accept one witness."),
                      receipt=rid, finding=digest(row["finding"]))
        inputs = dict(format=1, objective="Check restoration", scope="West", why="Check the drill",
                      rule="one witness", artifact="v1", sources=[source])
        update(profile, "decision", dict(decision, returning=inputs))
        read = call(prepare_read)
        assert not read["hold"], read
        check = dict(op="check-return", prepared=read["prepared"], answer=read["answer"])
        assert host.leave("Other work.", "unrelated")["delivery"] == "received"
        assert not call(check)["hold"]
        # Even a nominal corroboration cannot clear an unreadable linked envelope.
        relation = "corroborates" if action == "unreadable" else action
        words = upkeep.MARK + "{" if action == "unreadable" else "Check the source."
        subprocess.run([*host.base, "note", words, "--" + relation, rid],
                       capture_output=True, check=True, timeout=90, env=dict(os.environ, COMMONBASIS_ACTIVITY="off"))
        assert call(check)["hold"] and call(dict(check, op="record-return", choice=choice))["hold"]
        replacement = call(prepare_read)
        field = "gaps" if action == "unreadable" else "replies"
        assert replacement["hold"] and replacement["answer"]["source_review"][field], action
    print("Checked goal, citation, new match, rule, recipient, display, withdrawal and dated owner return",
          host.base[2], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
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
            for seed in (seed_plan, seed_west):
                project = run("project", "create", seed.__name__)["id"]
                dest = run("--project", project, "destination")["destination"]
                host = basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="case")
                exercise(host, program, seed(host))


if __name__ == "__main__":
    main()
