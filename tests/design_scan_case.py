"""Interrupt and resume a packed design investigation on fresh disposable projects."""
import argparse
from contextlib import closing, nullcontext
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import UUID, uuid4

from participate_case import (basis, client, configure, disposable_server, encode, environment,
                              fill, invoke, launch, upkeep)
from investigate import digest


# Public synthetic requirements fixed before either reader runs.
IDEAS = ["shared-upkeep", "successor-access", "dashboard", "restore", "install", "fixture"]
SCOPE = ["Keep design knowledge usable.", "Another maintainer must recover the correction.",
         "Consider a display for a growing backlog.", "Keep a backup.", "Check installation.",
         "Allow a disposable exercise."]
CORRECTION = "Maintain the shared project after each change. A disposable exercise alone is insufficient."


def finding(n):
    idea = IDEAS[n-1] if n <= len(IDEAS) else "background"
    passage = SCOPE[n-1] if n <= len(SCOPE) else "Example " + str(n)
    return upkeep.finding(dict(kind="observation", subjects=["design/1", "idea:" + idea],
                               source="purpose/" + str(n), revision="r1", passage=passage))


def receipt(n):
    return str(UUID(int=n))


def proposal(host, run):
    path = host.journal / "proposal.json"

    def record(**action):
        entry = dict(by="example planner", reason="Keep this test repeatable", action=action)
        path.write_bytes(encode(dict(basis=host.head()["pin"], source="example/plan", revision="r1", entry=entry)))
        return run("workstream", "--record", path, "--request", str(uuid4()))

    item = record(kind="proposal", intent="Demonstrate curation.", checks=[
        dict(id="copy", consumer="planner", outcome="A fresh sample works.", verify="Reopen the disposable copy.")])
    n = item["event"]
    record(kind="assess", proposal=n, check="copy", state="observed", next="Retain the test.")
    common = dict(by="example reviewer", revision="r1", source="example/review")
    return dict(proposal=n, receipt=item["receipt"], links={"shared-upkeep": ["copy"], "fixture": ["copy"]},
                reports=[dict(common, idea="shared-upkeep", state="weakened", reason=CORRECTION),
                         dict(common, idea="dashboard", state="deferred", reason="No backlog yet.",
                              revisit="When pending items no longer fit."),
                         dict(common, idea="restore", state="served", reason="The backup drill covers restoration.")])


def author(host, run):
    path = host.journal / "change.json"

    def publish(rid, base):
        path.write_bytes(encode(dict(project=host.project, base=base,
            claim=dict(id="handoff", kind="decision", text="Maintain access", scope="example"),
            holds="Keep access", reason="Check actor", unknown="Future changes", next="Inspect",
            inputs=[dict(receipt=rid, disposition="incorporated", reason="Exercise")],
            evidence=[dict(source="example", revision="r1", passage="Permit access", sha256="auto")])))
        run("publish", path, "--digest", run("preview", path)["digest"])

    publish(receipt(2), 0)
    replacement = run("note", "Access granted to the new participant.")["receipt"]
    publish(replacement, 1)
    old = upkeep.decode(dict(finding=finding(1)))
    correction = host.dispatch(upkeep.finding(dict(old, previous=receipt(1), revision="r2", passage=CORRECTION)))
    assert correction["delivery"] == "received"
    return replacement, correction["receipt"]


# Exit after the next page was retrieved, before the archive can commit it.
INTERRUPT = """
import os, runpy, subprocess, sys
sys.argv = sys.argv[1:]
native = subprocess.run
def intercept(args, **kwargs):
    result = native(args, **kwargs)
    if 'changes' in args and '--after' in args and args[args.index('--after')+1].endswith(':500'):
        assert result.returncode == 0
        os._exit(71)
    return result
subprocess.run = intercept
runpy.run_path(sys.argv[0], run_name='__main__')
"""


def reconstruct(host, at):
    # Independent native routes with different paging boundaries. No catalog,
    # projection, private cache, changes feed or investigator-supplied selectors.
    def read(name, field):
        rows, args = [], ["--at", at]
        while True:
            result = host.native(name, "--limit", "127", *args)
            assert result["pin"] == at and result["project"] == host.project
            rows.extend(result[field])
            if not result["next_cursor"]:
                return rows
            args = ["--cursor", result["next_cursor"]]

    receipts, history = read("inbox", "receipts"), read("history", "revisions")
    assert sorted(r["event"] for r in receipts + history) == list(range(1, int(at.split(":")[-1])+1))
    return {r["receipt"]: r for r in receipts}, history


def work_rechecks(home, exe, server, program, run):
    """Isolate proposal changes from both the inventory and ordinary traffic."""
    project = run("project", "create", "work-recheck")["id"]
    destination = run("--project", project, "destination")["destination"]

    def scoped(*args):
        return run("--project", project, "--expect-destination", destination, *args)

    host = basis.Host(exe, "case" if server else "local", project, destination, journal=home)
    fill(home / "simplex.sqlite", server and server[0], project, 0, 3, finding=finding)
    work = proposal(host, scoped)
    directory = home / "check-view"
    directory.mkdir(mode=0o700)
    host.view = dict(directory=str(directory), project=project, actor=host.head()["actor"], grant="case",
                     audience="team", destination=destination, generation="original", focus={})
    reader = configure(home / "check-reader", program, host, writes=False)
    requests = [dict(op="design", work=work), dict(op="design", history=True, work=work)]

    def repeat(old):
        return [invoke(program, reader, prior.get("recheck", dict(request, before=prior["ref"])))
                for prior, request in zip(old, requests)]

    first = [invoke(program, reader, request) for request in requests]
    assert all(not r["gaps"] for r in first)
    scoped("note", "Unrelated audit.")
    quiet = repeat(first)
    for prior, result in zip(first, quiet):
        assert result["at"] != prior["at"] and result["work"] == prior["work"]
        assert result["changes"]["changed"] == []
    previous, = quiet[0]["work"]["stream"]["reports"]["copy"]["reports"]
    action = dict(kind="assess", proposal=work["proposal"], check="copy", replaces=previous,
                  state="contradicted", next="Check the restored copy.")
    entry = dict(by="example reviewer", reason="The copy lost the update.", action=action)
    path = home / "assessment.json"
    path.write_bytes(encode(dict(basis=host.head()["pin"], source="example/check", revision="r2", entry=entry)))
    scoped("workstream", "--record", path, "--request", str(uuid4()))
    for prior, result in zip(quiet, repeat(quiet)):
        assert result["changes"]["changed"] == ["work"] and not result["gaps"]
        stream = result["work"]["stream"]
        assert stream["version"] != prior["work"]["stream"]["version"]
        assert stream["reports"]["copy"]["reported"] == "contradicted"
        assert stream["consumers"]["copy"]["unproven"] == ["copy"]
    print("Both routes distinguished an unrelated arrival from a replaced assessment", flush=True)


def exercise(root, exe, server, all_pages):
    home = root / "home"
    _, run, select = client(home, exe, server, "postgres")
    run("migrate")
    program = root / "reader.pyz"
    basis.pack(program)
    work_rechecks(home, exe, server, program, run)
    project = run("project", "create", "design-history")["id"]
    destination = run("--project", project, "destination")["destination"]
    select(project)
    host = basis.Host(exe, "case" if server else "local", project, destination, journal=home, reporter="example")
    limited = configure(root / "limited", program, host, writes=False)
    fill(home / "simplex.sqlite", server and server[0], project, 0, 513, finding=finding)
    assert host.head()["pin"] == f"at:{project}:0:513"
    work = proposal(host, run)
    replacement, correction = author(host, run)
    run("note", "Intentionally unrelated.")
    pin = host.head()["pin"]
    request = dict(op="design", history=True, work=work, idea="shared-upkeep")
    assert invoke(program, limited, dict(op="design"))["gaps"]
    invoke(program, limited, request, error=True)
    invoke(program, limited, flag="--exercise-history", error=True)

    def profile(name):
        directory = root / (name + "-view")
        directory.mkdir(mode=0o700)
        host.view = dict(directory=str(directory), project=project, actor=host.head()["actor"], grant="case",
                         audience="team", destination=destination, generation="original", focus={})
        return configure(root / name, program, host, writes=False)

    reader = profile("first")
    measured = []
    end = int(pin.split(":")[-1])
    plain = {"through", "remaining", "added", "writes", "continuity", "continuity_bytes"}

    def local(back=1):
        # Local work of a measured call, reported beside its response: retained events
        # decoded and hashed, then interpretations rebuilt and reused.
        return [measured[-back]["history"][k] for k in ("decoded", "hashed", "rebuilt", "reused")]

    def call(query, who=None):
        response = invoke(program, who or reader, query, flag="--measure")
        measured.append(response["work"])
        return response["result"]

    first = call(request)
    assert first["at"] == pin and first["hold"] and first["gaps"] and first["progress"]["through"] == 500
    assert not (set(first) & {"work", "inventory", "coverage", "ref", "items"})
    assert first["next"] == dict(request, at=pin) and local() == [0, 0, 0, 0]
    # A response reports its page as before and carries none of that local work.
    assert set(first["progress"]) == plain
    stopped = subprocess.run([sys.executable, "-I", "-c", INTERRUPT, *launch(program, reader)[2:]],
                             capture_output=True, env=environment(), input=encode(first["next"]), timeout=120)
    assert stopped.returncode == 71 and not stopped.stdout and not stopped.stderr, stopped
    withdrawal = run("note", "Permission expired.", "--withdraws", replacement)["receipt"]
    head = host.head()["pin"]
    completed = call(first["next"])
    assert completed["at"] == pin and completed["later"] == head and not completed["gaps"]
    assert completed["progress"]["added"] == end-500 and local() == [end, end, 1, 0]
    assert set(completed["progress"]) == plain
    assert completed["coverage"]["reached"] == 515 and completed["total"] == 2
    assert completed["items"][0]["standing"] == "successor reported"
    assert completed["items"][1]["receipt"] == correction and completed["items"][1]["passage"] == CORRECTION
    result = completed["work"]
    assert not result["stream"]["consumers"]["copy"]["unproven"]
    assert result["concerns"] == ["shared-upkeep"] and result["links_without_assessment"] == ["fixture"]
    assert "successor-access" in result["unmapped"] and {"dashboard", "restore"}.isdisjoint(result["unmapped"])
    assert result["reports"] == work["reports"]
    assert completed["recheck"] == dict(request, before=completed["ref"])
    current = call(completed["recheck"])
    assert current["at"] == head and current["progress"]["added"] == 1
    # One reconstruction at the new cutoff. The earlier one is reused for the comparison.
    assert local() == [end+1, end+1, 1, 1]
    assert current["changes"]["changed"] == ["inventory"]
    assert current["changes"]["added"] == [withdrawal]
    assert set(current["changes"]["revised"]) == {replacement, receipt(2)}
    assert receipt(5) not in current["changes"]["revised"]
    replay = call(first["next"])
    assert local() == [0, end+1, 0, 1]
    assert ({k: v for k, v in replay.items() if k != "progress"} ==
            {k: v for k, v in completed.items() if k != "progress"})
    print("Four completed responses excluding setup and interrupted call", measured, flush=True)
    print("Per-response progress", [r["progress"] for r in (first, completed, current)], flush=True)
    assert invoke(program, reader, flag="--exercise-history")["progress"]["remaining"] == 0

    originals, history = reconstruct(host, head)
    assert len(originals) == 519 and len(history) == 2
    # Reach the change through offered reads alone, from an ordinary question.
    consult = call(dict(op="consult", question="Can a new participant rely on this plan?"))
    # No history was read, so no local work is reported. That is not a zero.
    assert "history" not in measured[-1]
    broad = call(next(r for r in consult["reads"] if r.get("history")))
    linked = call(next(r for r in broad["reads"] if r.get("receipt") == receipt(2)))
    review = call(next(r for r in linked["reads"] if r.get("claim") == "handoff"))
    assert review["items"] == history
    # Every read still hashes all retained events. Only an opened receipt decodes one.
    assert [local(3), local(2), local()] == [[0, end+1, 0, 1], [1, end+1, 0, 1], [0, end+1, 0, 1]]
    opened = call(next(r for r in review["reads"] if r["receipt"] == replacement))
    assert opened["items"][0]["standing"] == "check withdrawal"
    assert opened["original"] == dict(originals[replacement], kind="receipt")
    contrary = call(next(r for r in opened["reads"] if r.get("receipt") == withdrawal))
    assert contrary["original"] == dict(originals[withdrawal], kind="receipt")
    assert call(dict(op="design", history=True, idea="install"))["items"][0]["standing"] == "reported"
    # Rebuild the shared catalog only in this disposable test. The same-key
    # overflow still defeats a bounded read. A cold full reader must agree.
    host.native("rebuild-catalog")
    assert invoke(program, limited, dict(op="design"))["gaps"]
    other = profile("cold")
    next_read = invoke(program, other, dict(op="design", history=True))
    # Unmeasured, the same route answers in the same form.
    assert next_read["hold"] and set(next_read["progress"]) == plain
    fresh = call(next_read["next"], other)
    assert fresh["inventory"] == current["inventory"] and not fresh["gaps"]
    assert fresh["total"] == current["coverage"]["reached"] == 516
    assert local() == [end+1, end+1, 1, 0]
    if all_pages:
        # Expected population fixed independently of design traversal. Exactly
        # the initial 513, the structured correction and both linked notes.
        wanted = {receipt(i) for i in range(1, 514)} | {correction, replacement, withdrawal}
        received = {}
        pages = decoded = 0
        while True:
            assert fresh["at"] == head and fresh["inventory"] == current["inventory"]
            pages += 1
            decoded += measured[-1]["history"]["decoded"]
            for card in fresh["items"]:
                rid = card["receipt"]
                assert rid not in received
                received[rid] = card["finding"]
            if not fresh["next"]:
                break
            fresh = call(fresh["next"], other)
            assert local() == [0, end+1, 0, 1]
        assert received == {rid: digest(originals[rid]["finding"]) for rid in wanted}
        assert decoded == end+1
        print("All", len(received), "card digests agree with independent native inbox.", pages,
              "pages decoded", decoded, "retained events once and hashed all of them each time", flush=True)
    # A changed event outside the requested page still refuses a read that could reuse its interpretation.
    with closing(sqlite3.connect(root / "first-view" / "design.sqlite")) as db, db:
        assert db.execute("UPDATE events SET raw=replace(raw, 'Example 300', 'Example 30x') "
                          "WHERE event=300").rowcount == 1
    invoke(program, reader, first["next"], error=True)
    assert host.head()["pin"] == head
    print(host.base[2], "validated same-key overflow, unindexed history, interruption, later withdrawal,"
          " neighboring use, cold reconstruction, reuse and damage outside the page", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--all-pages", action="store_true", help="Compare each returned card to the pinned inbox.")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp, (disposable_server() if args.postgres else nullcontext()) as server:
        root = Path(tmp)
        env = dict(SIMPLEX_HOME=str(root / "home"), COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
        with patch.dict(os.environ, env):
            exercise(root, args.client.resolve(strict=True), server, args.all_pages)


if __name__ == "__main__":
    main()
