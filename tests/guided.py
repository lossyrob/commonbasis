"""Follow guided reads from a proposal despite unrelated matches and a later withdrawal."""
from functools import partial
import json
import uuid


def exercise(home, run, other=None):
    project = run("project", "create", "guided")["id"]
    dest = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", dest]
    write = partial(run, *args, "--session", "designer")
    read = partial(other or run, *args, "--session", "receiver")
    path = home / "guided.json"
    source = "design/import.md"
    subject = "subject-import-limits"

    def record(by, locator, **action):
        data = dict(source=locator, revision="1", basis=write("view")["pin"],
                    entry=dict(by=by, reason="Check the import before rollout", action=action))
        path.write_text(json.dumps(data), encoding="utf-8")
        return write("workstream", "--record", path, "--request", str(uuid.uuid4()))

    proposal = record("designer", source, kind="proposal", intent="Compare importers", checks=[
        dict(id="rows", outcome="Retain every row", verify="Compare counts", consumer="lead")])
    p = proposal["event"]
    adoption = record("lead", "issue/2", kind="adopt", proposal=p,
                      discretion="Compare fixtures", escalate="Ask before using live data")["event"]
    accepted = record("developer", "issue/3", kind="accept", adoption=adoption,
                      scope="Offline samples only")["event"]

    # Neither the proposal nor the suggestion is selected. The reviewed subject
    # cites the proposal's source and incorporates a separate report.
    report = write("note", "The sample has no duplicates")
    draft = dict(
        project=project, base=0,
        claim=dict(id=subject, kind="condition", scope="Fixtures", text="Compare row counts"),
        inputs=[dict(receipt=report["receipt"], disposition="incorporated", reason="Sample limit")],
        evidence=[dict(source=source, revision="1", passage="Compare importers", sha256="auto")],
        reason="Detect missing rows", holds="Offline only", unknown="Duplicate handling",
        next="Check repeated rows")
    path.write_text(json.dumps(draft), encoding="utf-8")
    write("publish", path, "--digest", write("preview", path)["digest"])
    suggestion = write("relate", proposal["receipt"], "Compare the sample limits", "--topic", subject)
    question = "Can we still proceed?"
    # Alongside the exact event these word matches fill a normal 12-item page.
    for n in range(11):
        write("note", f"Unrelated shipment {n}. {question}")
    discover = partial(read, "--operation-id", "proposal", "discover", question, "--event", str(p), "--limit", "1")

    def follow(page, action):
        step, = [s for s in page["guide"]["reads"] if s["event"] == p and s["action"] == action]
        argv = step["args"]
        assert step["why"].strip() and argv[argv.index("--at") + 1] == page["pin"]
        result = read(*argv)
        assert result["pin"] == page["pin"]
        return result

    # A complete word match can refer to different work. Change the
    # query at the same pin and restart pagination from the beginning.
    vague = read("discover", question)
    assert not vague["unmatched"] and vague["total"] == 11
    assert not any(step["action"] == "workstream" for step in vague["guide"]["reads"])
    for selector in (["Who can compare importers?"], ["--source", source]):
        anchored = read("discover", *selector, "--at", vague["pin"])
        assert any(i["event"] == p for i in anchored["items"])
        assert any(i.get("claim") == subject for i in anchored["items"])
        # Select by the question of responsibility, without an event ID.
        offer, = [step for step in anchored["guide"]["reads"] if step["action"] == "workstream"]
        returned = read(*offer["args"])
        assert returned["pin"] == vague["pin"]
        assert offer["event"] == p
        if selector[0] == "--source":
            file_return = returned

    first = discover("--at", vague["pin"])
    assert first["next_after"] == 1 and first["items"][0]["event"] == p
    normal = read("discover", question, "--event", str(p), "--at", first["pin"])
    assert len(normal["items"]) == 12 and normal["next_after"] == 12
    assert not any(i["event"] == suggestion["event"] for i in normal["items"])
    assert normal["guide"]["reads"][:2] == first["guide"]["reads"]
    assert first["guide"]["not_on_page"] == ["all_terms_in_one_record"]
    explanation, = [s for s in first["guide"]["reads"] if s["action"] == "explain"]
    assert explanation["suggestion"] == suggestion["event"]

    # Two proposals cite the same file. The disputed one ranks higher,
    # while only the other has a suggestion leading to reviewed limits.
    competing = record("release", source, kind="proposal", intent="Sign the shipping build", checks=[
        dict(id="sign", outcome="Build verified", verify="Check signature", consumer="ops")])
    write("note", "Wrong archive", "--challenges", competing["receipt"])
    shared = read("discover", "--source", source)
    reads = shared["guide"]["reads"]
    assert len(reads) == 5 and shared["guide"]["other_reads"] > 0
    for action in ("workstream", "explain"):
        assert [s["event"] for s in reads if s["action"] == action] == [competing["event"], p]
    assert follow(shared, "workstream")["delegation"][str(p)]["adoptions"][str(adoption)]["acceptances"] == [accepted]
    assert subject in follow(shared, "explain")["explanation"]["records"]

    write("note", "Wrong sample", "--withdraws", suggestion["receipt"])

    # Follow the original instructions after the change, without supplying a
    # subject ID, source path, acceptance ID or newer pin to the reader.
    stream = follow(first, "workstream")
    assert stream == file_return
    assert stream["delegation"][str(p)]["adoptions"][str(adoption)]["acceptances"] == [accepted]
    actions = {e["event"]: e["entry"]["action"] for e in stream["entries"]}
    assert actions[adoption]["escalate"] == "Ask before using live data"
    assert actions[accepted]["scope"] == "Offline samples only"
    context = follow(first, "explain")
    assert context["selector"] == {"receipt": proposal["receipt"]}
    assert not context["reviewed_ids"]
    detail = context["explanation"]
    via, = [r for r in detail["routes"] if r.get("via") == suggestion["receipt"]]
    assert via["receipt"] == proposal["receipt"] and via["evidence_ids"] == [subject]
    assert not via["via_input_ids"]
    assert detail["records"][subject]["change"]["unknown"] == "Duplicate handling"

    latest = discover()
    assert latest["pin"] != first["pin"]
    assert not any("suggestion" in s for s in latest["guide"]["reads"])
    changed = follow(latest, "explain")
    assert changed["withdrawn_matches"][0]["via"]["receipt"] == suggestion["receipt"]
    assert subject not in changed["explanation"]["records"]
    assert discover("--at", first["pin"]) == first

    # A claim and a proposal are both exact matches, one per page.
    both = read("discover", "--event", str(p), "--claim", subject, "--limit", "1")
    assert both["guide"]["not_on_page"] == ["event"]
    trace, = both["guide"]["reads"]
    assert trace["action"] == "trace"
    reviewed = read(*trace["args"])
    assert reviewed["pin"] == both["pin"] and reviewed["focus"] == subject
    more = read("discover", "--event", str(p), "--claim", subject, "--limit", "1",
                "--at", both["pin"], "--after", str(both["next_after"]))
    assert more["guide"]["not_on_page"] == ["claim"]
    miss = read("discover", "--source", "unrelated.md")
    assert miss["guide"] == {"reads": [], "not_on_page": [], "other_reads": 0}

    # Only references to recommended reads are projected. Following them
    # creates separate calls. A recommendation is no evidence of use.
    calls = read("activity", "--operation-filter", "proposal")["attempts"]
    first_saved = next(c["result"] for c in calls if c["operation"] == "discover")
    assert first_saved["guide"]["reads"] == [
        {"event": p, "action": "workstream"},
        {"event": p, "action": "explain", "suggestion": suggestion["event"]}]
    assert first_saved["guide"]["not_on_page"] == ["all_terms_in_one_record"]
    assert "args" not in json.dumps(first_saved["guide"])

    # A claim ID can look like an option, or be too long to repeat in a
    # recommendation. Both cases lead to the exact published record.
    for rev, identifier in enumerate(("--help", "λ" * 300), 1):
        note = write("note", f"Evidence for revision {rev+1}")
        draft["base"] = rev
        draft["claim"]["id"] = identifier
        draft["inputs"][0]["receipt"] = note["receipt"]
        path.write_text(json.dumps(draft), encoding="utf-8")
        write("publish", path, "--digest", write("preview", path)["digest"])
        found = read("discover", "--claim=" + identifier, "--limit", "1")
        step, = found["guide"]["reads"]
        result = read(*step["args"])
        assert result["pin"] == found["pin"]
        if rev == 1:
            assert result["focus"] == identifier and step["action"] == "trace"
        else:
            assert step["action"] == "history" and identifier not in step["args"]
            assert result["revisions"][0]["change"]["claim"]["id"] == identifier

    # Several reviewed claims cite the same source. Offer two, count
    # further choices and keep the page budget even with two streams.
    crowded = read("discover", "--source", source)
    offers = crowded["guide"]["reads"]
    assert len(offers) == 5 and crowded["guide"]["other_reads"] > 0
    assert len({s["event"] for s in offers if s["action"] in ("trace", "history")}) == 2
