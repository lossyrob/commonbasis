"""Public integration controls. No inference about an unprompted choice or actual reliance."""
import argparse
from contextlib import closing, nullcontext
from copy import deepcopy
from hashlib import sha256
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch

from crossing import (NAME, USE, contribute, project_view, report, scope, source)
from focus_cost import basis, client, disposable_server, packed, upkeep
from inquiry_cost import postgres
from investigate import digest
from participate_case import configure, invoke, set_view, update
import inquiry
from stewardship_case import END


REFERENCE = "docs/intent/design-review.md#independent-challenge"
REVISION = "00338a3762b65bc9b0dccfd55341da6e4b54e2e4"
PASSAGE = "If we're using a cache, they're all telling themselves the same story, which can be a problem of its own."
ASK = dict(op="consult", question="Can the reviewer waive an archive exercise?")
QUERY = dict(name=NAME, use=USE)


def contribution(host, program, writer):
    document = Path(__file__).resolve().parents[1] / "docs/intent/design-review.md"
    original = document.read_text(encoding="utf-8")
    assert PASSAGE in original.split("## Independent challenge\n", 1)[1].split("\n## ", 1)[0]
    version = sha256(original.encode()).hexdigest()
    assert version == "a14275268b6969270561e340cf99baf1ebafa726ece9144b625aa8c92400b144"
    observation = dict(source=REFERENCE, revision=REVISION, passage=PASSAGE,
                       subjects=["design/1", "idea:independent-challenge"])
    row = contribute(program, writer, host, original=observation, changes={})
    key = row["receipt"]
    reading = dict(proposition="Check whether two accounts depend on the same original before citing them.",
                   scope="Proposed application to the two archive reports.",
                   check="Inspect the attribution and the run behind each report.",
                   rivals=["The owner might require only one successful recovery."],
                   conditions=["role:interpretation", "by:fixture", "commitment:proposal",
                               "because:Agreement can reflect the same underlying observation."])
    interpretation = contribute(program, writer, host, receipt=key, mode="alternative", changes=reading)
    refs = [key, interpretation["receipt"]]
    peer = configure(host.journal / "peer", program, host, grant="catalog-peer", writes=False)
    call = lambda request: invoke(program, peer, request)
    first = call(ASK)
    assert first["reads"][0]["op"] == "design" and not first["checked"]["available"]
    account = call(first["reads"][0])
    assert {x["receipt"] for x in account["items"]} == set(refs)
    assert not account["gaps"], account["gaps"]
    ref = invoke(program, writer, dict(op="reference", at=account["at"], receipts=refs))["reference"]
    assert call(dict(op="recheck", reference=ref))["originals_verified"] == refs
    for item in ref["inputs"]:
        verified = call(dict(op="original", at=ref["at"], receipt=item["receipt"]))["original"]
        assert digest(verified) == item["version"]
    assert upkeep.decode(row)["passage"] == PASSAGE
    return ref, dict(source=REFERENCE, revision=REVISION, digest=version, receipt=key, finding=digest(row["finding"]))


def token(offer):
    assert not offer["hold"], offer.get("reasons")
    return dict(op="check-return", prepared=offer["prepared"], answer=offer["answer"])


def compare(program, host, reference, expected):
    # Compute the final reading independently in a fresh private view.
    with TemporaryDirectory(dir=host.journal) as path, patch.dict(host.view, directory=path):
        cold = packed(program, host, dict(op="query", name=NAME))
    assert not cold["matches"] and not cold["gaps"]
    for axes, failed in (("old/old", set()), ("new/old", expected & {"capture"}),
                         ("old/new", expected & {"execution"}), ("new/new", expected)):
        cell = packed(program, host, dict(op="expand-return", query=QUERY, before=reference, cell=axes))
        selected = cell["selected"][USE]
        assert selected["goal"]["impact"] == "survives"
        result = selected["citations"]["first"]
        trial = result["trials"]["withheld"][0]["attempts"][0]
        assert set(trial["failed"]) == failed, (axes, trial)
        assert result["withheld"] == ("excluded" if failed else "supported")
        assert all(row["status"] == "opened" for row in cell["originals"].values())
        if axes == "new/new":
            # The delegate gets no local storage identity, even on expansion.
            for row in cold["support"]["accounts"]["reached"].values():
                for key in ("destination", "generation"):
                    row["identity"].pop(key, None)
            assert cell["reading"]["support"] == cold["support"]


def cross(program, host, first_evidence):
    writer = configure(host.journal / "writer", program, host)
    ref, binding = contribution(host, program, writer)
    rows = {k: contribute(program, writer, host, original=report(k), changes={}) for k in "ABC"}
    host.view = project_view(host, host.journal / "private", scope(rows, False))
    returns = dict(format=1, objective="Keep independent evidence for the named pair.",
                   scope="First archive drill only. The other recovery route is independent.",
                   why="An additional account can repeat the first recording.", design=True,
                   rule="distinct captures", artifact="checklist/waiver v1", sources=[binding])
    decision = dict(use=USE, question=NAME, owner=host.head()["actor"], recipient="reviewer",
                    source="checklist/waiver", revision="v1", authority="fixture owner",
                    until=END, route="fixture", returning=returns)
    reader = configure(host.journal / "successor", program, host, decision=decision)
    call = lambda request: invoke(program, reader, request)
    assert call(dict(op="recheck", reference=ref))["originals_verified"] == [
        r["receipt"] for r in ref["inputs"]]
    prepare = call(ASK)["checked"]["read"]
    assert prepare == dict(op="prepare-return", query=QUERY)
    first = call(prepare)
    valid = token(first)
    assert not call(valid)["hold"]
    assert first["answer"]["work"]["cite:first"]["state"] == "supported"
    record = dict(valid, op="record-return", choice=dict(date=upkeep.clock(), position="provisional",
                  grounds="Two reported captures. Reopen if either repeats the other.",
                  source="review/fixture", revision="1", passage="Check recording independence."))
    assert call(record)["recorded"]
    original = token(call(prepare))
    assert not call(original)["hold"]
    prior = [original]
    fix, strict, due = None, False, set()
    for correction in (first_evidence, not first_evidence):
        # The fixture changes the authoritative inputs. No notification goes to the reader.
        pin = host.head()["pin"]
        previous = host.view["queries"][NAME]
        host.view["queries"]["earlier" + str(len(due))] = deepcopy(previous)
        if correction:
            fix = contribute(program, writer, host, mode="correct", receipt=rows["B"]["receipt"],
                             changes=dict(revision="r2", passage="Manifest v2 shows B copied capture A."))
            due.add("capture")
        else:
            strict = True
            returns["rule"] = "distinct captures and executions"
            update(reader, "decision", decision)
            due.add("execution")
        host.view["focus"]["history"].append(digest(inquiry.recipe(host.view, NAME)))
        host.view["queries"][NAME]["scope"] = scope(rows, strict, fix)
        set_view(reader, host.view)
        assert (pin == host.head()["pin"]) == (not correction)
        for earlier in prior:
            assert call(earlier)["hold"]
        received = call(prepare)
        for _ in range(2):
            refreshed = call(dict(prepare, before=received["ref"]))
            assert not refreshed.get("hold"), refreshed.get("reasons")
            assert refreshed["answer"]["assessment"]["at"] == first["at"]
            assert refreshed["answer"]["changed"]
            assert refreshed["answer"]["work"]["cite:first"]["state"] == "excluded"
            assert refreshed["answer"]["work"]["goal"]["state"] == "supported"
        permit = token(refreshed)
        assert not call(permit)["hold"]
        prior.append(permit)
        compare(program, host, first["ref"], due)
        print("Checked contribution, changed reasons and retained assessment", sorted(due), flush=True)

    # A qualification outside the excerpt and a moved recipient at the same store pin.
    pin = host.head()["pin"]
    for key, value in (("recipient", "replacement"), ("until", "2000-01-01T00:00:00Z")):
        update(reader, "decision", dict(decision, **{key: value}))
        assert call(permit)["hold"]
    changed = dict(binding, digest=sha256(b"hypothetical amendment outside passage").hexdigest())
    update(reader, "decision", dict(decision, returning=dict(returns, sources=[changed])))
    assert call(permit)["hold"] and pin == host.head()["pin"]
    update(reader, "decision", decision)
    assert not call(permit)["hold"]
    # Correct the actual earlier interpretation. Keep the original and verify the
    # successor can find the change from the same portable inputs.
    prior_reading = ref["inputs"][1]["receipt"]
    amendment = contribute(program, writer, host, mode="correct", receipt=prior_reading,
                            changes=dict(proposition="Check execution identity as well as capture origin."))
    assert upkeep.decode(amendment)["previous"] == prior_reading
    assert amendment["receipt"] in call(dict(op="recheck", reference=ref))["linked_changes"]
    assert call(permit)["hold"]
    different = call(prepare)
    assert "design" in different["answer"]["changed"]
    permit = token(different)
    assert not call(permit)["hold"]
    # A new objective was absent from all earlier links.
    addition = dict(subjects=["design/1", "idea:access"], source="fixture/access", revision="v1",
                    passage="Require a second operator to have access before accepting a recovery.")
    contribute(program, writer, host, original=addition, changes={})
    assert call(permit)["hold"]
    assert "design" in call(prepare)["answer"]["changed"]
    return ref, fix["receipt"], decision


def run(root, exe, server, program, evidence_first):
    name = "evidence" if evidence_first else "meaning"
    home, restored = root / name, root / (name + "copy")
    env = dict(COMMONBASIS_ACTIVITY="off", SIMPLEX_HOME=str(home))
    if server:
        container, settings, _ = server
        env.update(SIMPLEX_PG_PASSWORD=settings["SIMPLEX_PG_PASSWORD"])
        postgres(container, "CREATE DATABASE " + name)
    _, write, _ = client(home, exe, server, name)
    _, read, _ = client(restored, exe, server, name + "copy")
    with patch.dict(os.environ, env):
        write("migrate")
        project = write("project", "create", name)["id"]
        dest = write("--project", project, "destination")["destination"]
        host = basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="case")
        ref, fix, decision = cross(program, host, evidence_first)
        pin = host.head()["pin"]
        events = host.native("changes", "--at", pin)
        if server:
            postgres(container, "ALTER DATABASE " + name + " ALLOW_CONNECTIONS false")
            postgres(container, "CREATE DATABASE " + name + "copy TEMPLATE " + name)
            postgres(container, "ALTER DATABASE " + name + "copy ALLOW_CONNECTIONS true")
        else:
            with closing(sqlite3.connect(home / "simplex.sqlite")) as db, \
                    closing(sqlite3.connect(restored / "simplex.sqlite")) as other:
                db.backup(other)
        home.rename(root / (name + "-offline"))
    with patch.dict(os.environ, dict(env, SIMPLEX_HOME=str(restored))):
        destination = read("--project", project, "destination")["destination"]
        assert not home.exists() and dest != destination
        copy = basis.Host(exe, host.base[2], project, destination, journal=restored, reporter="case")
        assert copy.native("changes", "--at", pin) == events
        assert source(copy, fix)["receipt"] == fix
        for rebuilt in (False, True):
            if rebuilt:
                assert copy.native("rebuild-catalog")["covered"] == len(events["events"])
            with TemporaryDirectory(dir=restored) as path:
                copy.view = dict(host.view, destination=destination, generation="copy", directory=path)
                profile = configure(restored / ("reader" + str(rebuilt)), program, copy,
                                    decision=decision, generation="copy", writes=False)
                invoke(program, profile, dict(op="recheck", reference=ref), error=True)
                fresh = invoke(program, profile, dict(op="prepare-return", query=QUERY))
                assert fresh["answer"]["assessment"] is None
                assert fresh["answer"]["work"]["cite:first"]["state"] == "excluded"
                assert not invoke(program, profile, token(fresh))["hold"]
        print("Restored without old grant, private assessment or original store", name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    args = parser.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as db, TemporaryDirectory() as temp:
        directory = Path(temp)
        archive = directory / "reader.pyz"
        basis.pack(archive)
        for order in (True, False):
            run(directory, args.client.resolve(strict=True), db, archive, order)
