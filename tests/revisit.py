"""Return from a source and a saved view on disposable projects only."""

from contextlib import closing
from functools import partial
import json
from pathlib import Path
import sqlite3
import sys
import uuid


def exercise(home, run, earlier, other=None):
    project, dest, (deferred, answered, saved, end) = earlier
    args = ["--project", project, "--expect-destination", dest]
    write = partial(run, *args)
    read = partial(other or run, *args, "--session", "returning")
    source = "tests/operations.py"
    visit = partial(read, "--operation-id", "interval", "revisit", "--source", source, "--since")

    def by_claim(result, kind="claim"):
        return {i["claim"]: i for i in result["items"] if i["kind"] == kind}

    # The answer arrived elsewhere. No claim ID or matching receipt is supplied.
    first = visit(deferred, "--at", answered)
    owner = by_claim(first)["choice"]
    assert owner["before"] is None and owner["anchor_at_start"] is None
    assert owner["anchor"] == {"revision": 6, "via": "citation"}
    assert by_claim(first)["repair"]["updates"] == 0

    current = visit(saved)
    assert current["since"] == saved and current["pin"] == end and current["matched"]
    assert current["total"] == len(current["items"]) and current["next_after"] is None
    claims = by_claim(current)
    choice = claims["choice"]
    assert choice["anchor_at_start"] == choice["anchor"] == {"via": "citation", "revision": 8}
    assert (choice["before"], choice["revision"]) == (8, 9)
    assert claims["check"]["updates"] == 2 and claims["check"]["revision"] == 12
    assert claims["launcher-plan"]["updates"] == 0
    links = by_claim(current, "link")
    assert sorted(links) == ["log", "repair"]  # No inferred dependency for launcher-plan.
    assert links["log"]["relation"] == "mentions" and links["log"]["at_end"]
    repair = links["repair"]
    assert repair["relation"] == "depends_on" and repair["at_start"] and not repair["at_end"]
    assert (repair["cited"], repair["target_current"]) == (5, 12)
    objections = by_claim(current, "objection")
    assert {k: v["event"] for k, v in objections.items()} == {"check": 20, "choice": 19, "repair": 19}
    assert all(not v["open_at_start"] and v["open_at_end"] for v in objections.values())
    assert "corrects" in objections["check"]["relation"]
    evidence = read("trace", "choice", "--plan", "--at", end)
    disputed = objections["choice"]["receipt"]
    assert evidence["plan"]["challenges"][0]["receipt"] == disputed
    assert visit(deferred, "--at", saved)["pin"] == saved
    assert not by_claim(visit(deferred, "--at", saved), "objection")

    # The same objection is evaluated on just one of the plans mid-read.
    page = visit(saved, "--limit", "1")
    draft = dict(project=project, base=12,
                 claim=dict(id="choice", text="Scope confirmed", kind="decision", scope="test"),
                 reason="Original scope holds", holds="Local tests", unknown="Elsewhere",
                 next="Check other consumers", inputs=[dict(receipt=disputed,
                     disposition="no_change", reason="Confirmed by the owner")],
                 evidence=[dict(source="owner", revision="2", passage="Confirmed", sha256="auto")])
    path = home / "revisited.json"
    path.write_text(json.dumps(draft), encoding="utf-8")
    write("publish", path, "--digest", write("preview", path)["digest"])
    rows = []
    while True:
        assert page["pin"] == end and page["after"] == len(rows)
        rows.extend(page["items"])
        if page["next_after"] is None:
            break
        page = visit(saved, "--at", end, "--after", str(page["next_after"]), "--limit", "1")
    assert rows == current["items"]
    assert visit(saved, "--at", end) == current
    later = visit(end)
    still = by_claim(later, "objection")
    assert still["choice"]["open_at_start"] and not still["choice"]["open_at_end"]
    assert still["repair"]["open_at_start"] and still["repair"]["open_at_end"]
    reviewed = next(i for i in later["items"] if i["kind"] == "report" and i["receipt"] == disputed)
    assert not reviewed["arrived"] and reviewed["selected_by"] == "choice"
    assert reviewed["whole_selected"] and reviewed["disposition"] == "no_change"
    assert by_claim(visit(saved), "objection").keys() == {"repair", "check"}

    issue = "https://example.org/issue/7"
    lookup = partial(read, "revisit", "--source", issue, "--since", end)
    assert not lookup()["matched"]
    original = objections["choice"]["relation"]["challenges"]
    suggestion = write("relate", original, "Same method", "--source", issue)["receipt"]
    pending = lookup()
    route = by_claim(pending)["choice"]
    assert route["anchor_at_start"] is None and route["anchor"]["via"] == "suggestion"
    assert route["anchor"]["source_receipt"] == suggestion and not route["anchor"]["withdrawn"]
    write("note", "Remove the suggestion", "--withdraws", suggestion)
    retracted = read("revisit", "--source", issue, "--since", pending["pin"])
    route = by_claim(retracted)["choice"]
    assert route["anchor"]["withdrawn"] and not route["anchor_at_start"]["withdrawn"]
    assert lookup("--at", pending["pin"]) == pending

    # Repeating a whole withdrawal cannot move the first withdrawal past
    # a saved view. Compare both routes with a replay at that view.
    cutoff = retracted["pin"]
    at_cutoff = read("revisit", "--source", issue, "--since", cutoff, "--at", cutoff)
    write("note", "Confirm the withdrawal", "--withdraws", suggestion)
    repeated = read("revisit", "--source", issue, "--since", cutoff)
    previous = by_claim(at_cutoff)["choice"]["anchor"]
    assert previous["withdrawn"]
    assert by_claim(repeated)["choice"]["anchor_at_start"] == previous
    assert by_claim(repeated)["choice"]["anchor"] == previous
    assert read("revisit", "--source", issue, "--since", cutoff, "--at", cutoff) == at_cutoff

    # One hop follows a dependency in either direction. It cannot make
    # every other user of a shared check relevant to the owner reply.
    outward = read("revisit", "--source", "owner/reply", "--since", saved, "--at", end)
    assert by_claim(outward).keys() == {"choice", "repair", "check"}
    assert by_claim(outward)["check"]["anchor"] is None
    assert by_claim(outward, "link").keys() == {"repair"}
    control = objections["check"]["relation"]["corrects"]
    write("relate", control, "Verify this run", "--source", "qa/stop")
    inward = read("revisit", "--source", "qa/stop", "--since", saved)
    assert by_claim(inward).keys() == {"repair", "log", "check", "choice"}
    assert by_claim(inward, "link").keys() == {"repair", "log"}
    assert by_claim(inward)["check"]["anchor_at_start"] is None

    # The control also exposes the earlier citation of tests/operations.py.
    assert by_claim(inward)["choice"]["anchor"]["via"] == "suggested_citation"

    attempts = read("activity", "--session-filter", "returning", "--limit", "500")["attempts"]
    reads = [r for r in attempts if r["operation"] == "revisit"]
    assert any(r["result"]["miss"] for r in reads)
    logged = next(r for r in reads if r["request"]["since"] == saved and r["result"]["more"])
    assert logged["request"]["selector"] == {"source": source} and logged["pin"] == end
    assert logged["result"]["count"] == 1 and logged["result"]["items"][0]["event"] == 20
    assert all('"excerpt"' not in json.dumps(r["result"]) for r in reads)

    visit(saved, "--after", "1", error="required")
    visit(saved, "--at", end, "--after", "99", error="invalid revisit offset")
    visit(end, "--at", saved, error="inconsistent revisit range")
    visit(f"rev:{project}:8", error="omits arrivals")
    visit(f"at:{project}:9:14", error="invalid view pin")
    visit(f"at:{uuid.uuid4()}:8:14", error="different project")
    if other is None:
        # Force an internal page boundary. Corrupt only this disposable case.
        baseline = visit(saved)
        last = baseline["through"]
        with closing(sqlite3.connect(home / "simplex.sqlite")) as db:
            db.executemany(
                """INSERT INTO simplex_receipt(project_id,id,event,actor,request_id,run_id,
                   client_build,finding,received_under) VALUES(?,?,?,'fixture',?,'seed','seed',?,13)""",
                ((project, str(uuid.uuid4()), last + i, str(uuid.uuid4()),
                  json.dumps({"note": "Other work", "source": f"elsewhere/{i}"}))
                 for i in range(1, 502)))
            db.execute("UPDATE simplex_project SET last_event=? WHERE id=?", (last + 501, project))
            db.commit()
            assert visit(saved)["items"] == baseline["items"]
            db.execute("DELETE FROM simplex_receipt WHERE project_id=? AND event=?", (project, last + 1))
            db.commit()
            visit(saved, error="missing or duplicate project event")
            assert visit(saved, "--at", end) == current
            db.execute("DELETE FROM simplex_receipt WHERE project_id=? AND event>?", (project, last))
            db.execute("UPDATE simplex_project SET last_event=? WHERE id=?", (last, project))
            db.commit()
        assert visit(saved) == baseline

    # The original report never supplied a reviewed input. Only its locator
    # joins the file suggestion to the separate owner decision.
    original = write("note", "Same component", "--source", "old.py")["receipt"]
    owner = write("note", "Owner confirms the boundary")["receipt"]
    via = write("relate", original, "Moved file", "--source", "new.py")["receipt"]
    draft["claim"]["id"] = "boundary"
    draft["inputs"][0].update(receipt=owner, disposition="incorporated")
    for base, locator in [(13, "old.py"), (14, "elsewhere")]:
        draft["base"] = base
        draft["evidence"][0]["source"] = locator
        path.write_text(json.dumps(draft), encoding="utf-8")
        write("publish", path, "--digest", write("preview", path)["digest"])
        if base == 13:
            earlier = read("context", "--source", "new.py", "--explain")
            assert "boundary" in earlier["explanation"]["records"]
    challenge = write("note", "Verify the owner's scope", "--challenges", owner)["receipt"]
    assert "boundary" not in read("context", "--source", "new.py", "--explain")["explanation"]["records"]
    returned = read("--operation-id", "moved", "revisit", "--source", "new.py", "--since", earlier["pin"])
    claim = by_claim(returned)["boundary"]
    route = claim["anchor_at_start"]
    assert route == claim["anchor"] and route["revision"] == 14
    assert route["via"] == "suggested_citation" and route["original_receipt"] == original
    assert route["source_receipt"] == via and "receipt" not in route and not route["withdrawn"]
    assert by_claim(returned, "objection")["boundary"]["receipt"] == challenge
    call, = read("activity", "--operation-filter", "moved")["attempts"]
    assert by_claim(call["result"])["boundary"]["anchor_at_start"] == route


if __name__ == "__main__":
    import operations

    binary = Path(sys.argv[1]).resolve(strict=True)
    home = Path(sys.argv[2]).resolve()
    home.mkdir()  # Refuse to reuse an existing home.
    run = operations.client(home, binary)
    project, _, pins = operations.reconsider.exercise(home, run)
    print(json.dumps(dict(project=project, source="tests/operations.py", pins=pins)))
