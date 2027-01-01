"""A public, scripted planning decision. Fresh disposable projects only."""
import argparse
from contextlib import nullcontext
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from design_scan_case import receipt
from participate_case import basis, client, configure, disposable_server, encode, fill, invoke, update, upkeep


QUESTION = "Which manifest checks should stay?"
PURPOSE = "Give each team a usable manifest before its pickup closes."
PURGE = "Staging copy removed at 08:00."
TIMES = "Pickup runs from 08:10 to 08:20 in East and 08:30 to 08:40 in West."
LIMIT = "A schedule alone cannot establish which copy was available."
RESTORE = "Both restored manifests opened."
INSTALL = "Keep installation coverage."
EARLY = "Verify East pickup before relying on restoration."
LATE = "Verify West pickup before relying on restoration."
SPARED = "Skip the extra East pickup check for this shift."
ONLY = "East independently opened a separate copy at 08:15."
FALLBACK = "Keep the delivery check and the existing copy."
LESSON = dict(question="Was a usable copy still available at pickup?",
              because="Restoration can pass before staging expires.",
              exception="A separate timely copy verified for this use.")
ORIGIN = dict(issuer="fixture", project="manifest", run="7", attempt="1")


def check_owner(reply, held):
    """The same words can be active for one team and conditional for its neighbor."""
    lines = reply["owner"].splitlines()
    for name, fallback in (("east", FALLBACK), ("west", FALLBACK), ("install", "Hold installation.")):
        assert fallback not in lines
        assert ("Hold (" + name + "). " + fallback in lines) == (name in held)
        assert ("Only if " + name + " is on hold — " + fallback in lines) == (name not in held)
    assert (INSTALL in lines) == ("install" not in held)
    if "west" not in held:
        assert LATE in lines and LIMIT in lines


def report(n):
    if n in (1, 2, 3):
        idea, passage = [("delivery", PURPOSE), ("accessible", "Support a screen reader."),
                         ("rollout", "Offer rollout to the next site.")][n-1]
        return upkeep.finding(dict(kind="observation", subjects=["design/1", "idea:" + idea],
                                   source="charter/" + idea, revision="v1", passage=passage))
    if n in (4, 5):
        return upkeep.finding(dict(kind="observation", subjects=["restore"], source="run/" + str(n),
                                   execution=ORIGIN, revision="v1", passage=RESTORE))
    if n == 6:
        return basis.plain("Install from the archive.", "installation", "v1")
    if n == 7:
        return basis.plain("Archive install passed.", "job", "v1")
    if n == 514:
        return basis.plain("Pickup log. " + PURGE, "custodian", "v1")
    if n == 515:
        return upkeep.finding(dict(kind="observation", subjects=["shift"], source="dispatch",
                                   revision="v1", passage=TIMES, conditions=[LIMIT]))
    return basis.plain("Unrelated build.", "builder", "v1")


def queue(host, run):
    path = host.journal / "checks.json"

    def record(**action):
        entry = dict(by="example", reason="Check both restores", action=action)
        path.write_bytes(encode(dict(basis=host.head()["pin"], source="plan", revision="v1", entry=entry)))
        return run("workstream", "--record", path, "--request", str(uuid4()))

    checks = [dict(id=k, consumer=k, outcome="Manifest restored.", verify="Open the restore.") for k in ("east", "west")]
    item = record(kind="proposal", intent="Check manifest restoration.", checks=checks)
    for check in checks:
        record(kind="assess", proposal=item["event"], check=check["id"], state="observed", next="Keep restore.")
    common = dict(by="reader", source="assessment", revision="v1")
    return dict(proposal=item["event"], receipt=item["receipt"], links=dict(delivery=["east", "west"]),
                reports=[dict(common, idea="delivery", state="planned", reason="Check for timely pickup."),
                         dict(common, idea="rollout", state="deferred", reason="No second site.",
                              revisit="Before adding a site.")])


def narrow(program, host, pin):
    def offline(**args):
        p = subprocess.run([sys.executable, "-I", program, "planning"], check=True, capture_output=True,
                           input=encode(dict(question=QUESTION, **args)), timeout=30)
        return basis.strict(p.stdout)

    words = offline()["discover"]["choice"]
    page = host.native("discover", words, "--at", pin)
    leads = offline(page=page, at=pin)["leads"]
    assert 1 in {i["event"] for i in leads} and 514 not in {i["event"] for i in leads}
    # The specialist chooses a word from the original purpose. Only the
    # approved host invokes the client, separately from the offline helper.
    purpose = next(i for i in page["items"] if i["event"] == 1)
    original = host.native("context", "--receipt", purpose["receipt"], "--explain", "--at", pin)["notes"][0]["arrival"]
    assert upkeep.decode(original)["passage"] == PURPOSE
    page = host.native("discover", "pickup", "--at", pin)
    assert {514, 515} <= {i["event"] for i in offline(page=page, at=pin)["leads"]}


def exercise(root, exe, server, reference):
    home = root / "home"
    _, run, select = client(home, exe, server, "postgres")
    run("migrate")
    project = run("project", "create", "manifest")["id"]
    dest = run("--project", project, "destination")["destination"]
    select(project)
    host = basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="example")
    fill(home / "simplex.sqlite", server and server[0], project, 0, 515, finding=report)
    work = queue(host, run)
    pin = host.head()["pin"]
    primary = root / "candidate.pyz"
    basis.pack(primary)
    narrow(primary, host, pin)
    programs = [primary]
    if reference:
        programs.append(reference.absolute())
    profiles, costs, journals = {}, {p: [] for p in programs}, {}

    def reader(program, role):
        key = program, role
        if key not in profiles:
            grant = ("trial-" if program == primary else "reference-") + role
            directory = root / (grant + "-view")
            directory.mkdir(mode=0o700)
            host.view = dict(directory=str(directory), actor=host.head()["actor"], project=project,
                             destination=dest, audience="team", generation="original", grant=grant, focus={})
            profile = configure(root / grant, program, host, grant=grant, writes=role == "writer")
            entry = dict(amendments=[dict(source="amendments", revision="v1")])
            update(profile, "profile", dict(basis.strict(profile.read_bytes()), entry=entry))
            profiles[key] = profile
        return profiles[key]

    def call(command, role="planner"):
        # Each archive has independent private grant, history and journal.
        results = []
        for program in programs:
            req = command
            if req.get("journal") is True:
                req = dict(req, journal=journals[program, role])
            while True:
                reply = invoke(program, reader(program, role), req, flag="--measure")
                data = reply["result"]
                costs[program].append(reply["work"])
                if not (data.get("progress") or {}).get("remaining"):
                    break
                assert data["hold"] and "journal" not in data
                req = data["next"]
            if "journal" in data:
                journal = journals[program, role] = data.pop("journal")
                data["steps"] = [{k: v for k, v in step.items() if k != "at_time"} for step in journal["trace"]]
            results.append(data)
        assert all(r == results[0] for r in results), command["op"]
        return results[0]

    def step(role="planner", **args):
        return call(dict(op="account", journal=True, **args), role)

    def plan(role):
        entry = call(dict(op="consult", question=QUESTION, affected="East and West", scope="Morning shift",
                          facts=[RESTORE], beliefs=["No later copy exists."], timing="Before 08:00"), role)
        intent = call(entry["account"], role)
        assert {1, 2, 3} <= {i["event"] for i in intent["items"]}
        assert not step(role, read=dict(route="amendments"))["gaps"]
        leads = {}
        page = dict(entry["after_purposes"], limit=3)
        while page:
            result = step(role, read=page)
            assert not result["gaps"]
            assert "exists" not in str(result["searched"]["choice"])
            leads.update({i["event"]: i for i in result["items"]})
            page = result["next"]
        assert "word:pickup" in leads[514]["why"]["from_purposes"]
        assert leads[515]["preview"]["limits"]["conditions"] == [LIMIT]
        return leads

    leads = plan("planner")
    assert {1, 4, 5, 514, 515} <= leads.keys()
    assessed = step(compare_work=work)
    assert assessed["work"]["unmapped"] == ["accessible"]
    assert all(not v["unproven"] for v in assessed["work"]["stream"]["consumers"].values())
    assert assessed["adequacy"]["reported_deferred"] == ["rollout"]
    assert assessed["adequacy"]["planned_only"][0]["idea"] == "delivery"
    assert step(compare_work=work)["work"] == assessed["work"]
    step(weigh=dict(remaining=10, required=2, delivery=1, now=FALLBACK, choose="inspect",
                    alternatives=dict(inspect=dict(time=2, tradeoff="Check whether pickup can succeed.")),
                    because="Availability is unresolved.", reverse="Separate copy received."))
    ids = [leads[n]["receipt"] for n in (1, 4, 5, 514, 515)] + [receipt(6), receipt(7)]
    opened = step(read=dict(route="open", receipts=ids))
    originals = {i["event"]: i for i in opened["originals"]}
    for n, item in originals.items():
        assert item["finding"] == report(n)
    assert originals[515]["conditions"] == [LIMIT]
    sources = {i["value"]["source"]: "v1" for i in opened["originals"]}
    sources["assessment"] = "v1"
    readings = {i["receipt"]: dict(state="support", checked="original", by="specialist",
                                because="Inspected the fixture.", clause=i["value"]["passage"])
                for i in opened["originals"]}
    readings[receipt(515)]["parts"] = [dict(clause=LIMIT)]
    step(assess=readings)
    trackers = {k: dict(source="tracker/" + k, revision="v1", state="open") for k in ("east", "west", "install")}

    def action(k, todo, required, challenge, source):
        return dict(do=todo, fallback=FALLBACK if k != "install" else "Hold installation.",
                    reopen="Recheck after a change to this source.",
                    alternative="Retain the previous route for this shift.", because="Use only the checked scope.",
                    required=required, challenge=challenge, independent="Different sources.", tracker=trackers[k],
                    watch=[dict(route="source", value=source)])

    def delivery(k, todo):
        return dict(action(k, todo, [receipt(n) for n in (1, 514, 515, 5)], receipt(4), "custodian"),
                    covers=["delivery"])

    actions = dict(east=delivery("east", EARLY), west=delivery("west", LATE),
                   install=action("install", INSTALL, [receipt(6)], receipt(7), "installation"))
    first = actions["east"]["opening"] = dict(direction="now", purpose=PURPOSE, limit=LIMIT,
        evidence=receipt(515), proceed="Continue installation.", without="Without a decision the early slot expires.",
        keep="The restore still tests readability.", check="Ask for the pickup receipt.")

    def offer(**kwargs):
        lines = [line for a in actions.values() for line in (a["do"], a["fallback"])]
        lines.extend(a["clause"] for a in readings.values())
        return dict(by="specialist", sources=sources, actions=actions, lesson=LESSON,
                    answer="\n".join(dict.fromkeys(lines + [LIMIT])), **kwargs)

    duplicate = step(offer=offer())
    check_owner(duplicate, {"east", "west"})
    assert set(duplicate["issues"]) == {"east", "west"} and "shares a reported origin" in str(duplicate["issues"])
    # Keep the repeated report visible without counting it as an independent alternative.
    for k in ("east", "west"):
        actions[k]["required"].remove(receipt(5))
    readings[receipt(5)].update(state="exclude", basis=[receipt(4)], on=["east", "west"],
                                because="Duplicate run.")
    step(assess={receipt(5): readings[receipt(5)]})
    initial = step(offer=offer())
    assert not initial["hold"], initial["issues"]
    check_owner(initial, set())
    assert initial["opening"].startswith(EARLY) and "Direction needed now." in initial["opening"]
    assert "[event 515]" in initial["opening"] and LIMIT in initial["opening"]
    ok = host.dispatch(upkeep.finding(dict(kind="observation", subjects=["east"], source="locker",
                                          revision="v2", passage=ONLY)))
    assert ok["delivery"] == "received"
    waiting = step(offer=offer(warning="Protect the early slot."))
    assert waiting["owner"].startswith("Protect the early slot.") and EARLY not in waiting["owner"]
    assert not step(**waiting["resume"])["reopen"]
    revised = step(read=dict(route="planning"))
    live = next(i for i in revised["items"] if i["event"] == ok["event"])
    item, = step(read=live["read"])["originals"]
    assert item["value"]["passage"] == ONLY
    copy = item["receipt"]
    readings[copy] = dict(by="specialist", state="support", checked="original", clause=ONLY,
                          because="Different delivery record.")
    step(assess={copy: readings[copy]})
    sources["locker"] = "v2"
    actions["east"]["required"].append(copy)
    actions["east"]["watch"].append(dict(route="reverse", value=copy))
    actions["east"]["do"] = SPARED
    first.update(direction="before", evidence=copy, limit=ONLY, without="Without direction keep West verification.",
                 check="Confirm the same shift.")
    ready = step(offer=offer(save=dict(source="prior/shift", revision="v1")))
    assert not ready["hold"], ready["issues"]
    check_owner(ready, set())
    assert all(line in ready["owner"] for line in (SPARED, LATE, INSTALL))
    assert "draft" in ready
    changed_install = dict(sources, installation="v2")
    guarded = step(offer=dict(offer(warning="Check versions first."), sources=changed_install))
    assert set(guarded["issues"]) == {"install"}
    check_owner(guarded, {"install"})
    assert guarded["opening"].startswith("Check versions first.")
    assert "Hold installation." in guarded["owner"] and "Continue installation." not in guarded["owner"]
    assert all(line in guarded["owner"] for line in (SPARED, LATE, LIMIT))
    assert "Continue installation." in ready["opening"]
    # Save once. Both readers use the exact same contributed receipt and independently discover it.
    writer = reader(primary, "writer")
    assert invoke(primary, writer, ready["draft"], error=True)["hold"]
    host.native("rebuild-catalog")
    draft = invoke(primary, writer, ready["draft"])
    saved = invoke(primary, writer, draft["submit"])
    assert saved["delivery"] == "received"
    found = plan("successor")
    lesson = next(i for i in found.values() if i.get("reported_lesson") == LESSON)
    assert lesson["event"] == saved["event"]
    prior, = step("successor", read=lesson["read"])["originals"]
    assert prior["finding"]["note"] == ready["draft"]["words"]
    reported = step("successor", read=lesson["reported_inputs"]["read"])
    grounded = {i["event"]: i["finding"] for i in reported["originals"]}
    assert all(grounded[n] == report(n) for n in originals)
    assert ok["event"] in grounded
    req = dict(op="revisit-account", receipt=prior["receipt"], history=True, sources=sources,
               trackers=trackers, shown=ready["owner"])

    def revisit(**updates):
        return call(dict(req, **updates), "successor")

    same = revisit()
    assert not same["hold"] and same["reported"]["lesson"] == LESSON
    check_owner(same, set())
    assert same["reported"]["owner"] == ready["owner"]
    for args in (dict(sources=changed_install),
                 dict(sources=changed_install, handoff=guarded["handoff"], shown=guarded["owner"])):
        if "handoff" in args:
            result = call(dict({k: v for k, v in req.items() if k != "receipt"}, **args), "successor")
        else:
            result = revisit(**args)
        assert result["reopen"] == ["install"]
        check_owner(result, {"install"})
        assert all(line in result["owner"] for line in (SPARED, LATE, LIMIT, "Hold installation."))
        assert "Continue installation." not in result["owner"] and INSTALL not in result["owner"]
        assert result["owner"].startswith(result["opening"])
    for label, values in (("Changed", dict(sources, locker="v3")), ("Unavailable", dict(sources, locker=None)),
                          ("Unchecked", {k: v for k, v in sources.items() if k != "locker"})):
        result = revisit(sources=values)
        assert result["at"] == same["at"] and result["reopen"] == ["east"] and label in str(result["changes"]["east"])
    assert revisit(trackers=dict(trackers, east=dict(trackers["east"], state="unavailable")))["reopen"] == ["east"]
    run("note", "Other business.", "--source", "maintenance", "--revision", "v1")
    assert step(offer=offer())["hold"] and not step(refresh=True)["reopen"]
    assert not step(offer=offer())["hold"]
    disputed = host.dispatch(upkeep.finding(dict(kind="objection", subjects=["audit"], refs=[copy],
        source="auditor", revision="v3", passage="Different day.", proposition="Receipt does not cover this shift.",
        scope="East only.", check="Inspect the date.")))
    changed = revisit()
    assert changed["reopen"] == ["east"] and changed["unchanged"] == ["install", "west"]
    check_owner(changed, {"east"})
    assert changed["reported"]["owner"] == ready["owner"]
    assert changed["changes"]["east"]["matches"][0]["added"] == [disputed["receipt"]]
    assert step(refresh=True)["reopen"] == [copy]
    held = step(offer=offer())
    assert set(held["issues"]) == {"east"} and SPARED not in held["owner"]
    check_owner(held, {"east"})
    assert INSTALL in held["owner"] and LATE in held["owner"] and FALLBACK in held["owner"]
    before = call(dict(op="account", question=QUESTION, history=True, at=pin), "successor")
    assert before["at"] == pin and before["later"] != pin
    assert not step("successor", read=dict(route="source", value="locker"))["items"]
    assert step("successor", compare_work=work)["work"] == assessed["work"]
    for program, runs in costs.items():
        history = [c["history"] for c in runs if "history" in c]
        print(host.base[2], program.stem, len(runs), "requests", sum(c["native"]["calls"] for c in runs), "native",
              sum(c["request_bytes"] + c["response_bytes"] for c in runs), "participant bytes",
              sum(c["elapsed_ms"] for c in runs), "participant ms", len(history), "history reports",
              sum(h["decoded"] for h in history), "reported event decodes", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--reference", type=Path, help="trusted archive of this case with clean reconstruction")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp, (disposable_server() if args.postgres else nullcontext()) as server:
        root = Path(tmp)
        env = dict(SIMPLEX_HOME=str(root / "home"), COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
        with patch.dict(os.environ, env):
            exercise(root, args.client.resolve(strict=True), server, args.reference)
