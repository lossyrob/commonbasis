"""Check the joint path in new disposable projects. No ordinary-use claim."""
import argparse
from contextlib import closing, nullcontext
from copy import copy
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch

from focus_cost import basis, client, disposable_server, packed, upkeep
from participate_case import configure, invoke, set_view, update
from stewardship_case import registration, START, END
from investigate import digest
import application
import inquiry


FIRST = dict(issuer="fixture", project="archive", run="17", attempt="1")
SECOND = dict(FIRST, run="18")
USE = "waiver"
NAME = "archive"


def report(name):
    return dict(source="captures/" + name, revision="r1", subjects=["archive"],
                passage="Archive restored from the selected backup. Capture " + name,
                execution=FIRST if name != "C" else SECOND)


def source(host, receipt):
    row, = host.read(host.head()["pin"], ["receipt:" + receipt])["reports"]
    assert row["receipt"] == receipt
    return row


def declaration(row, capture, correction=None):
    result = dict(at=row["event"], finding=digest(row["finding"]), status="inspected",
                  by="archive owner", date=START, grounds="Inspected the fixture's recording manifest.",
                  scope="Archive exercises", limits="The supplied recordings only.",
                  origins=dict(capture=capture))
    if correction:
        result.update(at=correction["event"], correction=correction["receipt"],
                      correction_finding=digest(correction["finding"]))
    return result


def scope(rows, strict, fix=None):
    # Two reports, one opportunity. A different run can still support the goal.
    bindings = {k: [declaration(v, k)] for k, v in rows.items()}
    nodes = {k: dict(roots=["recording-" + k], parents=[], complete=True) for k in rows}
    accounted = {}
    if fix:
        nodes["relay"] = dict(roots=[], parents=["A"], complete=True)
        bindings["B"].append(declaration(rows["B"], "relay", fix))
        accounted[fix["receipt"]] = "Corrects the capture origin of B. Does not add another observation."

    evidence = dict(scope="Two recorded archive drills", through=START,
                    sources={k: report(k)["source"] for k in rows},
                    inventory=dict(first="drills", second="drills"),
                    complete=dict(drills=dict(members=["first", "second"], why="Both scheduled drills.")),
                    records=dict(first=dict(claims=dict(A=["restored"], B=["restored"])),
                                 second=dict(claims=dict(C=["alternative"]))))
    requirement = dict(format=1, named=["A", "B"],
                       separate=["capture", "execution"] if strict else ["capture"])

    def rule(test, *slots):
        return dict(author="archive owner", why="Either route can keep recovery covered.",
                    slots=list(slots), test=test)

    lib = dict(format=1, atoms=dict(restored="A restore was recorded", alternative="Second drill passed"),
               definitions=dict(pair=rule(["witnesses", "x", "restored", requirement], "x"),
                                goal=rule(["some", "x", ["any", ["use", "pair", "x"],
                                                        ["has", "x", "alternative"]]])))
    use = dict(source="checklist/waiver", revision="v1", next="Check the named pair",
               cites=["first"], requires=[])
    return dict(format=1, target="drills", evidence=evidence, libraries=[lib],
                population={USE: use}, checks={USE: dict(goal="goal", citations=dict(first="pair"))},
                executions=dict(first=FIRST, second=SECOND), accounted=accounted,
                origins={k: dict(receipt=v["receipt"]) for k, v in rows.items()},
                accounts=dict(format=1, lineage=nodes, bindings=bindings))


def project_view(host, path, spec, generation="original"):
    path.mkdir(mode=0o700)
    query = dict(sql="SELECT event FROM events WHERE 0", key=["event"], scope=spec)
    return dict(project=host.project, destination=host.destination, actor=host.head()["actor"],
                generation=generation, directory=str(path), grant="case", audience="team",
                queries={NAME: query}, focus=dict(ttl=3600, budget=4_000_000, history=[],
                                                descriptions={NAME: "Check the archive restore reports."}))


def register(host, anchor):
    host.use_id = USE
    record = dict(registration(USE, anchor), question=NAME, subjects=["archive"],
                  premises=["independent captures"])
    receipt = basis.handle(host, "use", dict(op="record-use", record=record))
    assert receipt["delivery"] == "received"
    grant = dict(registration=receipt["receipt"], binding=upkeep.binding(record),
                 mandates=[], audience="team")
    host.stewardship = dict(project=host.project, destination=host.destination,
                            generation="original", actor=host.head()["actor"],
                            audience="team", uses={USE: grant})
    return grant


def current(host, profile, spec):
    view = host.view
    view["focus"]["history"].append(digest(inquiry.recipe(view, NAME)))
    view["queries"][NAME]["scope"] = spec
    grant = host.stewardship["uses"][USE]
    grant["questions"] = {NAME: application.baseline_definition(spec, USE)}
    if profile is not None:
        set_view(profile, view)


def contribute(program, profile, host, **request):
    draft = invoke(program, profile, dict(op="preview", at=host.head()["pin"], **request))
    result = invoke(program, profile, draft["submit"])
    assert result["delivery"] == "received", result
    return source(host, result["receipt"])


def before_use(program, profile):
    reply = invoke(program, profile, dict(op="prepare", query=dict(name=NAME)))
    token = dict(op="check", prepared=reply["prepared"])
    actual = invoke(program, profile, token)
    assert not actual["hold"] and "answer" in actual
    return token


def exercise(program, host, evidence_first):
    # A separate profile keeps the contributor's private working state out of the decision path.
    writer = configure(host.journal / "writer", program, host)
    rows = {k: contribute(program, writer, host, original=report(k),
                          changes=dict(kind="observation")) for k in "ABC"}
    for name, row in rows.items():
        value = upkeep.decode(row)
        assert all(value[k] == v for k, v in report(name).items())
    grant = register(host, rows["B"]["receipt"])
    spec = scope(rows, False)
    host.view = project_view(host, host.journal / "private", spec)
    decision = dict(use=USE, question=NAME, owner="owner-waiver", recipient="owner-waiver",
                    source="checklist/waiver", revision="v1", authority="waiver owners",
                    until=END, route="queue/waiver", registration=grant["registration"])
    profile = configure(host.journal / "reader", program, host, writes=False, decision=decision)
    current(host, profile, spec)
    first = packed(program, host, dict(op="query", name=NAME, save=True))
    card = packed(program, host, dict(op="focus", query=dict(name=NAME), save=True,
                                      request_id="start"))
    verify(program, host, first, card, set())
    token = before_use(program, profile)
    fix, strict, due = None, False, set()
    for correction in [evidence_first, not evidence_first]:
        pin = host.head()["pin"]
        if correction:
            changes = dict(kind="observation", revision="r2",
                           passage="Manifest revision 2 shows that B copied recording A.")
            fix = contribute(program, writer, host, receipt=rows["B"]["receipt"],
                             mode="correct", changes=changes)
            assert upkeep.decode(fix)["previous"] == rows["B"]["receipt"]
            due.add("capture")
        else:
            strict = True
            due.add("execution")
        spec = scope(rows, strict, fix)
        current(host, profile, spec)
        # No notice is delivered. Try yesterday's answer before asking again.
        held = invoke(program, profile, token)
        assert held["hold"] and "answer" not in held and held["reasons"]
        assert (host.head()["pin"] == pin) == (not correction)
        print("Blocked stale advice", sorted(due), held["reasons"], flush=True)
        answer = packed(program, host, dict(op="query", name=NAME, before=first["reading"]))
        fresh = packed(program, host, dict(op="refresh-focus", query=dict(name=NAME), before=card["ref"]))
        verify(program, host, answer, fresh, due)
        token = before_use(program, profile)

    replay = packed(program, host, dict(op="replay", reading=first["reading"]))
    assert replay["historical"] and replay["support"] == first["support"]
    assert replay["at"] == first["at"]
    # A matching calculation does not override a changed recipient.
    update(profile, "decision", dict(decision, recipient="replacement"))
    assert invoke(program, profile, token)["hold"]
    cold = copy(host)
    cold.view = project_view(cold, host.journal / "cold", spec)
    again = packed(program, cold, dict(op="query", name=NAME))
    assert again["support"] == answer["support"]
    assert host.leave("Unrelated handbook edit.", "other/file", "r5")["delivery"] == "received"
    quiet = packed(program, host, dict(op="query", name=NAME))
    assert quiet["support"]["uses"] == again["support"]["uses"]
    return fix["receipt"]


def verify(program, host, answer, card, due):
    assert not answer["gaps"], answer["gaps"]
    # The exploratory query is empty on purpose. Its result cannot decide support.
    assert not answer["matches"]
    expanded = packed(program, host, dict(op="expand", before=card["ref"], uses=[USE],
                                         query=dict(name=NAME)))
    checked = packed(program, host, dict(op="checked-baseline", name=NAME), "use")
    assert not checked["applied"] and checked["review"] is None
    assert expanded["accounts"] == answer["support"]["accounts"] == checked["accounts"]
    assert expanded["selected"] == checked["original"]
    reading = expanded["selected"][USE]
    assert reading["goal"]["impact"] == "survives"
    cite = reading["citations"]["first"]
    assert cite["withheld"] == ("excluded" if due else "supported"), cite
    assert set(cite["trials"]["withheld"][0]["attempts"][0]["failed"]) == due
    assert set(checked["overlap"]["common"]) >= {
        link["receipt"] for link in host.view["queries"][NAME]["scope"]["origins"].values()}
    if due:
        matrix = answer["changes"]["matrix"]
        assert matrix == card["changes"]["matrix"]
        for key, missing in (("original", set()), ("current", due), ("rule", due & {"execution"}),
                             ("evidence", due & {"capture"})):
            cell = matrix[key]
            assert not cell["gaps"]
            first = cell["uses"][USE]["citations"]["first"]
            assert set(first["trials"]["withheld"][0]["attempts"][0]["failed"]) == missing
    print("Agreed", answer["at"].split(":")[-1], sorted(due),
          "checked owner", host.base[2], flush=True)


def other_reader(root, program, exe, server, project, receipt, first_actor):
    """A read-only delegate in a new home. PostgreSQL authenticates a different login."""
    home = root / "successor"
    env = dict(SIMPLEX_HOME=str(home), COMMONBASIS_ACTIVITY="off")
    if server:
        container, settings, ca = server
        password = secrets.token_hex(32)
        # Only on this throwaway cluster. Keep the password out of process arguments.
        subprocess.run(["docker", "exec", "-i", container, "psql", "-qX", "-v", "ON_ERROR_STOP=1",
                        "-U", "postgres", "-f", "-"], check=True, text=True,
                       input=f"CREATE ROLE successor LOGIN PASSWORD '{password}';\n"
                             "GRANT SELECT ON ALL TABLES IN SCHEMA public TO successor;\n")
        url = settings["SIMPLEX_TEST_PG_URL"].replace("://postgres@", "://successor@")
        server = (container, dict(settings, SIMPLEX_TEST_PG_URL=url, SIMPLEX_PG_PASSWORD=password), ca)
        env.update(SIMPLEX_PG_PASSWORD=password)
    _, call, _ = client(home, exe, server, "postgres")
    if not server:
        with closing(sqlite3.connect(root / "rule" / "simplex.sqlite")) as db, \
                closing(sqlite3.connect(home / "simplex.sqlite")) as target:
            db.backup(target)
    with patch.dict(os.environ, env):
        dest = call("--project", project, "destination")["destination"]
        host = basis.Host(exe, "case" if server else "local", project, dest, reporter="receiver")
        actor = host.head()["actor"]
        if server:
            assert actor == "successor" and actor != first_actor
        profile = configure(home / "channel", program, host, grant="independent", writes=False)
        assert invoke(program, profile, flag="--validate")["valid"]
        found = invoke(program, profile, dict(op="look", question="Did both records come from one capture?",
                                               clue="recording"))
        original, = [cmd for cmd in found["reads"] if cmd.get("receipt") == receipt]
        opened = invoke(program, profile, original)["account"]
        assert opened["value"]["revision"] == "r2" and opened["value"]["previous"]
        invoke(program, profile, dict(op="preview", words="Writing is not granted."), error=True)
        print("Independent catalog read", "distinct login" if server else "new SQLite home", flush=True)


def another_project(root, program, exe, server):
    """Change the project, vocabulary and private paths without repacking anything."""
    home = root / "coast"
    _, call, _ = client(home, exe, server, "postgres")
    env = dict(SIMPLEX_HOME=str(home), COMMONBASIS_ACTIVITY="off")
    if server:
        env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
    with patch.dict(os.environ, env):
        call("migrate")
        project = call("project", "create", "coast")["id"]
        dest = call("--project", project, "destination")["destination"]
        host = basis.Host(exe, "case" if server else "local", project, dest, reporter="field")
        path = home / "shore"
        path.mkdir(mode=0o700)
        host.view = dict(project=host.project, destination=host.destination, actor=host.head()["actor"],
                         generation="tide", directory=str(path), grant="coast", audience="station",
                         queries=dict(levels=dict(sql="SELECT event FROM events ORDER BY event")),
                         focus=dict(descriptions=dict(levels="High water at the harbor")))
        profile = configure(home / "channel", program, host, grant="coast", audience="station",
                            generation="tide")
        info = dict(source="gauge/run", revision="r1", subjects=["harbor"], passage="High water at noon.")
        row = contribute(program, profile, host, original=info, changes={})
        response = invoke(program, profile, dict(op="orient", clue="harbor"))
        assert [q["name"] for q in response["questions"]] == ["levels"]
        found = invoke(program, profile, dict(op="look", question="When was the high tide?", clue="harbor"))
        assert found["matches"][0]["receipt"] == row["receipt"]
        invoke(program, profile, dict(op="focus", query=dict(name=NAME)), error=True)
        print("Second vocabulary and project", flush=True)


def standalone(program, host, evidence_first):
    """F only. Existing v1 writer, no participant, approval or prepared decision."""
    def send(value):
        result = upkeep.contribute(host, value)
        assert result["delivery"] == "received"
        return source(host, result["receipt"])

    rows = {k: send(dict(report(k), kind="observation")) for k in "ABC"}
    register(host, rows["B"]["receipt"])
    spec = scope(rows, False)
    host.view = project_view(host, host.journal / "private", spec)
    original = card = fix = None
    strict, due, saved = False, set(), []
    for change in (None, evidence_first, not evidence_first):
        if change is True:
            fix = send(dict(report("B"), kind="observation", revision="r2",
                            previous=rows["B"]["receipt"],
                            passage="Manifest revision 2 shows that B copied recording A."))
            due.add("capture")
        elif change is False:
            strict = True
            due.add("execution")
        current(host, None, scope(rows, strict, fix))
        request = dict(op="query", name=NAME, save=True)
        focus = dict(op="focus", query=dict(name=NAME), save=True, request_id=str(len(saved)))
        if original:
            request.update(before=original)
            focus.update(op="refresh-focus", before=card)
        answer = packed(program, host, request)
        fresh = packed(program, host, focus)
        verify(program, host, answer, fresh, due)
        if not original:
            original, card = answer["reading"], fresh["ref"]
        saved.append(answer)
    for earlier in saved:
        replay = packed(program, host, dict(op="replay", reading=earlier["reading"]))
        assert replay["support"] == earlier["support"] and replay["at"] == earlier["at"]


def run(root, server, exe, separate):
    program = root / "reader.pyz"
    basis.pack(program)
    for order in (True, False):
        home = root / ("evidence" if order else "rule")
        env = dict(SIMPLEX_HOME=str(home), COMMONBASIS_ACTIVITY="off")
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
        with patch.dict(os.environ, env):
            _, call, _ = client(home, exe, server, "postgres")
            call("migrate")
            project = call("project", "create", home.name)["id"]
            dest = call("--project", project, "destination")["destination"]
            host = basis.Host(exe, "case" if server else "local", project, dest,
                              journal=home, reporter="test")
            if separate:
                standalone(program, host, order)
            else:
                receipt = exercise(program, host, order)
            print("Passed", home.name, flush=True)
    if separate:
        return
    other_reader(root, program, exe, server, project, receipt, host.view["actor"])
    another_project(root, program, exe, server)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--standalone", action="store_true", help="Use only the existing contribution path")
    args = parser.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as db, TemporaryDirectory() as tmp:
        run(Path(tmp), db, args.client.resolve(strict=True), args.standalone)
