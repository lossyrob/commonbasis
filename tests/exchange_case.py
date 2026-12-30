"""Product path on both stores. This regression uses two projects, not an independent peer."""
from copy import deepcopy
from unittest.mock import patch

import basis
import exchange
from tools.exchange.example import STREAM, issue, offer, request


def refuses(fn, *args, **kw):
    try:
        fn(*args, **kw)
    except ValueError:
        return
    raise AssertionError("expected refusal")


def verify(host, home, run, call):
    found = call("read", "find", clue="cli.yml")["questions"]
    item, = found
    assert item["name"] == "launcher" and item["status"] == "selected" and "cli" in item["matched"]
    assert basis.handle(host, "read", item["read"])["question"] == "launcher"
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
    assert request(host, "rely", **dict(reply, id="guide1"))["delivery"] == "received"
    # Omit the decisive installed evidence, preserving contrary and independent facts.
    partial = offer(host, "b", "a")
    partial["sources"].remove("98b62d9-local")
    refuses(request, host, "offer", **dict(partial, allow_gaps=False))
    narrower = issue(host, **partial)
    assert b"tests/operations.py at 8b16f39" not in basis.encode(narrower["facts"])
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
    return old
