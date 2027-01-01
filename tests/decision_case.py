"""One private investigation and a successor with a different grant, on disposable stores."""
import argparse
from collections import Counter
from contextlib import nullcontext
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from design_scan_case import receipt
import participate_case
from participate_case import (basis, client, configure, disposable_server, encode, fill, invoke, launch,
                              update, upkeep)


OPEN = "Keep the shared project current."
LIMIT = "A disposable copy alone does not exercise this responsibility."
WORK = "Check a live correction with its maintainer."
KEEP = "Keep the existing installation check."
FALLBACK = "Preserve the prior client if verification fails."

# Run the actual archive with clean reconstruction forced for this one process. The adapter
# exposes no such flag. Only the reader's own switch is set, as the archive imports it.
CLEAN = """
import builtins, runpy, sys
find = builtins.__import__
def clean(name, *args, **kwargs):
    module = find(name, *args, **kwargs)
    if name == 'design_scan':
        module.CLEAN = True
    return module
builtins.__import__ = clean
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""


def clean(program, profile, flag=None):
    command = launch(program, profile, flag)
    return command[:2] + ["-c", CLEAN] + command[2:]


def settled(result):
    """An account answer without the time of its latest step, which its journal seal also covers."""
    journal = result["journal"]
    step = dict(journal["trace"][-1], at_time=None)
    return dict(result, journal=dict(journal, seal=None, trace=journal["trace"][:-1] + [step]))


def finding(n):
    if n in (1, 520):
        return upkeep.finding(dict(kind="observation", subjects=["design/1", "idea:shared-upkeep"],
                                   source="purpose", revision="v1", passage=OPEN,
                                   conditions=[LIMIT] if n == 520 else []))
    if n in (5, 6):
        idea, goal = (("timeliness", "Reach the owner before the choice closes.") if n == 5 else
                      ("recovery", "Restore a readable copy."))
        return upkeep.finding(dict(kind="observation", subjects=["design/1", "idea:" + idea],
                                   source="objective/" + idea, revision="v1", passage=goal))
    if n in (2, 3, 4):
        return basis.plain(["A disposable reader passed.", "Install the verified archive.",
                            "The job invokes that archive."][n-2], ["trial", "install", "job"][n-2], "v1")
    return basis.plain("A separate copy opened.", "trial-copies", "v1")


def proposal(host, run):
    """A successful restore can coexist with an untested delivery plan."""
    path = host.journal / "proposal.json"

    def record(**action):
        entry = dict(by="example planner", reason="Check recovery", action=action)
        path.write_bytes(encode(dict(basis=host.head()["pin"], source="example/plan", revision="r1", entry=entry)))
        return run("workstream", "--record", path, "--request", str(uuid4()))

    item = record(kind="proposal", intent="Maintain a recoverable project.", checks=[
        dict(id="copy", consumer="planner", outcome="Restored records are readable.", verify="Read the restored copy.")])
    record(kind="assess", proposal=item["event"], check="copy", state="observed", next="Retain the test.")
    common = dict(by="example reviewer", revision="r1", source="example/review")
    return dict(proposal=item["event"], receipt=item["receipt"],
                links={"shared-upkeep": ["copy"], "timeliness": ["copy"], "recovery": ["copy"]},
                reports=[dict(common, idea="shared-upkeep", state="weakened", reason=LIMIT),
                         dict(common, idea="timeliness", state="planned", reason="Send a note on the next use."),
                         dict(common, idea="recovery", state="served", reason="The restored copy reopened.")])


def session(program, reader, run):
    """A separate read-only session. Count actual JSON request payloads, excluding the RPC envelope."""
    import subprocess
    from participate_case import environment
    descriptor = invoke(program, reader, flag="--register-stdio")["mcpServers"]["commonbasis"]
    command = [descriptor["command"], *descriptor["args"]]
    totals = []
    with subprocess.Popen(command, env=environment(), stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
        def send(request):
            child.stdin.write(encode(dict(jsonrpc="2.0", **request)) + b"\n")
            child.stdin.flush()
            if "id" in request:
                return basis.strict(child.stdout.readline())["result"]

        def step(data):
            size = len(encode(data))
            request = dict(id=len(totals)+2, method="tools/call", params=dict(
                name="commonbasis_read", arguments=dict(request=encode(data).decode())))
            result = send(request)
            assert not result["isError"]
            answer = basis.strict(result["content"][0]["text"].encode())
            totals.append((size, len(encode(answer))))
            return answer

        send(dict(id=1, method="initialize", params=dict(protocolVersion="2025-11-25")))
        send(dict(method="notifications/initialized"))
        result = step(dict(op="account", question="What deserves attention?", history=True))
        while (result.get("progress") or {}).get("remaining"):
            result = step(result["next"])
        first = result["journal"]
        assert isinstance(first, str) and len(first) == 64
        other = step(dict(op="account", journal=first, read=dict(route="amendments")))
        assert other["coverage"]["amendments"] == "unconfigured" and "notice" in other and not other["gaps"]
        opened = step(dict(op="account", journal=other["journal"], read=result["items"][0]["read"]))
        assert opened["coverage"]["opened"] == 1 and opened["journal"] != other["journal"]
        latest = opened["journal"]

        def advance(**change):
            nonlocal latest
            result = step(dict(op="account", journal=latest, **change))
            latest = result["journal"]
            assert isinstance(latest, str) and len(latest) == 64
            return result

        first = opened["originals"][0]
        other = advance(read=dict(route="open", receipts=[receipt(2)]))["originals"][0]
        items = (first, other)
        advance(weigh=dict(remaining=8, delivery=1, required=2, now="Keep the check.", choose="stop",
                           alternatives={"repeat": dict(time=4, tradeoff="A repeated trial adds little.")},
                           because="The question is scope.", reverse="An unseen revision."))
        advance(assess={i["receipt"]: dict(by="planner", state="support", checked="original",
                                          because="Read at source.", clause=i["value"]["passage"]) for i in items})
        action = dict(do="Keep the check.", fallback="Wait.", reopen="Changed evidence.",
                      alternative="A trial if the scope changes.", because="The trial has narrower scope.",
                      required=[first["receipt"]], challenge=other["receipt"], independent="Separate sources.",
                      watch=[dict(route="receipt", value=first["receipt"])],
                      tracker=dict(source="plan", revision="r1", state="open"))
        offer = dict(by="planner", actions=dict(review=action),
                     sources={i["value"]["source"]: i["value"]["revision"] for i in items},
                     answer="\n".join([action["do"], action["fallback"], *(i["value"]["passage"] for i in items)]))
        run("note", "Independent housekeeping.", "--source", "separate", "--revision", "1")
        held = advance(offer=offer)
        assert held["hold"] and "Wait." in held["owner"] and action["do"] not in held["owner"]
        resumed = advance(**held["resume"])
        assert resumed["before"] != resumed["at"] and not resumed["reopen"]
        sent = advance(offer=offer)
        assert not sent["hold"] and "No amendment route configured" in sent["owner"]
        child.stdin.close()
        assert child.wait(timeout=30) == 0
    print("Stdio request / response bytes", totals, flush=True)


def exercise(root, exe, server, forced=False):
    home = root / "home"
    _, run, select = client(home, exe, server, "postgres")
    run("migrate")
    project = run("project", "create", "decision-account")["id"]
    destination = run("--project", project, "destination")["destination"]
    select(project)
    host = basis.Host(exe, "case" if server else "local", project, destination, journal=home, reporter="exercise")
    program = root / "reader.pyz"
    basis.pack(program)
    fill(home / "simplex.sqlite", server and server[0], project, 0, 520, finding=finding)
    work = proposal(host, run)
    gate = {"standing": [dict(source="purpose", revision="v1")],
            "amendments": [dict(source="new/name", revision="v2")]}

    def reader(name, writes=False, entry=gate):
        directory = root / (name + "-view")
        directory.mkdir(mode=0o700)
        host.view = dict(directory=str(directory), actor=host.head()["actor"], project=project,
                         destination=destination, generation="original", audience="team", grant=name, focus={})
        profile = configure(root / name, program, host, grant=name, writes=writes)
        update(profile, "profile", dict(basis.strict(profile.read_bytes()), entry=entry))
        return profile

    first, second = reader("planner", True), reader("reviewer")
    # Same cutoff throughout. Rebuilding the catalog restores availability.
    # A different successful lookup cannot retire the missing route.
    retry = reader("retry", entry=dict(gate, amendments=[dict(source="install", revision="v1")]))
    initial = invoke(program, retry, dict(op="account", question="Inspect corrections."))
    assert initial["gaps"]
    journal = initial["journal"]

    def check(route, **args):
        nonlocal journal
        data = invoke(program, retry, dict(op="account", journal=journal, read=dict(route=route, **args)))
        assert data["at"] == initial["at"]
        journal = data["journal"]
        return data

    assert check("amendments")["gaps"]
    host.native("rebuild-catalog")
    assert check("purposes")["total"] == 4
    assert check("source", value="job")["coverage"]["unresolved_routes"] == [dict(route="amendments")]
    restored = check("amendments")
    assert restored["total"] == 1 and not restored["coverage"]["gaps"]
    assert journal["trace"][0]["gaps"] and journal["trace"][1]["gaps"]
    print("Separate catalog retry control", host.base[2], "five reads at one cutoff", flush=True)
    session(program, reader("mcp", entry=dict(standing=gate["standing"])), run)
    costs = []

    def call(command, profile=first):
        while True:
            reply = invoke(program, profile, command, flag="--measure")
            costs.append(reply["work"])
            data = reply["result"]
            if data.get("progress") and data["progress"]["remaining"]:
                assert data["hold"] and "journal" not in data
                command = data["next"]
            else:
                return data

    result = call(dict(op="consult", question="What deserves attention?"))
    pin = result["at"]
    for command in (dict(op="locate", source="purpose"),
                    dict(op="look", clue="purpose", question="How should we plan?")):
        cards = call(command)["matches"]
        found = {m["receipt"]: m for m in cards}
        assert found[receipt(1)]["excerpt"] == found[receipt(520)]["excerpt"]
        detail = found[receipt(520)]["preview"]
        assert not detail["clipped"] and detail["limits"]["conditions"] == [LIMIT]
        assert not found[receipt(1)]["preview"]["limits"]

    intent = call(result["account"])
    assert intent["at"] == pin and [r["event"] for r in intent["items"]] == [5, 6, 1, 520]
    journal = intent["journal"]

    def step(**args):
        nonlocal journal
        result = call(dict(op="account", journal=journal, **args))
        journal = result["journal"]
        return result

    assert step(read=dict(route="amendments"))["total"] == 0
    check = dict(value="purpose", known=[receipt(520)])
    assert step(read=dict(route="outer", **check))["probe"]["status"] == "miss"
    assert step(read=dict(route="source", **check))["probe"]["status"] == "found"
    offers = step(read=dict(route="all", offset=510))
    assert offers["items"][9]["position"] == 520
    step(screen=[520])
    sampled = step(read=dict(route="sample", value="untouched"))
    assert sampled["total"] == sampled["origins"]
    step(weigh=dict(remaining=9, delivery=2, required=4, now="Retain the old checks.",
                    alternatives={"repeat": dict(time=3, tradeoff="Repeats the same setup."),
                                  "inspect": dict(time=2, tradeoff="A different participant could reveal a miss.")},
                    choose="inspect", because="Only this read tests the scope.", reverse="A matching prior test."))
    ids = [receipt(i) for i in (1, 520, 2, 3, 4)]
    opened = step(read=dict(route="open", receipts=ids))
    assert opened["coverage"]["unassessed"] == sorted(ids)
    repeat = dict(op="account", journal=journal, compare_work=work)
    assessed_work = step(compare_work=work)
    first_work = costs[-1]
    compare = assessed_work["work"]
    assert compare == call(dict(op="design", history=True, at=pin, work=work))["work"]
    assert not compare["unmapped"] and not compare["links_without_assessment"]
    assert assessed_work["adequacy"]["reported_served"] == ["recovery"]
    planned, = assessed_work["adequacy"]["planned_only"]
    assert planned["idea"] == "timeliness" and planned["checks"] == ["copy"]
    assert planned["reports"][0]["by"] == "example reviewer" and "hold" not in assessed_work
    assert compare["concerns"] == ["shared-upkeep"] and not compare["stream"]["consumers"]["copy"]["unproven"]
    if not forced:
        # Outside the measured workflow. Repeat the first comparison from the journal it started
        # with, twice in new processes and once with clean reconstruction forced.
        replies = [invoke(program, first, repeat, flag="--measure") for _ in range(2)]
        with patch.object(participate_case, "launch", clean):
            replies.append(invoke(program, first, repeat, flag="--measure"))
        end = int(pin.split(":")[-1])
        for reply in replies:
            assert settled(reply["result"]) == settled(assessed_work)
            assert reply["work"]["native"]["calls"] == first_work["native"]["calls"]
            assert reply["work"]["response_bytes"] == first_work["response_bytes"]
        local = [first_work["history"], *(reply["work"]["history"] for reply in replies)]
        assert [[h[k] for k in ("decoded", "indexed", "rebuilt", "reused", "lookup_bytes")] for h in local] == [
            [end, end, 1, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 1, 0], [end, end, 0, 0, 0]]
        assert not local[3]["checked_bytes"] and not local[3]["retained_writes"]
        print("Separate work comparison control", host.base[2],
              "first, two repeats from the same journal and one forced clean repeat", local, flush=True)
    assessed = {k: dict(state="support", because="Inspected in the example.", by="planner",
                        checked="original", clause=clause) for k, clause in zip(ids, [
                            OPEN, OPEN, "The disposable check passed.", "Installation is required.", "The job runs it."])}
    assessed[receipt(520)]["parts"] = [dict(clause=LIMIT)]
    assessed[receipt(2)]["state"] = "contrary"
    step(assess=assessed)
    trackers = {"shared": dict(source="plan", revision="r1", state="open"),
                "install": dict(source="ci", revision="r3", state="answered", answer=KEEP)}
    sources = {v["value"]["source"]: "v1" for v in opened["originals"]}

    def action(key, todo, required, challenge, source):
        return dict(do=todo, fallback=FALLBACK, reopen="When the supporting run changes.",
                    alternative="Repeat the old check if its setup changes.",
                    because="This scope has separate evidence.", tracker=trackers[key],
                    required=[receipt(i) for i in required], challenge=receipt(challenge),
                    independent="A different run tests this claim.", watch=[dict(route="source", value=source)])

    actions = dict(shared=dict(action("shared", WORK, [1, 520], 2, "purpose"), covers=["shared-upkeep"]),
                   install=action("install", KEEP, [3], 4, "install"))
    actions["shared"]["watch"].append(dict(route="amendments"))
    handoff = dict(by="planner", actions=actions, sources=sources, save=dict(source="plan/grounds", revision="v1"),
                   answer="\n".join([WORK, FALLBACK, KEEP, *dict.fromkeys(a["clause"] for a in assessed.values())]),
                   lesson=dict(question="Does exact lookup include the source inside the note?",
                               because="An enclosing locator missed.", exception="A checked nested route."))
    held = step(offer=handoff)
    assert set(held["issues"]) == {"shared"} and "Missing from answer" in str(held["issues"])
    assert KEEP in held["owner"] and FALLBACK in held["owner"] and WORK not in held["owner"]
    handoff["answer"] += "\n" + LIMIT
    for label, current in (("Unchecked", sources), ("Unavailable", dict(sources, **{"example/review": None})),
                           ("Changed", dict(sources, **{"example/review": "r2"}))):
        held = step(offer=dict(handoff, sources=current))
        assert set(held["issues"]) == {"shared"} and label + " work source" in str(held["issues"])
        assert KEEP in held["owner"] and WORK not in held["owner"]
    sources["example/review"] = "r1"
    sent = step(offer=handoff)
    assert not sent["hold"], sent["issues"]
    assert sent["owner"].startswith(WORK) and sent["coverage"]["used"] is None
    assert FALLBACK not in sent["owner"].splitlines()
    assert all("Only if " + name + " is on hold — " + FALLBACK in sent["owner"] for name in actions)
    before = journal
    run("note", "Separate maintenance.", "--source", "elsewhere", "--revision", "1")
    waiting = step(offer=dict(handoff, warning="Check first."))
    assert waiting["hold"] and waiting["owner"].startswith("Check first.")
    assert FALLBACK in waiting["owner"] and "Unverified" in waiting["owner"] and WORK not in waiting["owner"]
    assert "draft" not in waiting and "handoff" not in waiting
    assert set(waiting["issues"]) == set(actions) and waiting["at"] == pin != waiting["later"]
    assert journal["trace"][:-1] == before["trace"]
    renewed = step(**waiting["resume"])
    assert renewed["before"] == pin and renewed["at"] == waiting["later"]
    assert not renewed["reopen"] and not renewed["changed_work"]
    assert {"route": "all"} in renewed["changed_routes"]
    assert journal["trace"][:len(before["trace"])] == before["trace"]
    sent = step(offer=handoff)
    assert not sent["hold"]
    preview = call(sent["draft"])
    saved = call(preview["submit"])
    assert saved["delivery"] == "received"
    request = dict(op="revisit-account", history=True, receipt=saved["receipt"], sources=sources,
                   trackers=trackers, shown=sent["owner"])
    fresh = call(request, second)
    assert not fresh["hold"] and fresh["changes"]["install"]["answered"], fresh["changes"]
    assert fresh["reported"]["lesson"] == handoff["lesson"]
    assert fresh["reported"]["owner"] == sent["owner"] and FALLBACK not in fresh["owner"].splitlines()
    note = fresh["contribution"]
    assert note["receipt"] == saved["receipt"] and note["source"] == "plan/grounds" and note["actor"]
    for label, current in (("Unchecked", {k: v for k, v in sources.items() if k != "example/review"}),
                           ("Unavailable", dict(sources, **{"example/review": None})),
                           ("Changed", dict(sources, **{"example/review": "r2"}))):
        result = call(dict(request, sources=current), second)
        assert result["at"] == fresh["at"] and result["reopen"] == ["shared"]
        assert label + " work source" in str(result["changes"]["shared"])
    changed = call(dict(request, sources=dict(sources, purpose="v2")), second)
    assert changed["at"] == fresh["at"] and changed["reopen"] == ["shared"]
    assert call(dict(request, shown=sent["owner"] + " More."), second)["hold"]
    previous, = compare["stream"]["reports"]["copy"]["reports"]
    action = dict(kind="assess", proposal=work["proposal"], check="copy", replaces=previous,
                  state="contradicted", next="Repeat the example.")
    entry = dict(by="example reviewer", reason="New check failed.", action=action)
    path = home / "assessment.json"
    path.write_bytes(encode(dict(basis=host.head()["pin"], source="example/check", revision="r2", entry=entry)))
    run("workstream", "--record", path, "--request", str(uuid4()))
    revised = call(request, second)
    assert revised["reopen"] == ["shared"] and "Recheck work" in str(revised["changes"]["shared"])
    # Reopening a past investigation must evaluate its own cutoff, even after a
    # new assessment and a later history read on the successor’s private view.
    for at in (revised["at"], pin):
        again = call(dict(op="account", question="Check the work.", at=at, history=True), second)
        repeated = call(dict(op="account", journal=again["journal"], compare_work=work), second)
        native = call(dict(op="design", at=at, history=True, work=work), second)
        assert repeated["at"] == native["at"] == at
        assert repeated["work"] == native["work"]
        assert (repeated["work"] == compare) == (at == pin)
    work_change = step(refresh=True)
    assert "shared-upkeep" in work_change["changed_work"]
    held = step(offer=handoff)
    assert set(held["issues"]) == {"shared"} and KEEP in held["owner"] and WORK not in held["owner"]
    amended = host.dispatch(upkeep.finding(dict(kind="observation", subjects=["renamed"], source="new/name",
                                               revision="v2", previous=receipt(520), passage="Check scope.")))
    assert amended["delivery"] == "received"
    assert step(offer=handoff)["hold"]
    review = step(refresh=True)
    assert review["reopen"] == [receipt(520)] == review["coverage"]["unassessed"]
    assert {"route": "amendments"} in review["changed_routes"]
    assert amended["receipt"] in review["coverage"]["unopened_links"]
    # The direct link and watch require a shared recheck. Neither proves
    # whether the correction affects the separate installation decision.
    waiting = step(offer=handoff)
    pending = call(request, second)
    assert pending["reopen"] == ["shared"] and not pending["unchanged"]
    for reply in (waiting, pending):
        assert reply["pending_scope"] == ["install"]
        assert KEEP not in reply["owner"] and WORK not in reply["owner"]
    broad = call(dict(op="account", question="What has changed?", history=True), second)
    for route in (dict(route="amendments"), dict(route="reverse", value=receipt(520))):
        got = call(dict(op="account", journal=broad["journal"], read=route), second)
        assert got["items"][0]["receipt"] == amended["receipt"]
    extra = len(costs)
    rid = amended["receipt"]
    opened = call(dict(op="account", journal=broad["journal"], read=dict(route="open", receipts=[rid])), second)
    original, = opened["originals"]
    assert opened["at"] == review["at"] == pending["at"]
    assert original["receipt"] == rid and original["value"]["previous"] == receipt(520)
    assert original["value"]["passage"] == "Check scope."
    scope = dict(by="reviewer", at=opened["at"], on=["shared"],
                 because="The shared purpose changed. Installation has its own job and archive evidence.")
    checked = dict(sources=dict(sources, **{"new/name": "v2"}), amendments={rid: scope})
    held = step(offer=dict(handoff, **checked))
    assert set(held["issues"]) == {"shared"} and KEEP in held["owner"]
    moved = call(dict(request, **checked), second)
    assert moved["reopen"] == ["shared"] and moved["unchanged"] == ["install"]
    assert moved["reported"]["owner"] == sent["owner"] and "opening" not in moved
    assert "Hold (shared). " + FALLBACK in moved["owner"] and WORK not in moved["owner"]
    assert "Only if install is on hold — " + FALLBACK in moved["owner"] and KEEP in moved["owner"]
    assert moved["changes"]["shared"]["matches"][0]["added"] == [amended["receipt"]]
    extra_calls = costs[extra:]
    print("Scope check included in the totals", host.base[2], len(extra_calls), "participant requests",
          sum(c["native"]["calls"] for c in extra_calls), "native calls",
          sum(c["response_bytes"]+c["request_bytes"] for c in extra_calls), "participant bytes", flush=True)
    # Native amendments can apply to disjoint passages on one receipt.
    target = run("note", "Keep fast. Keep slow. Keep audit.", "--source", "disjoint", "--revision", "1")["receipt"]
    parts = {}
    for fragment in ("Keep fast.", "Keep slow."):
        key = run("note", "Withdraw this.", "--withdraws", target, "--part", fragment,
                  "--source", "changed", "--revision", "2")["receipt"]
        parts[key] = fragment
    page = call(dict(op="look", clue="disjoint", question="Check the scope."))
    tagged = {m["receipt"]: m["preview"] for m in page["matches"]}
    assert len(tagged[target]["replies"]) == 2 and all(r["partial"] for r in tagged[target]["replies"])
    for rid, fragment in parts.items():
        assert tagged[rid]["limits"]["part"] == [fragment]
    trial = call(dict(op="account", question="Check the scope."))
    opened = call(dict(op="account", journal=trial["journal"], read=dict(route="open", receipts=[target, *parts])))
    first, *replies = opened["originals"]
    remainder = first["finding"]["note"]
    for original in replies:
        fragment = parts[original["receipt"]]
        assert original["conditions"] == [fragment] and original["finding"]["part"] == fragment
        remainder = remainder.replace(fragment, "")
    assert remainder.strip() == "Keep audit."
    print("Conditional draft, separate grant, changed source at same pin, amendment and protected neighbor",
          host.base[2], len(costs), "participant requests", sum(c["native"]["calls"] for c in costs), "native calls",
          sum(c["response_bytes"]+c["request_bytes"] for c in costs), "participant bytes",
          sum(c["elapsed_ms"] for c in costs), "participant ms", flush=True)
    local = Counter()
    for c in costs:
        local.update(c.get("history", {}))
    print("Local history work of those requests", host.base[2], sum("history" in c for c in costs),
          "answers with history work", dict(local), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--clean", action="store_true",
                        help="Force clean reconstruction in every single-request call, for a paired check.")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp, (disposable_server() if args.postgres else nullcontext()) as server:
        root = Path(tmp)
        env = dict(SIMPLEX_HOME=str(root / "home"), COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
        with patch.dict(os.environ, env), \
                (patch.object(participate_case, "launch", clean) if args.clean else nullcontext()):
            exercise(root, args.client.resolve(strict=True), server, args.clean)
