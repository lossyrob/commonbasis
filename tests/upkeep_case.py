"""Controlled turnover and correction exercise for the two native store backends."""

from copy import copy
from tempfile import TemporaryDirectory
from unittest.mock import patch

import basis
import upkeep


RUN = dict(issuer="build", project="restore", run="west", attempt="2")
OBSERVATION = dict(kind="observation", subjects=["old-registry"], execution=RUN,
                   source="restore.log#L8", revision="r8", passage="West shows V4 policy.")
OBJECTION = dict(kind="objection", subjects=["boot"], conditions=["wall"], execution=RUN,
                 source="network.log#L5", revision="n5", passage="Firewall active after initialization.",
                 scope="West", proposition="A startup fetch could explain the policy.",
                 check="Inspect from process startup.")
OPEN = dict(kind="opportunity", use="retirement-west", date="2026-07-01T12:00:00Z",
            subjects=["old-registry"], conditions=["wall"], source="ops/checklist", revision="a",
            passage="Retire original service?", owner="ops", authority="owners@1#ops",
            route="ops/review", deadline="2026-07-02T12:00:00Z", reader="catalog",
            question="old-registry", premises=["No startup fetch"], return_at="2026-07-01T14:00:00Z",
            end="retirement or cancellation")
MESSAGE = dict(survives="West displayed policy.", uncertainty="It might have been fetched.",
               check="Check isolation from startup.")
ACTION = dict(source="review/7", revision="1", passage="Registry review",
              date="2026-07-01T14:00:00Z", authority="owners@1#ops", use=OPEN["use"])


def refuses(fn, *args, **kw):
    try:
        fn(*args, **kw)
    except ValueError:
        return
    raise AssertionError("expected refusal")


def record(host, record, **kw):
    return basis.handle(host, "use", dict(op="record-use", record=record, **kw))


def review(call, inputs, scope):
    args = dict(inputs=inputs, scope=scope, authority="review team / policy",
                statement="West displayed policy.", reason="Read the exact target log.",
                unknown="Independent recovery", check="Verify isolation.")
    p = call("maintain", "consider", **args)
    assert not p["stale"]
    result = call("maintain", "consider", **args, at=p["at"], approve=p["digest"])
    assert not result["recheck"]
    return result["publication"]


def verify(host, home, run, call):
    assert not host.view
    initial = host.head()["pin"]
    for role in ("read", "submit", "use"):
        call(role, "contribute", record=OBSERVATION, error=True)
    for role in ("contribute", "read", "maintain"):
        call(role, "record-use", record=OPEN, error=True)
    call("contribute", "consider", error=True)
    call("contribute", "contribute", record=dict(OBSERVATION, state="reviewed"), error=True)
    call("contribute", "contribute", record=OPEN, error=True)
    call("read", "draft", record=OBSERVATION)
    assert host.head()["pin"] == initial
    original = call("contribute", "contribute", record=OBSERVATION)["receipt"]
    # The interruption left a standalone observation. Start with the service only.
    evidence, = call("read", "discover", clue="retire old registry?")["records"]
    assert evidence["receipt"] == original and evidence["value"]["passage"] == OBSERVATION["passage"]
    meaning = dict(OBSERVATION, kind="interpretation", refs=[original],
                   proposition="Backup recovery could explain V4.", conditions=["wall"],
                   scope="West", rivals=["Startup download"], check="Confirm isolation.")
    proposed = call("contribute", "contribute", record=meaning)["receipt"]
    refined = dict(meaning, kind="refinement", previous=proposed, proposition="Presence alone suffices for display.")
    amended = call("contribute", "contribute", record=refined)["receipt"]
    # A separate observation reports the same run. Losing the reply does not justify resubmission.
    second = copy(host)
    second.reporter = "specialist-2"
    send = second.send

    def lost(ticket):
        assert send(ticket)["delivery"] == "received"
        return dict(delivery="unknown", request=ticket["request"])

    with patch.object(second, "send", lost):
        unknown = upkeep.contribute(second, dict(OBSERVATION, source="second.log"))
    request = unknown["request"]
    assert unknown["delivery"] == "unknown" and host.recover(request)["delivery"] == "unknown"
    ack = second.recover(request, retry=True)
    assert ack["delivery"] == "received" and ack["reporter"] == "specialist-2"
    pin = host.head()["pin"]
    assert second.recover(request, retry=True) == ack and pin == host.head()["pin"]
    challenged = dict(OBJECTION, execution=dict(RUN, attempt="1"), refs=[original])
    objection = call("contribute", "contribute", record=challenged)["receipt"]
    pending = call("read", "discover", clue="old registry", before=initial)
    assert not pending["gaps"] and pending["interval"] == 5
    assert pending["structured_objections"] == [objection]
    assert len(pending["executions"][upkeep.execution_id(RUN)]) == 4
    inputs = {original: "incorporated", proposed: "no_change", amended: "incorporated",
              ack["receipt"]: "incorporated", objection: "no_change"}
    publication = review(call, inputs, "West policy display only")
    assert publication["change"]["claim"]["scope"] == "West policy display only"
    assert not run("--project", host.project, "--expect-destination", host.destination,
                   "reports", "--pending")["reports"]
    # Empty queue, continuing disagreement, explicit provisional decision on an unverified premise.
    after = call("read", "discover", source=OBSERVATION["source"], before=pending["at"])
    assert after["interval"] == 1 and after["structured_objections"] == [objection]
    assert all(row["reviews"] for row in after["records"])
    owner = copy(host)
    owner.use_id = OPEN["use"]
    registration = record(owner, dict(OPEN, refs=[amended]))
    assert not registration["recheck"]
    provisional = dict(ACTION, kind="decision", position="provisional", previous=registration["receipt"],
                       rule="Independent recovery required", grounds="V4 displayed", alternatives=["repeat"],
                       refs=[amended], conditions=["wall"], uncertainty="Startup fetch", next="Verify wall")
    current = upkeep.binding(OPEN)
    refuses(record, owner, dict(provisional, use="other"), current=current)
    refuses(record, owner, provisional, current=dict(current, owner="other"))
    used = record(owner, provisional, current=current)
    assert not used["recheck"]
    native = run("--project", host.project, "--expect-destination", host.destination,
                 "note", "Startup bypass?", "--challenges", original)["receipt"]
    recheck = upkeep.recheck(owner, use=OPEN["use"], current=current)
    assert "evidence" in recheck["changed"]
    decision = dict(provisional, previous=used["receipt"], position="rejected",
                    grounds="Startup remains disputed", revision="2")
    changed = record(owner, decision, current=current)
    assert changed["recheck"] and "evidence" in changed["changed"]
    assert not upkeep.recheck(owner, use=OPEN["use"], current=current)["incomplete"]
    # A second, explicitly scoped review covers the dated decision report.
    args = dict(inputs={changed["receipt"]: "incorporated"}, statement="The team kept the check.",
                authority="registry owner review", scope="West rejection at review/7 v2 only",
                reason="The dated decision rejects reliance on display alone.",
                unknown="Service shutdown", check="Check startup.")
    preview = call("maintain", "consider", **args)
    # A planted, unlinked note checks only the search mechanism. The receiving
    # reader starts with no locator and gets no credit for following a rename.
    unlinked = run("--project", host.project, "--expect-destination", host.destination,
                   "note", "Registry withdrawal in North uses the earlier display.", "--source", "archive/12")
    search = call("read", "discover", clue="registry withdrawal")
    frozen = {r["receipt"]: r for r in search["records"]}
    lead = frozen[unlinked["receipt"]]
    assert lead["value"] is None and "word:withdrawal" in lead["matched"]
    call("maintain", "consider", at=preview["at"], approve=preview["digest"], error=True, **args)
    call("maintain", "consider", at=search["at"], approve=preview["digest"], error=True, **args)
    preview = call("maintain", "consider", **args)
    call("maintain", "consider", at=preview["at"], approve=preview["digest"], **args)
    evidence = call("read", "discover", subject="old-registry")
    assert evidence["native_challenges"] == [native] and evidence["structured_objections"] == [objection]
    reviewed = next(r for r in evidence["records"] if r["receipt"] == changed["receipt"])
    assert reviewed["reviews"][0]["claim"]["scope"] == args["scope"]
    host.native("rebuild-catalog")
    assert call("read", "discover", subject="old-registry") == evidence
    with TemporaryDirectory(dir=home) as directory, patch.object(upkeep, "clock", return_value=ACTION["date"]):
        integrated(owner, directory)
        unrelated_fork(owner)
    print("Upkeep round trip", host.base[2], flush=True)


def unrelated_fork(owner):
    """Use the actual grants to correct an account unrelated to the saved question."""
    from test_support import recovery
    owner.use_id = "independent-check"
    question = owner.view["queries"]["startup"]
    question["scope"] = recovery()
    fact = dict(OBSERVATION, source="other.log#L2", subjects=["other"], execution=dict(RUN, run="elsewhere"))
    first = upkeep.contribute(owner, fact)["receipt"]
    reg = dict(OPEN, reader="query", question="startup", conditions=["isolation"], use=owner.use_id)
    record(owner, reg)
    for passage in ("V3", "V4"):
        upkeep.contribute(owner, dict(fact, passage=passage, previous=first))
        result = upkeep.recheck(owner, use=reg["use"], current=upkeep.binding(reg))
        assert not result["incomplete"], result
        uses = result["answer"]["support"]["uses"]
        assert uses["presence"]["goal"]["impact"] == "survives"
        assert uses["retire"]["goal"]["impact"] == "lost_last"
    question["scope"]["population"]["waiver"]["receipt"] = first
    result = upkeep.recheck(owner, use=reg["use"], current=upkeep.binding(reg))
    assert result["incomplete"] and any("competing" in gap for gap in result["answer"]["gaps"])


def integrated(owner, directory):
    """Use the real host-held question with an initially empty set, then a new match."""
    from test_support import WEST, recovery
    owner.use_id = "switch-west"
    query = dict(sql="SELECT event, kind FROM knowledge WHERE execution_id=:id AND kind='objection' ORDER BY event",
                 params={"id": upkeep.execution_id(WEST)}, definitions={}, key=["event"], scope=recovery())
    owner.view = dict(directory=directory, actor=owner.head()["actor"], project=owner.project,
                      destination=owner.destination, audience="team", generation="original",
                      grant="local", queries={"startup": query})
    reg = dict(OPEN, reader="query", question="startup", conditions=["isolation"], use=owner.use_id)
    opened = record(owner, reg)
    assert opened["assessment"]["matches"] == 0 and not opened["recheck"], opened
    received = upkeep.contribute(owner, dict(OBJECTION, execution=WEST, conditions=["isolation"]))

    def check(current, **kw):
        op = "consequence" if kw else "recheck"
        return basis.handle(owner, "use", dict(op=op, use=owner.use_id, current=current, **kw))

    current = upkeep.binding(reg)
    fresh = check(current)
    assert fresh["answer"]["matches"] == [dict(event=received["event"], kind="objection")]
    assert not fresh["incomplete"] and "evidence" in fresh["changed"]
    assert fresh["answer"]["changes"]["evidence"]["added"]
    checks = fresh["answer"]["support"]["uses"]
    assert checks["retire"]["goal"]["impact"] == "lost_last"
    assert checks["presence"]["goal"]["impact"] == checks["seed"]["goal"]["impact"] == "survives"
    assert checks["east"]["goal"]["impact"] == "unknown"
    moved = dict(reg, source="retire/plan", revision="b", owner="release", authority="owners@2#release",
                 route="release/review", previous=opened["receipt"])
    move = record(owner, moved)
    refuses(check, current)
    current = upkeep.binding(moved)
    query["scope"] = recovery("independent")
    alternative = check(current)
    assert alternative["answer"]["changes"]["meaning"]["support_changed"]
    assert not alternative["answer"]["changes"]["evidence"]["added"]
    checks = alternative["answer"]["support"]["uses"]
    assert checks["retire"]["goal"]["impact"] == "survives"
    assert checks["waiver"]["citations"]["first"]["impact"] == "lost_last"
    query["scope"] = recovery()
    draft = check(current, message=MESSAGE)
    assert not draft["hold"]
    action = dict(ACTION, use=owner.use_id, authority=current["authority"])

    def append(kind, previous, **extra):
        value = dict(action, kind=kind, previous=previous["receipt"], **extra)
        result = record(owner, value, current=current)
        assert result["delivery"] == "received" and not result["recheck"], result
        return result

    delivered = append("delivery", move, draft=draft["draft"], **MESSAGE)
    assert check(current, message=MESSAGE)["repeat"]
    response = append("response", delivered, answer="retained", reason="Kept the independent drill.")
    effect = append("effect", response, outcome="retained", reason="Signed plan still requires isolation.")
    closed = append("close", effect, status="completed", remaining="Startup unknown", reopen="New log",
                    acceptance="Owner completed checklist.")
    assert closed["receipt"]
    refuses(check, current)


def restored(host):
    competing = upkeep.discover(host, subject="other")
    assert competing["gaps"] and len(competing["forks"]) == 1
    assert len(next(iter(competing["forks"].values()))) == 2
    recovered = upkeep.discover(host, use="switch-west")
    assert not recovered["gaps"] and len(recovered["structured_objections"]) == 2
    values = [r["value"] for r in recovered["records"] if r["value"]]
    steps = [v for v in values if v.get("use") == "switch-west"]
    assert [v["kind"] for v in steps] == ["opportunity", "opportunity", "delivery", "response", "effect", "close"]
    assert steps[0]["assessment"]["matches"] == 0 and steps[-1]["assessment"]["matches"] == 1
    assert [v["position"] for v in values if v["kind"] == "decision"] == ["provisional", "rejected"]
