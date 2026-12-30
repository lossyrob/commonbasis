"""Product path on both stores. This regression uses two projects, not an independent peer."""
from copy import deepcopy
import subprocess
from unittest.mock import Mock, patch

import basis
import exchange
from tools.exchange.example import STREAM, issue, offer, request


def refuses(fn, *args, **kw):
    try:
        fn(*args, **kw)
    except ValueError:
        return
    raise AssertionError("expected refusal")


def boundaries(first):
    # A complete count after removing a contrary row proves nothing about
    # that row. Never derive a public identifier from the private content.
    hidden = "restricted account and location"
    inputs = dict(evidence=dict(sources={"s": "public log @7", "private": hidden}),
                  libraries=[dict(atoms={"passed": "Completed"})])
    node = dict(literal="passed", observation="internal", supporting=["s"],
                opposing=["private"], gap=None, challenges=[])
    options = dict(result=dict(inputs=inputs), observations={"internal": "run7"}, sources=["s"])
    refuses(exchange.Projection(**options, allow_gaps=False).literal, node)
    projection = exchange.Projection(**options, allow_gaps=True)
    fact = projection.literal(node)
    rule = dict(meaning="Check", imports=[], routes=[[fact]])
    packet = dict(first, facts=projection.facts, rules={"check": rule})
    assert all(k not in str(packet) for k in ("internal", "private", hidden))
    assert exchange.inspect(packet)["rules"]["check"]["state"] == "open"
    # Independent support survives. A contested negation is still open.
    packet["facts"]["other"] = dict(observation="run8", meaning="Failed", yes=[], no=["log @8"], open=[])
    rule["routes"] = [["!" + fact], ["!other"]]
    status = exchange.inspect(packet)["rules"]["check"]
    assert status == dict(state="supported", routes=["open", "supported"])
    # Local meanings survive a shared spelling. Reject joins by alias alone.
    changed = deepcopy(packet)
    changed["facts"]["other"]["meaning"] = "Skipped"
    assert exchange.compare(packet, changed)["facts"] == ["other"]
    refuses(exchange.inspect, dict(first, rules={"x": dict(rule, test="missing")}))
    # Two writers can both have previewed the same predecessor. Replay
    # collapses identical arrivals but refuses a fork, even after rebuild.
    ledger = Mock()
    def entries(*packets):
        return [(dict(receipt=str(i), event=i, actor="reviewer"), dict(packet=p, direction="in"))
                for i, p in enumerate(packets)]
    ledger.exchange_entries.return_value = entries(first, first)
    assert len(exchange.History(ledger, STREAM, "at").records) == 1
    ledger.exchange_entries.return_value = entries(first, dict(first, edition="z", request="z"))
    refuses(exchange.History, ledger, STREAM, "at")


def verify(host, home, run, call):
    found = call("read", "find", clue="cli.yml")["questions"]
    item, = found
    assert item["name"] == "launcher" and item["status"] == "selected" and "cli" in item["matched"]
    initial = basis.handle(host, "read", item["read"])
    assert initial["question"] == "launcher" and not initial["incomplete"]
    selection = host.inputs("launcher")
    change = dict(selection["parts"]["use:guide"], source="guide/replacement")
    host.amend("launcher", {"use:guide": change}, selection["version"])
    hit, = host.find("citing replacement")["questions"]
    assert hit["matched"] == ["citing"] and hit["other_matches"] == ["replacement"]
    earlier, = host.find("replacement")["questions"]
    assert earlier["status"] == "past or draft match" and not earlier["matched"]
    opts = offer(host, "a")
    call("read", "offer", error=True, **opts)
    call("submit", "receive", error=True)
    draft = request(host, "offer", **opts)
    assert draft["calculation"]["rules"]["windows"]["state"] == "supported"
    assert not request(host, "exchanges")["records"]
    tampered = dict(opts, description=dict(opts["description"], purpose="different"))
    refuses(request, host, "offer", **tampered, at=draft["at"], approve=draft["digest"])
    host.leave("Recheck installed coverage before sharing.")
    refuses(request, host, "offer", **opts, at=draft["at"], approve=draft["digest"])
    first = issue(host, **opts)
    boundaries(first)
    old = host.head()["pin"]
    for bad in (dict(first, format="future"), dict(first, extra=True), dict(first, facts={}),
                dict(first, rules={"x": dict(meaning="unknown", imports=[], routes=[["!missing"]])})):
        refuses(exchange.inspect, bad)
    conflict = deepcopy(first)
    conflict["facts"]["p1"].update(yes=["Y"], no=["N"])
    assert exchange.inspect(conflict)["literals"]["!p1"] == "open"
    assert exchange.inspect(first) == call("maintain", "inspect", packet=first)
    project = run("project", "create", "second")["id"]
    dest = run("--project", project, "destination")["destination"]
    second = basis.Host(host.base[0], host.base[2], project, dest, journal=home, reporter="second")

    def peer(op, **args):
        return basis.handle(second, "maintain", dict(op=op, stream=STREAM, operator="maintenance", **args))

    refuses(peer, "receive", packet=dict(first, previous="unknown"))
    refuses(peer, "receive", packet=dict(first, audience="elsewhere"))
    saved = second.send

    def lost(ticket):
        assert saved(ticket)["delivery"] == "received"
        return dict(delivery="unknown", request=ticket["request"])

    with patch.object(second, "send", lost):
        unknown = peer("receive", packet=first)
    assert unknown["delivery"] == "unknown"
    repeated = second.recover(unknown["request"])
    assert repeated["delivery"] == "received"
    assert peer("receive", packet=first)["receipt"] == repeated["receipt"]
    refuses(peer, "receive", packet=dict(first, scope="different"))
    reply = dict(edition="a", request="review-a", id="one", by="reader", use="runbook", artifact="queue",
                 date="2026-12-30", revision="r1", decision="open",
                 reason="Please check the Windows route.", remaining="Review installed invocation.")
    preview = peer("reply", **reply)
    report = peer("reply", **reply, at=preview["at"], approve=preview["digest"])["packet"]
    prior = peer("exchanges", edition="a")
    assert prior["currency"] == "unverified" and prior["reports"][0]["packet"] == report
    send = second.record_exchange

    def interleave(*args):
        second.leave("New evidence just before returning.")
        return send(*args)

    another = dict(reply, id="two")
    preview = peer("reply", **another)
    with patch.object(second, "record_exchange", interleave):
        held = peer("reply", **another, at=preview["at"], approve=preview["digest"])
    assert held["delivery"] == "received" and held["hold"] and "packet" not in held
    preview = peer("reply", **another)
    assert preview["recorded"] == held["receipt"]
    replay = peer("reply", **another, at=preview["at"], approve=preview["digest"])
    assert replay["delivery"] == "duplicate" and replay["packet"]["id"] == "two"
    assert request(host, "rely", **dict(reply, id="guide1"))["delivery"] == "received"
    # Omit the decisive installed evidence, preserving contrary and independent facts.
    partial = offer(host, "b", "a")
    partial["sources"].remove("98b62d9-local")
    refuses(request, host, "offer", **dict(partial, allow_gaps=False))
    narrower = issue(host, **partial)
    withheld = host.inputs("launcher")["parts"]["evidence"]["sources"]["98b62d9-local"]
    assert withheld.encode() not in basis.encode(narrower)
    assert exchange.inspect(narrower)["rules"]["windows"]["state"] == "open"
    peer("receive", packet=narrower)
    stale = peer("exchanges", current=dict(edition="a", request="review-a"), edition="b")
    assert stale["currency"] == "mismatch" and not stale["reports"]
    assert stale["changes"]["states"]["windows"] == ["supported", "open"]
    refuses(peer, "receive", packet=dict(first, edition="c", previous="b"))
    refuses(peer, "receive", packet=dict(first, edition="c", request="new", previous="a"))
    refuses(request, host, "receive", packet=dict(report, edition="b"))
    returned = request(host, "receive", packet=report)
    assert returned["historical"] and not returned["reviewed"]
    found = call("maintain", "exchanges", clue="queue")
    lookup, = found["reads"]
    assert lookup["stream"] == STREAM
    assert basis.handle(host, "maintain", lookup)["latest"] == "b"
    assert call("maintain", "exchanges", clue="queue", at=old)["reads"] == []
    assert request(host, "receive", packet=report)["delivery"] == "duplicate"
    refuses(request, host, "receive", packet=dict(report, decision="relied"))
    answer = host.ask("launcher")
    assert returned["receipt"] in {r["receipt"] for r in answer["leads"]}
    assert request(host, "exchanges", at=old)["latest"] == "a"
    assert not request(host, "exchanges", edition="b")["reports"]
    assert request(host, "exchanges", edition="a")["reports"][-1]["packet"] == report
    # Partial reversal. The second owner still has to decide.
    options = offer(host, "c", "b")
    changed = issue(host, **options)
    peer("receive", packet=changed)
    assert peer("exchanges", edition="c")["changes"]["states"]["windows"] == ["open", "supported"]
    assert request(host, "exchanges", edition="c")["calculation"] == exchange.inspect(first)
    # A prose objection can reach the original offer through the question
    # or through its own text, including after another edition was issued.
    parent = request(host, "exchanges", edition="a")["offer"]["receipt"]
    def submit(words):
        return run("--project", host.project, "--expect-destination", host.destination,
                   "note", words, "--challenges", parent)["receipt"]
    objections = {submit("Does installed include TLS?"), submit("Check this again.")}
    for _ in range(2):
        reading = host.ask("launcher", check="windows")
        detail = host.why("launcher", reading["at"], "windows")
        leads = {lead["receipt"] for lead in detail["leads"]}
        assert objections <= leads and returned["receipt"] in leads and parent not in leads
        draft = request(host, "offer", **offer(host, "d", "c"))
        assert objections <= set(draft["local"]["leads"])
        host.native("rebuild-catalog")
    write = host.record_exchange

    def race(*args):
        submit("Concurrent counterexample.")
        return write(*args)

    proposed = offer(host, "d", "c")
    with patch.object(host, "record_exchange", race):
        held = confirm(host, proposed)
    assert held["delivery"] == "received" and held["hold"] and "packet" not in held
    replay = confirm(host, proposed)
    assert replay["delivery"] == "duplicate" and replay["receipt"] == held["receipt"]

    def interrupt(*args):
        result = write(*args)
        host.head = Mock(side_effect=subprocess.TimeoutExpired("readback", 90))
        return result

    with patch.object(host, "record_exchange", interrupt), patch.object(host, "head", host.head):
        held = confirm(host, offer(host, "e", "d"))
    assert held["receipt"] and held["hold"] and "packet" not in held
    assert request(host, "exchanges")["latest"] == "e"
    return old


def confirm(host, options):
    preview = request(host, "offer", **options)
    return request(host, "offer", **options, at=preview["at"], approve=preview["digest"])
