"""Return to an evolving workstream in a disposable project."""
from functools import partial
import json
import uuid


def exercise(home, run, other=None):
    project = run("project", "create", "workstream")["id"]
    destination = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", destination]
    write = partial(run, *args, "--session", "designer")
    read = partial(other or run, *args, "--session", "receiver")
    path = home / "entry.json"
    command = ["workstream", "--record", path, "--request"]
    basis = read("view")["pin"]
    initial = basis

    def add(kind, source="consumer.rs", revision="1", by="contributor",
            why="private rationale", as_of=None, error=None, **fields):
        nonlocal basis
        payload = dict(source=source, revision=revision, basis=as_of or basis,
                       entry=dict(by=by, reason=why, action=dict(kind=kind, **fields)))
        path.write_text(json.dumps(payload), encoding="utf-8")
        key = str(uuid.uuid4())
        reply = write(*command, key, error=error)
        if error:
            return
        if reply["event"] == 1:
            assert write(*command, key) == reply
            run("--project", project, *command, key, error="--expect-destination")
            payload["entry"]["reason"] = "different"
            path.write_text(json.dumps(payload), encoding="utf-8")
            write(*command, key, error="request_conflict")
        basis = read("context", "--source", source)["pin"]
        return reply["event"]

    def check(key, **extra):
        return dict(id=key, consumer="maintainer", outcome="Verify " + key,
                    verify="Check reference origin", **extra)

    def proposal(*checks, **fields):
        return add("proposal", intent="Independent comparison", checks=list(checks), **fields)

    def assess(p, key, state="observed", **extra):
        return add("assess", proposal=p, check=key, state=state, next="Inspect evidence", **extra)

    def lookup(source="consumer.rs", at=None):
        return read("workstream", "--source", source, *(["--at", at] if at else []))

    def status(page, p, key):
        return page["checks"][str(p)][key]

    def report(page, event):
        return next(e for e in page["entries"] if e["event"] == event)

    def receipt(page, event):
        return report(page, event)["receipt"]

    method = proposal(check("oracle"), check("rollout"), source="unused.md")
    original = assess(method, "oracle", source="run/1")
    foundation = proposal(check("prototype"))
    selected = add("select", proposal=foundation, by="owner", source="issue/8")
    assert not lookup("issue/8")["streams"][str(foundation)]["adoptions"]
    use = dict(proposal=method, check="oracle", reason="Use the proposed expected output.", relies=True)
    reference = dict(use, relies=False, reason="Borrow only the presentation.")
    first = proposal(check("comparison", uses=[use]), check("delivery", requires=["comparison"]),
                     check("control", uses=[reference]), revision="4", revises=foundation)
    decision = add("adopt", proposal=first, discretion="Design prototype", escalate="Live trial",
                   by="owner", source="issue/8")
    assert lookup()["streams"][str(foundation)]["adoptions"] == {str(decision): []}
    accepted = add("accept", adoption=decision, scope="Prototype only", by="developer")
    request = add("request", proposal=first, check="comparison", ask="Confirm A", source="issue/8")
    passed = assess(first, "comparison")
    assess(method, "rollout", "deferred", source="unused.md")
    prior = basis
    before = lookup()
    assert not status(before, first, "comparison")["reconsider"]
    assert before["streams"][str(foundation)]["adoptions"] == {str(decision): [accepted]}
    assert before["streams"][str(foundation)]["selections"] == [selected]
    assert before["streams"][str(foundation)]["requests"] == {str(request): []}

    # The method's proposal was never adopted. First an ordinary pending note,
    # then an attributed reassessment. Neither changes the adopted geometry.
    target = receipt(before, original)
    challenge = write("note", "Expected output uses the same parser.",
                      "--challenges", target, "--source", "correction/1")["receipt"]
    pending = lookup("correction/1")
    assert pending["streams"] == read("workstream", "--receipt", challenge)["streams"]
    assert pending["streams"][str(method)]["adoptions"] == {}
    assert status(pending, first, "comparison")["reconsider"] == [
        {"borrowed": {"proposal": method, "check": "oracle"}}]
    assert status(pending, first, "delivery")["reconsider"] == [{"requires": "comparison"}]
    assert not status(pending, first, "control")["reconsider"]
    # Impact starts at the correction alone. The other borrowed part and
    # the same proposal's rollout have different consequences.
    hit = read("impact", "--source", "correction/1", "--at", pending["pin"])
    reached = {i["check"]: i for i in hit["items"] if i["kind"] == "check"}
    assert set(reached) == {"oracle", "comparison", "delivery", "control"}
    assert reached["comparison"]["adoptions"] == [decision]
    assert reached["comparison"]["path"][-1]["relies"] is True
    assert reached["delivery"]["reconsider"] == [{"requires": "comparison"}]
    assert reached["control"]["route"] == "reference" and not reached["control"]["reconsider"]
    assert not read("impact", "--source", "correction/1", "--at", prior)["items"]
    basis = pending["pin"]
    correction = assess(method, "oracle", "contradicted", replaces=original, source="correction/2")
    revised = proposal(check("comparison", uses=[reference]), revision="5", revises=first)
    answer = add("answer", request=request, reply="Done", source="issue/8")
    page = lookup("correction/2")
    assert page["matched"] == [correction]
    assert page["streams"] == read("workstream", "--event", str(first))["streams"]
    assert page["streams"] == lookup("issue/8")["streams"]
    summary = page["streams"][str(foundation)]
    assert summary["proposals"] == [foundation, first, revised]
    assert summary["adoptions"] == {str(decision): [accepted]}
    assert summary["requests"] == {str(request): [answer]}
    assert status(page, method, "oracle")["reported"] == "contradicted"
    assert status(page, method, "oracle")["disputed_history"] == [original]
    impacts = read("impact", "--event", str(correction), "--at", page["pin"])
    oracle = next(i for i in impacts["items"] if i.get("check") == "oracle")
    assert oracle["disputed_count"] == 1 and oracle["disputed_history"] == [original]
    assert status(page, first, "comparison")["reports"] == [passed]
    assert status(page, first, "comparison")["reconsider"]
    assert status(page, revised, "comparison") == dict(reports=[], reported=None, reconsider=[])
    assert lookup(at=prior) == before
    assert not lookup("other.rs")["entries"]
    empty = lookup(at=initial)
    assert not empty["entries"] and not empty["delegation"]

    # Two branches can claim the same predecessor at the same pin. A late
    # acceptance or answer still belongs to its original adoption or request.
    branch = proposal(check("comparison"), check("delivery", requires=["comparison"]),
                      revision="5b", revises=first)
    fork = basis
    adopt = dict(proposal=revised, discretion="Use fixture", escalate="Live trial", replaces=decision)
    successor = add("adopt", **adopt)
    assert lookup()["streams"][str(foundation)]["adoptions"] == {str(successor): []}
    rival = add("adopt", **dict(adopt, proposal=branch), as_of=fork, by="other")
    late = add("accept", adoption=decision, scope="Read logs only", by="tester", as_of=prior)
    new = add("request", proposal=revised, check="comparison", ask="Confirm A")
    done = add("answer", request=request, reply="Done", source="run/old", as_of=prior)
    returned = lookup("run/old")
    assert returned["matched"] == [done]
    delegation = returned["delegation"]
    assert delegation[str(foundation)] == dict(
        stream=foundation, revises=None, selections=[selected], adoptions={}, requests=[])
    assert delegation[str(method)]["adoptions"] == {}
    assert report(returned, done)["entry"]["action"]["request"] == request
    old = report(returned, request)["entry"]["action"]
    assert (old["proposal"], old["check"]) == (first, "comparison")
    assert delegation[str(first)] == dict(
        stream=foundation, revises=foundation, selections=[], requests=[request],
        adoptions={str(decision): dict(replaces=None, acceptances=[accepted, late])})
    bounds = report(returned, decision)["entry"]["action"]
    assert (bounds["discretion"], bounds["escalate"]) == ("Design prototype", "Live trial")
    assert report(returned, late)["entry"]["action"]["scope"] == "Read logs only"
    for version, chosen in [(revised, successor), (branch, rival)]:
        assert delegation[str(version)]["revises"] == first
        assert delegation[str(version)]["adoptions"] == {
            str(chosen): dict(replaces=decision, acceptances=[])}
        assert report(returned, chosen)["basis"] == fork
    assert delegation[str(revised)]["requests"] == [new]
    stream = returned["streams"][str(foundation)]
    assert stream["adoptions"] == {str(successor): [], str(rival): []}
    assert stream["requests"] == {str(request): [answer, done], str(new): []}
    assert not status(returned, revised, "comparison")["reports"]
    assert lookup(at=report(returned, done)["basis"]) == before
    at_choice = read("workstream", "--event", str(first), "--at", fork)
    assert at_choice["streams"][str(foundation)]["adoptions"] == {str(decision): [accepted]}
    assert at_choice["delegation"][str(branch)]["adoptions"] == {}
    assert status(at_choice, method, "oracle")["disputed_history"] == [original]
    assess(revised, "comparison", replaces=passed, error="replace only")
    assess(first, "comparison", as_of=initial, error="after basis")
    proposal(check("x"), check("x"), error="duplicate check")
    proposal(check("x", requires=["x"]), error="earlier check")
    proposal(check("x", uses=[dict(use, check="missing")]), error="unknown check")
    proposal(check("x", claims=["absent"]), error="unknown claim")
    add("answer", request=decision, reply="Done", error="expected a request")
    add("adopt", proposal=method, discretion="x", escalate="y", replaces=decision,
        error="same workstream")
    # Invalid events describe the whole project, even after withdrawal.
    # They must not turn an unrelated empty search into a hit in activity.
    bad = write("note", "commonbasis:workstream:v1\nmalformed", "--source", "bad.md")
    with_invalid = lookup()
    assert with_invalid["invalid"] == [bad["event"]]
    write("note", "Wrong format", "--withdraws", bad["receipt"])
    assert not lookup("missing.rs")["entries"]
    calls = read("activity", "--session-filter", "receiver", "--limit", "500")["attempts"]
    hit, miss = [call["result"] for call in calls[-2:]]
    assert hit["checks"] == with_invalid["checks"]
    assert hit["streams"] == with_invalid["streams"]
    assert hit["invalid"] == miss["invalid"] == [bad["event"]]
    assert hit["miss"] is False and miss["miss"] is True
    history = read("activity", "--receipt", target)["attempts"]
    assert {a["operation"] for a in history} >= {"workstream", "workstream-record"}
    assert "private rationale" not in json.dumps(history)
    assert any(a["result"]["already_at_observed_head"] for a in
               read("activity", "--session-filter", "designer")["attempts"]
               if a["operation"] == "workstream-record" and a["status"] == "ok")

    contested = lookup()
    write("note", "Wrong version", "--withdraws", receipt(contested, successor))
    assert lookup()["streams"][str(foundation)]["adoptions"] == {str(successor): [], str(rival): []}
    write("note", "Other proposal", "--challenges", receipt(contested, rival))
    challenge = write("note", "Wrong method", "--challenges", receipt(contested, correction))
    write("note", "Keep the other report", "--corroborates", receipt(contested, passed))
    contested = lookup()
    stream = contested["streams"][str(foundation)]
    assert stream["adoptions"] == {str(successor): [], str(rival): [], str(decision): [accepted, late]}
    assert contested["delegation"] == delegation
    assert set(stream["objections"]) == {str(successor), str(rival)}
    disputed = status(contested, method, "oracle")
    assert disputed["reported"] is None and disputed["reports"] == [original, correction]
    assert "disputed_history" not in disputed
    assert {"disputed": correction} in disputed["reconsider"]
    assert contested["streams"][str(method)]["objections"][str(correction)] == [challenge["event"]]

    # A competing adoption of the same version can set different limits.
    alternate = add("adopt", **dict(adopt, discretion="Read logs only"), as_of=fork)
    accepted_alternate = add("accept", adoption=alternate, scope="Read logs")
    assert lookup()["delegation"][str(revised)]["adoptions"] == {
        str(successor): dict(replaces=decision, acceptances=[]),
        str(alternate): dict(replaces=decision, acceptances=[accepted_alternate])}

    # A different contributor can report success. Preserve the earlier
    # objection even after the dependent's active prompt clears.
    earlier = assess(branch, "comparison", source="run/2")
    supported = write("note", "Matched", "--corroborates", receipt(lookup(), earlier))
    disputed = write("note", "Wrong parser", "--challenges", supported["receipt"], "--source", "run/2")
    basis = lookup("run/2")["pin"]
    repaired = assess(branch, "comparison", replaces=earlier, source="run/3", by="other")
    latest = lookup("run/2")
    assert status(latest, branch, "comparison") == dict(
        reports=[repaired], reported="observed", reconsider=[], disputed_history=[earlier])
    assert latest["streams"][str(foundation)]["objections"][str(earlier)] == [disputed["event"]]
    assert not status(latest, branch, "delivery")["reconsider"]
    at_repair = lookup("run/2", at=report(latest, repaired)["basis"])
    assert status(at_repair, branch, "comparison") == dict(
        reports=[earlier], reported="observed", reconsider=[{"disputed": earlier}])
    assert status(at_repair, branch, "delivery")["reconsider"] == [{"requires": "comparison"}]

    def publish(base, text, item=None):
        if item is None:
            item = write("note", text, "--source", "source.md")
        draft = dict(
            project=project, base=base,
            claim=dict(id="retention", kind="condition", text=text, scope="comparison"),
            holds="Keep the old results.", reason=text, unknown="Other clients", next="Check runs.",
            inputs=[dict(receipt=item["receipt"], disposition="incorporated", reason=text)],
            evidence=[dict(source="guide.md", revision=str(base + 1), passage=text, sha256="auto")])
        path.write_text(json.dumps(draft), encoding="utf-8")
        preview = write("preview", path)
        write("publish", path, "--digest", preview["digest"])
        return item

    input_note = publish(0, "Keep both reports.")
    basis = read("view")["pin"]
    uses = proposal(check("supported", claims=["retention"]), source="report.rs")
    saved = lookup("guide.md")
    assert saved["matched"] == [uses] and not status(saved, uses, "supported")["reconsider"]
    assert lookup("source.md")["matched"] == [uses]
    assert read("workstream", "--event", str(input_note["event"]))["matched"] == [uses]
    assert read("workstream", "--receipt", input_note["receipt"])["matched"] == [uses]
    write("note", "Lost the first report", "--challenges", input_note["receipt"],
          "--source", "problem.md")
    assert status(lookup("problem.md"), uses, "supported")["reconsider"] == [{"claim": "retention"}]
    publish(1, "Keep the second report.")
    assert lookup("problem.md")["matched"] == [uses]
    assert status(lookup("guide.md"), uses, "supported")["reconsider"] == [{"claim": "retention"}]
    assert saved == lookup("guide.md", at=saved["pin"])
    old = input_note["receipt"]
    missing = read("workstream", "--receipt", old)
    assert not missing["entries"]
    at = ["--at", missing["pin"]]
    trace = read("context", "--receipt", old, "--explain", *at)
    rev = trace["explanation"]["tracked_inputs"][old]["selected_at"]["retention"]
    pub, = read("history", "--after-revision", str(rev - 1), "--limit", "1", *at)["revisions"]
    assert read("workstream", "--event", str(pub["event"]), *at)["matched"] == [uses]
    proposal(check("foreign"), as_of="at:" + str(uuid.uuid4()) + ":0:0", error="different project")
    proposal(check("limit"), why="x" * 65536, error="64 KiB")
    proposal(check("unknown"), as_of=f"rev:{project}:1", error="view pin")

    # A review can select a workstream receipt. Both submissions (including
    # a retry) should be reachable from its input on the exported activity page.
    selected = receipt(contested, method)
    publish(2, "Use the independent comparison.", read("receipt", selected))
    page = home / "workstream-activity.html"
    exported = read("activity", "--receipt", selected, "--html", page)
    assert exported["next_after"] is None
    data = page.read_text(encoding="utf-8").split('<script id="activity" type="application/json">')[1]
    calls = json.loads(data.split("</script>")[0])["attempts"]
    for op, field in [("preview", "candidate"), ("publish", "change")]:
        review, = [a for a in calls if a["operation"] == op]
        assert review["result"][field]["inputs"][0]["receipt"] == selected
    attempts = [a for a in calls if a["result"].get("receipt") == selected]
    assert [(a["operation"], a["result"].get("already_at_observed_head")) for a in attempts] == [
        ("workstream-record", False), ("workstream-record", True), ("receipt", None)]
