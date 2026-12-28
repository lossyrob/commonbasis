"""Discover the reviewed decision behind an input, even alongside a direct citation."""

from contextlib import closing
from functools import partial
import json
import sqlite3
import uuid


def exercise(home, run, other=None):
    project = run("project", "create", "discover")["id"]
    dest = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", dest]
    write = partial(run, *args, "--session", "designer")
    read = partial(other or run, *args, "--session", "receiver")
    find = partial(read, "discover")
    path = home / "discover.json"
    source = "src/store/workstream.rs"
    subject = "subject-database-performance"

    def publish(base, key, text, receipt, locator="review", links=()):
        draft = dict(project=project, base=base, claim=dict(
            id=key, text=text, kind="decision", scope="local", links=links),
            inputs=[dict(receipt=r, disposition="incorporated", reason="Scope retained")
                    for r in ([receipt] if isinstance(receipt, str) else receipt)],
            reason="Evidence from a single test", holds="Existing readers",
            unknown="private qualification", next="Check the next client",
            evidence=[dict(source=locator, revision=str(base + 1), passage=text, sha256="auto")])
        path.write_text(json.dumps(draft), encoding="utf-8")
        write("publish", path, "--digest", write("preview", path)["digest"])

    def claims(page):
        return {i["claim"]: i for i in page["items"] if "claim" in i}

    def items(page):
        return {i["event"]: i for i in page["items"]}

    def route(item, name):
        return next(v for v in item["via"] if v["route"] == name)

    original = write("note", "private report", "--source", source)
    publish(0, "return", "Use the original decision", original["receipt"])
    early = find("--source", source)
    assert not read("context", "--source", source)["reviewed_ids"]
    assert route(claims(early)["return"], "selected_input")["from_event"] == original["event"]
    assert early["guide"]["reads"][0]["event"] == claims(early)["return"]["event"]
    second = write("note", "Compare lookup cost", "--source", "bench")
    publish(1, "reduce", "Skip unrelated decoding", second["receipt"], source)
    assert read("context", "--source", source)["reviewed_ids"] == ["reduce"]
    by_file = find("--source", source)
    guided = [s for s in by_file["guide"]["reads"] if s["action"] == "trace"]
    assert [read(*s["args"])["focus"] for s in guided] == ["reduce", "return"]
    partial_hit = find("--source", source, "--limit", "1")
    assert partial_hit["next_after"] == 1 and partial_hit["items"][0]["claim"] == "reduce"
    assert partial_hit["items"][0]["exact"] == ["source"]
    assert partial_hit["items"][0]["claim_scope"] == "local"
    assert find("--source", source, "--at", early["pin"]) == early
    suggest = write("relate", original["receipt"], "See also the handoff", "--topic", subject)
    later = find("--source", source, "--limit", "1", "--at", partial_hit["pin"], "--after", "1")
    assert later["items"][0]["claim"] == "return"
    assert later["total"] == partial_hit["total"] == 4
    topic = find("--topic", subject)
    assert subject not in claims(topic)
    assert items(topic)[suggest["event"]]["topic"] == subject
    assert items(topic)[suggest["event"]]["target_event"] == original["event"]
    # A review reached through a suggestion should not outrank the actual words.
    assert find("database performance")["items"][0]["event"] == suggest["event"]
    assert route(items(topic)[original["event"]], "suggested_here")["from_event"] == suggest["event"]
    assert "return" in claims(topic)
    report = write("note", "Separate response size from client time")
    publish(2, subject, "Database performance includes storage costs", report["receipt"], links=[
        dict(kind="mentions", target="reduce", revision=2, reason="A useful example")])
    q = "What do we know about database performance?"
    concept = find(q)
    assert concept["term_count"] == 2 and concept["items"][0]["claim"] == subject
    assert concept["items"][0]["matched_terms"] == ["database", "performance"]
    assert not route(claims(concept)["reduce"], "links_to")["changed"]
    assert claims(find("--topic", subject))[subject]["exact"] == ["topic"]
    assert find("--topic", subject, "--at", topic["pin"]) == topic
    missed = find(q, "--source", "absent", "--claim", subject)
    assert missed["unmatched"] == ["source"]
    assert find("database wolves")["unmatched"] == ["all_terms_in_one_record"]
    assert not find("--source", "absent")["total"]
    assert not find("--receipt", str(uuid.uuid4()))["items"]

    # Withdraw the suggestion alone. A selected report remains a route by receipt.
    write("note", "Withdraw this path", "--withdraws", suggest["receipt"])
    changed = find("--topic", subject)
    assert items(changed)[suggest["event"]]["withdrawn"]
    assert original["event"] not in items(changed)
    correction = write("note", "Wrong comparison", "--challenges", original["receipt"])
    assert route(claims(find("--receipt", correction["receipt"]))["return"], "input_thread")
    publish(3, "return", "Use the narrowed result", correction["receipt"])
    via = claims(find("--source", source))["return"]
    assert via["revision"] == 4 and via["thread_disputed"]
    assert route(via, "selected_input")["changed"]
    assert route(claims(find("--event", "2"))["return"], "earlier_publication")["revision"] == 1
    publish(4, "reduce", "Use narrower inputs", second["receipt"])
    new = find("--claim", subject)
    link = route(claims(new)["reduce"], "links_to")
    assert link["changed"] and link["revision"] == 2 and link["link"] == "mentions"
    assert find(q, "--at", concept["pin"]) == concept

    def record(**action):
        data = dict(source="issue/7", revision="3", basis=read("view")["pin"],
                    entry=dict(by="lead", reason="private direction", action=action))
        path.write_text(json.dumps(data), encoding="utf-8")
        return write("workstream", "--record", path, "--request", str(uuid.uuid4()))["event"]

    p = record(kind="proposal", intent="Review new limits", checks=[
        dict(id="read", outcome="Record scope", verify="Check evidence", consumer="lead",
             claims=[subject])])
    a = record(kind="adopt", proposal=p, discretion="Local only", escalate="Ask for deployment")
    by_event = find("--event", str(p))
    assert items(by_event)[a]["stream"] == p
    assert route(claims(by_event)[subject], "named_in_check")["from_event"] == p
    assert route(items(find("--claim", subject))[p], "check_names")
    assert str(a) in read("workstream", "--event", str(p), "--at", by_event["pin"])[
        "delegation"][str(p)]["adoptions"]
    find("--source", source, "--after", "99", "--at", early["pin"], error="invalid discover offset")
    find("--source", source, "--at", f"rev:{project}:1", error="revision pin omits arrivals")
    find("the?", error="search terms")
    find("x" * 513, error="512 bytes")

    exact = find("Who can do this?", "--event", str(p))
    assert exact["items"] == by_event["items"] and exact["term_count"] == 0
    assert exact["unmatched"] == ["no_search_terms"]
    request = record(kind="request", proposal=p, check="read", ask="Compare benchmark conditions")
    assert not find("kind")["items"]
    words_only = find("request ask")
    assert words_only["unmatched"] == ["all_terms_in_one_record"]
    assert request not in items(words_only)  # The adoption actually says "Ask".
    assert find("benchmark conditions")["items"][0]["event"] == request

    # A later qualification need not share any words or challenge the first account.
    question = "Who can merge this guide?"
    early_note = write("note", question, "--source", "issue/8")
    answer = write("note", "Within this work delegation.", "--corroborates", early_note["receipt"])
    first = find(question, "--limit", "1")
    only, = first["items"]
    assert only["latest_reply"] == answer["event"] and not only["thread_disputed"]
    thread = read("context", "--receipt", only["receipt"], "--explain", "--at", first["pin"])
    assert thread["notes"][-1]["arrival"]["receipt"] == answer["receipt"]

    publish(5, "clearance", "Editorial procedures", early_note["receipt"])
    reviewed, = find("Editorial procedures", "--limit", "1")["items"]
    assert reviewed["latest_reply"] == answer["event"] and not reviewed["thread_disputed"]

    # Word matches fill the preview before the seventh, exact, selected input.
    words = [write("note", "Bluebird")["receipt"] for _ in range(12)]
    key = write("note", "Only this source", "--source", "file.rs")
    publish(6, "many", "Retain the original scope", [*words[:6], key["receipt"]])
    combined = ["Bluebird", "--source", "file.rs", "--limit", "1"]
    ranked = find(*combined)
    winner, = ranked["items"]
    assert winner["claim"] == "many" and winner["more_routes"] == 1
    assert len(winner["via"]) == 6 and winner["via"][0]["from_event"] == key["event"]
    assert winner["via"][0]["route"] == "selected_input"
    assert find("Bluebird", "--source", "file.rs")["items"][0] == winner

    # Legacy clients can submit ordinary locators using the reserved prefix.
    locator = f"commonbasis:relevance:v1:{uuid.uuid4()}:topic:{subject}"
    write("note", "Ordinary old locator", "--source", locator, error="no such contribution")
    if other is None:
        # Current clients reject a missing target. Model a legacy note only in
        # this disposable SQLite project and check both readers at the same pin.
        plain = write("note", "Ordinary old locator")
        with closing(sqlite3.connect(home / "simplex.sqlite")) as db:
            db.execute("UPDATE simplex_receipt SET finding=? WHERE project_id=? AND id=?",
                       (json.dumps(dict(plain["finding"], source=locator)), project, plain["receipt"]))
            db.commit()
        assert plain["event"] not in items(find("--topic", subject))
        assert plain["event"] not in items(find("--claim", subject))
        direct, = find("--source", locator)["items"]
        assert direct["kind"] == "report" and direct["receipt"] == plain["receipt"]
        assert "target_event" not in direct and "topic" not in direct
        assert read("context", "--source", locator)["matches"][0]["receipt"] == plain["receipt"]
    valid = suggest["finding"]["source"]
    assert items(find("--source", valid))[suggest["event"]]["target_event"] == original["event"]
    assert find(*combined, "--at", ranked["pin"]) == ranked

    attempts = read("activity", "--session-filter", "receiver", "--limit", "500")["attempts"]
    calls = [c for c in attempts if c["operation"] == "discover" and c["status"] == "ok"]
    assert any(c["result"]["miss"] for c in calls)
    assert any(c["result"]["more"] and c["result"]["count"] == 1 for c in calls)
    case = next(c for c in calls if c["request"]["selector"].get("source") == "absent"
                and c["request"]["selector"].get("text") == q)
    assert case["result"]["unmatched"] == ["source"] and not case["result"]["miss"]
    logged = next(c["result"] for c in calls if c["request"]["selector"].get("text") == "Bluebird")
    assert logged["items"][0]["via"] == winner["via"] and logged["items"][0]["more_routes"] == 1
    assert "private" not in json.dumps(calls)
    assert any("return" in c["result"]["claims"] and original["receipt"] in c["result"]["receipts"]
               for c in calls)
