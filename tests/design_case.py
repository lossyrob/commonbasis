"""Run a guarded design reading with public examples in a disposable store."""
import argparse
from contextlib import closing, nullcontext
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch
import uuid

from participate_case import configure, invoke, basis, client, disposable_server, upkeep, encode
from inquiry_cost import postgres
import design_history as public


def pages(program, profile, **args):
    request = dict(op="design", **args)
    rows = []
    calls = traffic = 0
    while request:
        response = invoke(program, profile, request, flag="--measure")
        work = response["work"]
        calls += work["native"]["calls"]
        traffic += work["request_bytes"] + work["response_bytes"]
        result = response["result"]
        if not rows:
            first = result
        assert (result["at"], result["inventory"]) == (first["at"], first["inventory"])
        rows.extend(result["items"])
        request = result["next"]
    assert len(rows) == first["total"] == len({c["receipt"] for c in rows})
    print("Reached", len(rows), "reports in", calls, "native calls and", traffic, "tool bytes", flush=True)
    return first, {c["receipt"]: c for c in rows}


def plan(host, run, program, profile):
    def record(kind, **kwargs):
        path = host.journal / "example.json"
        entry = dict(by="sample planner", reason="Test one proposed review method", action=dict(kind=kind, **kwargs))
        path.write_bytes(encode(dict(basis=host.head()["pin"], source="example/plan", revision="1", entry=entry)))
        return run("workstream", "--record", path, "--request", str(uuid.uuid4()))

    recorded = record("proposal", intent="Evaluate a repeatable check.", checks=[
        dict(id="report", consumer="reviewer", outcome="Feedback reaches the reviewer.", verify="Read the handoff."),
        dict(id="effect", consumer="owner", outcome="A later decision benefits.", requires=["report"],
             verify="Compare the next decision with ordinary review.")])
    n = recorded["event"]
    record("assess", proposal=n, check="effect", state="observed", next="Verify the attribution.")
    work = dict(proposal=n, receipt=recorded["receipt"], links=dict(learning=["effect"]), reports=[
        dict(idea="participation", state="served", by="example investigator",
             reason="The existing guide already requests feedback.", source="docs/maintenance-practice.md#L214",
             revision=public.CUT),
        dict(idea="resolution", state="deferred", by="example planner", reason="Storage remains reversible.",
             source="example/plan", revision="1", revisit="Before choosing destructive writes.")])
    request = dict(op="design", work=work)
    first = invoke(program, profile, request)["work"]
    assert {"resolution", "learning", "participation"}.isdisjoint(first["unmapped"])
    assert "operator" in first["unmapped"]
    assert first["reports"] == work["reports"]
    assert first["stream"]["reports"]["effect"]["reconsider"] == [{"requires": "report"}]
    assert first["stream"]["consumers"]["effect"]["unproven"] == ["effect", "report"]
    record("assess", proposal=n, check="report", state="observed", next="Verify the recipient.")
    assert invoke(program, profile, request)["work"]["stream"]["consumers"]["effect"]["unproven"] == []
    invalid = dict(work, receipt=str(uuid.uuid4()))
    invoke(program, profile, dict(request, work=invalid), error=True)


def exercise(program, profile, host, run, refs, latest, older_pack, older_client):
    initial, cards = pages(program, profile)
    assert not initial["gaps"] and initial["total"] == 52
    for name, value in public.example().items():
        card = cards[refs[name]]
        assert card["source"] == name and card["passage"] == value["passage"]
        assert card["revision"] == public.CUT and card["review"] == "none"
    old = initial["ref"]
    previous = cards[latest["work-geometry"]]["previous"]
    assert cards[previous]["standing"] == "successor reported"
    print("Curation calls and bytes including setup", host.cost, flush=True)

    def read(**kwargs):
        return invoke(program, profile, dict(op="design", **kwargs))

    q = read(question="Could we overwrite the bytes under the current key?")
    assert latest["resolution"] in [r["receipt"] for r in q["items"]]
    assert cards[latest["resolution"]]["labels"]["exception"]
    inventory = {key: public.CUT for key in refs}
    inventory[public.CONVERSATION + "#u12"] = None
    inventory[public.REVIEW + "#progressive-resolution"] = "another revision"
    inventory["eligible/unlinked"] = "new"
    different = read(sources=inventory, before=old)
    assert different["changes"]["changed"] == ["sources"] and different["gaps"]
    assert different["coverage"]["unseen"] == ["eligible/unlinked"]
    assert refs[public.REVIEW + "#progressive-resolution"] in different["coverage"]["changed"]
    assert different["coverage"]["unavailable"] == [public.CONVERSATION + "#u12"]
    assert host.head()["pin"] == initial["at"]
    invoke(program, profile, dict(op="preview", words="No grant"), error=True)
    plan(host, run, program, profile)

    # A separate review records the standing of a local example only.
    subject = latest["learning"]
    review = dict(inputs={subject: "incorporated"}, statement="Compare the cost of an additional read.",
                  scope="Example review only", reason="An inclusive feed could make a second request redundant.",
                  authority="Disposable exercise", unknown="General effect", check="Try an inclusive feed.")
    for scope in ("original", "narrower"):
        review["statement"] = "Compare the cost of an additional read for the " + scope + " feed."
        result = upkeep.consider(host, **review)
        upkeep.consider(host, **review, at=result["at"], approve=result["digest"])
    viewed, learning = pages(program, profile, idea="learning")
    card = learning[subject]
    assert card["review"] == "whole" and card["labels"]["commitment"] == "proposal"
    history = read(claim=card["claims"][0])["items"]
    assert len(history) == 2 and history[-1]["change"]["claim"]["text"] == review["statement"]

    # A replacement claim with only a fresh, untagged input. Follow a
    # challenge there even though the original receipt receives no reply.
    ref = invoke(program, profile, dict(op="reference", at=viewed["at"], receipts=[subject]))["reference"]
    replacement = run("note", "Only the inclusive feed.", "--source", "fixture/changed")["receipt"]
    change = dict(history[-1]["change"], base=history[-1]["revision"],
                  inputs=[dict(receipt=replacement, disposition="incorporated", reason="New scope.")])
    path = host.journal / "review.json"
    path.write_bytes(encode(change))
    run("publish", path, "--digest", run("preview", path)["digest"])
    objection = run("note", "Check a truncated feed.", "--challenges", replacement)["receipt"]
    updated, revised = pages(program, profile, before=viewed["ref"])
    assert objection in revised and replacement in revised
    linked = invoke(program, profile, dict(op="recheck", reference=ref))
    assert {objection, replacement} <= set(linked["linked_changes"])
    assert any(r["op"] == "claim" and r["claim"] in card["claims"] for r in linked["reads"])
    assert subject in updated["changes"]["revised"]

    # Reopen the very same contribution with the earlier packed reader, then
    # amend it using its unchanged v1 path. No fallback to the new design op.
    old_host = basis.Host(older_client or Path(host.base[0]), host.base[2], host.project, host.destination,
                          reporter="other author", journal=host.journal)
    other = older_pack or program
    author = configure(host.journal / "writer", other, old_host, grant="editor")
    first = invoke(other, author, dict(op="open", at=viewed["at"], receipt=subject))
    assert first["account"]["digest"] == card["finding"]
    for label in ("Only the reply read.", "Only the review summary."):
        correction = dict(op="preview", at=old_host.head()["pin"], mode="correct", receipt=subject,
                          changes=dict(scope=label))
        draft = invoke(other, author, correction)
        assert draft["record"]["previous"] == subject
        sent = invoke(other, author, draft["submit"])
        assert sent["delivery"] == "received"
        result = invoke(other, author, dict(op="recover", request=sent["request"]))
        assert result["receipt"] == sent["receipt"]
        if label.startswith("Only the reply"):
            amend = sent["receipt"]
            assert pages(program, profile, idea="learning")[1][amend]["previous"] == subject
    assert read()["forks"][subject] == [amend, sent["receipt"]]
    assert read(at=initial["at"])["inventory"] == initial["inventory"]
    run("note", "Withdraw this scope.", "--withdraws", amend, "--part", "Only the reply read.")
    run("note", "Design question about a new owner.", "--source", "eligible/unlinked", "--revision", "new")
    current, changed = pages(program, profile, before=old)
    assert set(current["changes"]["added"]) == changed.keys() - cards.keys()
    assert subject in current["changes"]["revised"]
    assert changed[amend]["replies"][0]["partial"] and changed[amend]["replies"][0]["kind"] == "withdraws"
    assert changed[subject]["standing"] == "fork"
    assert any(c["source"] == "eligible/unlinked" and not c["idea"] for c in changed.values())
    assert changed[latest["resolution"]]["version"] == cards[latest["resolution"]]["version"]
    assert current["gaps"] == ["competing successors"]
    return current


def restore(root, exe, server, host, program, original):
    before = host.native("changes", "--limit", "500", "--at", original["at"])
    assert len(before["events"]) == int(original["at"].split(":")[-1])
    restored = root / "restored"
    _, run, select = client(restored, exe, server, "restored")
    if server:
        container = server[0]
        postgres(container, "ALTER DATABASE original ALLOW_CONNECTIONS false")
        postgres(container, "CREATE DATABASE restored TEMPLATE original")
        postgres(container, "ALTER DATABASE restored ALLOW_CONNECTIONS true")
        assert postgres(container, "SELECT datallowconn FROM pg_database WHERE datname='original'").strip() == "f"
    else:
        with closing(sqlite3.connect(host.journal / "simplex.sqlite")) as src, \
                closing(sqlite3.connect(restored / "simplex.sqlite")) as dst:
            src.backup(dst)
    host.journal.rename(root / "offline")
    with patch.dict(os.environ, SIMPLEX_HOME=str(restored)):
        dest = run("--project", host.project, "destination")["destination"]
        assert dest != host.destination and not host.journal.exists()
        other = basis.Host(exe, host.base[2], host.project, dest, journal=restored)
        assert other.native("changes", "--limit", "500", "--at", original["at"]) == before
        for rebuilt in (False, True):
            if rebuilt:
                assert other.native("rebuild-catalog")["covered"] == len(before["events"])
            profile = configure(restored / str(rebuilt), program, other, generation="restored", writes=False)
            invoke(program, profile, dict(op="design", before=original["ref"]), error=True)
            result, rows = pages(program, profile)
            assert result["inventory"] == original["inventory"] and result["gaps"] == original["gaps"]
            for key, row in rows.items():
                event = before["events"][row["event"]-1]
                assert event["receipt"] == key and basis.digest(event["finding"]) == row["finding"]
        # Grow a realistic labelled history beyond the first 512 follow-up keys.
        # Check the last page and the same cutoff after a later challenge.
        added = []
        for n in range(48):
            value = dict(kind="observation", source="supplement#" + str(n), revision="v1",
                         subjects=["design/1", "idea:supplement"], passage="Inspect section " + str(n),
                         conditions=["role:purpose", "commitment:stated", "by:curator",
                                     "refers:section " + str(n), "coverage:used", "because:check " + str(n)])
            added.append(upkeep.contribute(other, value)["receipt"])
        request = dict(op="design", idea="supplement", offset=42)
        grown = invoke(program, profile, request)
        assert grown["total"] == len(added) and grown["coverage"]["reached"] == len(rows) + len(added)
        assert grown["gaps"] == original["gaps"]
        assert [c["receipt"] for c in grown["items"]] == added[-6:]
        direct = invoke(program, profile, dict(op="locate", idea="supplement", at=grown["at"]))
        assert direct["total"] == len(added) and direct["matches"][0]["receipt"] == added[-1]
        assert not direct["gaps"] and direct["reads"][-1]["offset"] == 6
        opened = invoke(program, profile, grown["reads"][0])
        assert opened["account"]["receipt"] == added[-6]
        located = invoke(program, profile, dict(op="look", question="What changed?", clue="supplement#47"))
        assert located["matches"][0]["receipt"] == added[-1]
        writer = configure(restored / "curator", program, other, generation="restored")
        draft = invoke(program, writer, dict(op="preview", mode="correct", receipt=added[-1], at=grown["at"],
                                             changes=dict(passage="Check section 47 again.")))
        assert draft["record"]["previous"] == added[-1] and draft["submit"]
        assert other.head()["pin"] == grown["at"]
        select(host.project)
        run("note", "Check section 47.", "--challenges", added[-1])
        changed = invoke(program, profile, dict(request, before=grown["ref"]))
        assert changed["items"][-1]["standing"] == "check reply"
        assert added[-1] in changed["changes"]["revised"]
        assert invoke(program, profile, dict(request, at=grown["at"]))["inventory"] == grown["inventory"]
        print("Labelled history, last page, late challenge and earlier cutoff", grown["coverage"]["reached"],
              flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--older-pack", type=Path)
    parser.add_argument("--older-client", type=Path)
    parser.add_argument("--sample", type=Path, help="Create a new disposable SQLite sample directory and exit.")
    args = parser.parse_args()
    exe = args.client.resolve(strict=True)
    old = args.older_client and args.older_client.resolve(strict=True)
    pack = args.older_pack and args.older_pack.resolve(strict=True)
    if args.sample:
        if args.postgres:
            parser.error("the retained sample uses local SQLite only")
        args.sample = args.sample.absolute()
        args.sample.mkdir(mode=0o700)
    directory = nullcontext(args.sample) if args.sample else TemporaryDirectory()
    with directory as tmp, (disposable_server() if args.postgres else nullcontext()) as server:
        root = Path(tmp)
        home = root / "project"
        env = dict(SIMPLEX_HOME=str(home), COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
            postgres(server[0], "CREATE DATABASE original")
        program = root / "reader.pyz"
        basis.pack(program)
        with patch.dict(os.environ, env):
            _, run, select = client(home, exe, server, "original")
            run("migrate")
            project = run("project", "create", "design")["id"]
            dest = run("--project", project, "destination")["destination"]
            select(project)
            host = basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="example")
            profile = configure(root / "reader", program, host, writes=False)
            empty = invoke(program, profile, dict(op="design"))
            assert not empty["total"] and empty["gaps"]
            refs, latest = public.populate(host)
            if args.sample:
                first = invoke(program, profile, dict(op="design"))
                assert first["total"] == 52 and not first["gaps"]
                print("Disposable SQLite sample", first["at"], "in", root)
                return
            original = exercise(program, profile, host, run, refs, latest, pack, old)
            restore(root, exe, server, host, program, original)
            print(host.base[2], "restored with originals offline, before and after rebuild",
                  "older pack", bool(pack), "older native", bool(old))


if __name__ == "__main__":
    main()
