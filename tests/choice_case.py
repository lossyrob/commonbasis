"""Scoped owner decisions on disposable projects. All sources and times are fictional."""
import argparse
from contextlib import nullcontext
from copy import deepcopy
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from participate_case import basis, client, configure, disposable_server, invoke, update, upkeep


NOW = "2027-01-08T13:00:00Z"
DUE = "2027-01-08T15:00:00Z"
START = "2027-01-08T13:30:00Z"
LATER = "2027-01-08T13:40:00Z"
CHECKED_START = "2027-01-08T13:50:00Z"
RUN = dict(project="map", issuer="test", run="8", attempt="1")
BUDGET = dict(remaining=120, delivery=10, required=20, now="Protect the available option.", choose="verify",
              alternatives=dict(verify=dict(time=20, tradeoff="The archive identity can change the request.")),
              because="Check the original while there is time.", reverse="Timely independent proof.")


def request(mode, role, use, receipt, loss):
    scope = dict(mode=mode, role=role, use=use, evidence=[receipt])
    if mode != "secured":
        scope.update(deadline=DUE, verify=20, delivery=10, reserve=60, loss=loss)
    return scope


def action(todo, fallback, required, challenge, tracker, request=None, **extra):
    result = dict(do=todo, fallback=fallback, required=required, challenge=challenge, tracker=tracker,
                  alternative="Defer if the checked condition fails.", because="Read the named originals.",
                  independent="Separate records verified for this use.", reopen="A change of task or evidence.",
                  watch=[dict(route="receipt", value=required[0])], **extra)
    if request:
        result["request"] = request
    return result


def tracker(name, **scope):
    return dict(dict(source="tracker/" + name, revision="r1", state="open"), **scope)


def context(task, actions, now=NOW):
    return dict(task=task, now=now, authority={n: a["request"]["role"] for n, a in actions.items() if "request" in a})


def proposal(task, actions, readings, versions, **more):
    lines = [line for a in actions.values() for line in (a["do"], a["fallback"])]
    lines.extend(a["clause"] for a in readings.values())
    return dict(by="reader", choice=context(task, actions), sources=versions, answer="\n".join(dict.fromkeys(lines)),
                actions=actions, **more)


def recheck(offer, ready, **changes):
    trackers = {n: a["tracker"] for n, a in offer["actions"].items()}
    return dict(dict(op="revisit-account", handoff=ready["handoff"], shown=ready["owner"], history=True,
                     sources=offer["sources"], trackers=trackers, choice=offer["choice"]), **changes)


class Journey:
    def __init__(self, root, exe, server, reference, legacy):
        home = root / "home"
        _, run, select = client(home, exe, server, "postgres")
        run("migrate")
        project = run("project", "create", root.name)["id"]
        destination = run("--project", project, "destination")["destination"]
        select(project)
        self.host = basis.Host(exe, "case" if server else "local", project, destination, reporter="test", journal=home)
        self.program = root / "candidate.pyz"
        basis.pack(self.program)
        self.legacy = legacy.absolute() if legacy else None
        self.programs = [self.program] + ([reference.absolute()] if reference else [])
        self.profiles, self.journals, self.costs = {}, {}, {}
        self.sources, self.ids = {}, {}

    def add(self, source, passage, **values):
        evidence = upkeep.finding(dict(kind="observation", source=source, revision="r1", passage=passage,
                                       subjects=["design/1"], **values))
        result = self.host.dispatch(evidence)
        assert result["delivery"] == "received"
        self.sources[source] = "r1"
        self.ids[source] = result["receipt"]
        return result["receipt"]

    def profile(self, pack, role):
        key = pack, role
        if key not in self.profiles:
            grant = ("old" if pack == self.legacy else "trial" if pack == self.program else "clean") + "-" + role
            root = self.host.journal.parent / grant
            directory = root / "view"
            directory.mkdir(mode=0o700, parents=True)
            head = self.host.head()
            self.host.view = dict(directory=str(directory), actor=head["actor"], project=self.host.project,
                                  destination=self.host.destination, audience="team", generation="original",
                                  grant=grant, focus={})
            profile = configure(root, pack, self.host, grant=grant, writes=role == "writer")
            entry = dict(amendments=[dict(source="notices", revision="r1")])
            update(profile, "profile", dict(basis.strict(profile.read_bytes()), entry=entry))
            self.profiles[key] = profile
        return self.profiles[key]

    def call(self, command, role="reader", *, legacy=False):
        replies = []
        for pack in [self.legacy] if legacy else self.programs:
            req = command
            if req.get("journal") is True:
                req = dict(req, journal=self.journals[pack, role])
            reply = invoke(pack, self.profile(pack, role), req, flag="--measure")
            self.costs.setdefault(pack, []).append(reply["work"])
            data = reply["result"]
            assert not (data.get("progress") or {}).get("remaining")
            if "journal" in data:
                journal = self.journals[pack, role] = data.pop("journal")
                data["trace"] = [{k: v for k, v in row.items() if k != "at_time"} for row in journal["trace"]]
            replies.append(data)
        assert all(data == replies[0] for data in replies), command["op"]
        return replies[0]

    def step(self, **steps):
        return self.call(dict(op="account", journal=True, **steps))

    def save(self, sent):
        self.host.native("rebuild-catalog")
        writer = self.profile(self.program, "writer")
        preview = invoke(self.program, writer, sent["draft"])
        saved = invoke(self.program, writer, preview["submit"])
        assert saved["delivery"] == "received"
        return saved["receipt"]

    def inspect(self, task, names, *, fresh=None, legacy=False, verified=False):
        def step(**values):
            return self.call(dict(op="account", journal=True, **values), legacy=legacy)

        self.call(fresh or dict(op="account", question=task, history=True), legacy=legacy)
        assert not step(read=dict(route="amendments"))["gaps"]
        budget = dict(BUDGET, required=0, choose="stop", because="The exact archive check is complete.")
        step(weigh=budget if verified else BUDGET)
        originals = step(read=dict(route="open", receipts=[self.ids[k] for k in names]))["originals"]
        readings = {item["receipt"]: dict(by="reader", state="support", checked="original",
                                         clause=item["value"]["passage"], because="Inspected the original.")
                    for item in originals}
        step(assess=readings)
        return readings

    def show(self, n, reply):
        if self.episode == n:
            print(reply[self.view], flush=True)
            raise SystemExit(0)

    episode = None
    view = None

    def report(self):
        for program, runs in self.costs.items():
            label = "legacy" if program == self.legacy else "candidate" if program == self.program else "clean"
            print(self.host.base[2], self.host.journal.parent.name, label, len(runs), "requests",
                  sum(c["native"]["calls"] for c in runs), "native",
                  sum(c["request_bytes"] + c["response_bytes"] for c in runs), "participant bytes",
                  sum(c["elapsed_ms"] for c in runs), "participant ms", flush=True)


def reservation(j):
    task = "Keep tomorrow's pickup option."
    terms = j.add("terms", "Dispatcher decides by 15:00 UTC on 8 January. Without approval the early slot is lost.")
    desk = j.add("desk", "Booking desk can check the morning shift and possible 15:00 UTC cutoff without dispatch.")
    check = j.add("independent", "Another shift has its own slot. Check the date.")
    plan = j.add("plan", "Installation prerequisites were met.")
    log = j.add("pickup", "Check pickup against the independent log.")
    inspect = "Verify the morning pickup against the log."
    extension = "Seek a non-dispatching extension."
    confirm = "Confirm and dispatch the installer."
    installation = "Prepare installer files only."
    role, use = "Dispatcher", "morning pickup"
    readings = j.inspect(task, list(j.ids))
    blocked = dict(j.sources, plan="disputed")
    ticket = request("decide", role, use, terms, "losing the early slot.")
    acts = dict(install=action(installation, "Pause installation.", [plan], check, tracker("install")),
                pickup=action(inspect, "Check with dispatch.", [log], check, tracker("pickup")),
                slot=action(extension, "Verify the booking.", [terms], check, tracker("slot", use=use), ticket),
                desk=action("Check the date without dispatch.", "Verify contact.", [desk], check,
                            tracker("desk", use="booking date"),
                            request("verify", "Booking desk", "booking date", desk, "losing a possible slot.")),
                dispatch=action(confirm, "Call the installer.", [terms], check, tracker("dispatch"),
                                needs=["install", "slot"]))
    spec = proposal(task, acts, readings, j.sources, save=dict(source="pickup/decision", revision="r1"))
    ready = j.step(offer=spec)
    j.show(1, ready)
    assert set(ready["issues"]) == {"dispatch"}
    for response in (ready, j.call(recheck(spec, ready), "next")):
        for field in ("opening", "owner"):
            text = response[field]
            assert text.startswith("Current (slot)") and text.count("Another shift") == 1
            assert installation in text and confirm not in text and "Call the installer." not in text
    for answer in ("Decline.", "Proceed."):
        decision = deepcopy(spec)
        decision["actions"]["slot"]["tracker"].update(state="answered", answer=answer)
        checked = j.step(offer=decision)
        changed = recheck(spec, ready)
        changed["trackers"]["slot"] = dict(decision["actions"]["slot"]["tracker"], revision="r2")
        for response in (checked, j.call(recheck(decision, checked), "next"), j.call(changed, "next")):
            assert "No repeat request" in response["opening"] and confirm not in response["owner"]
            assert set(response.get("issues", response.get("reopen"))) == {"dispatch"}
    held = j.step(offer=dict(spec, sources=blocked))
    j.show(2, held)
    assert set(held["issues"]) == {"install", "dispatch"}
    saved = j.save(ready)
    cmd = recheck(spec, ready, sources=blocked)
    saved_check = dict(cmd, receipt=saved)
    del saved_check["handoff"]
    returned = j.call(saved_check, "next")
    j.show(3, returned)
    for result in (held, j.call(cmd, "next"), returned):
        for field in ("opening", "owner"):
            text = result[field]
            for kept in (inspect, extension, START, DUE, role, ticket["loss"], "Pause installation."):
                assert kept in text
            for unsafe in (confirm, "Call the installer.", installation, "prerequisites were met"):
                assert unsafe not in text
    disputed = j.call(dict(cmd, sources=dict(blocked, terms="disputed")), "next")
    j.show(4, disputed)
    for field in ("opening", "owner"):
        text = disputed[field]
        assert "Booking desk" in text and "Possible cutoff" in text and DUE in text
        assert "must decide" not in text and extension not in text and confirm not in text and inspect in text
    late = j.call(dict(cmd, choice=dict(spec["choice"], now=DUE)), "next")
    j.show(5, late)
    assert "Verify current options" in late["opening"] and "must decide" not in late["owner"]
    assert late["reported"] == ready["handoff"]
    proof = j.add("confirmation", "Dispatcher confirmed the morning slot for 9 January. Nothing further due.")
    covered = j.inspect(task, ["confirmation", "independent", "plan", "pickup"])
    secured = deepcopy(acts)
    del secured["desk"]
    secured["slot"].update(do="Retain the existing booking.", required=[proof],
                           request=request("secured", role, use, proof, None),
                           watch=[dict(route="receipt", value=proof)])
    secured["dispatch"].update(required=[proof], watch=[dict(route="receipt", value=proof)])
    current = proposal(task, secured, covered, j.sources)
    preserved = j.step(offer=current)
    changed = dict(j.sources, plan="disputed")
    latest = j.call(recheck(current, preserved, sources=changed), "next")
    j.show(6, latest)
    for response in (j.step(offer=dict(current, sources=changed)), latest):
        assert set(response.get("issues", response.get("reopen"))) == {"dispatch", "install"}
        for field in ("opening", "owner"):
            text = response[field]
            assert "No reply needed" in text and inspect in text and "Pause installation." in text
            assert DUE not in text and extension not in text and confirm not in text and "must decide" not in text
    if j.legacy:
        # A strong scoped plain line works when prepared. It cannot expire by itself.
        old_readings = j.inspect(task, ["terms", "independent", "plan", "pickup", "desk"], legacy=True)
        earlier = deepcopy(acts)
        del earlier["dispatch"]
        for a in earlier.values():
            a.pop("request", None)
            a["tracker"].pop("use", None)
        earlier["slot"]["do"] = extension + " Dispatcher must decide by " + DUE + " or lose the early slot."
        old_spec = proposal(task, earlier, old_readings, j.sources)
        del old_spec["choice"]
        old = j.call(dict(op="account", journal=True, offer=old_spec), legacy=True)
        args = recheck(dict(old_spec, choice=None), old, sources=blocked)
        del args["choice"]
        before = j.call(args, "next", legacy=True)
        assert earlier["slot"]["do"] in before["owner"]
        compatible = j.call(args, "next")
        assert compatible["reported"] == old["handoff"]
        # Only the private progress counters can depend on which reader
        # populated its view first. Compare every decision field.
        assert {k: v for k, v in compatible.items() if k != "progress"} == {
            k: v for k, v in before.items() if k != "progress"}
        assert j.call(dict(args, choice=spec["choice"]), "next")["hold"]
        for command in (cmd, saved_check):
            ordinary = {k: v for k, v in command.items() if k != "choice"}
            result = invoke(j.legacy, j.profile(j.legacy, "next"), ordinary, error=True)
            assert result["hold"] and "owner" not in result
        assert "items" in j.call(dict(op="account", question=task, history=True), "next", legacy=True)


HOSTED = "Release the hosted map."
OFFLINE = "Release hosted and offline maps."
SERVICE = "Keep the hosted service. It needs no local index."
CREDIT = "Keep attribution checks."
OMITTED = "No local index needed for the hosted service."
UNVERIFIED = ("Keep the download paused. Start by checking this archive's index. "
              "Only a failure calls for a funding decision.")
PAY = ("This archive failed the index check. Keep the download paused. Start by sending the result to the "
       "budget owner. The decision to fund a rebuild or defer is still open.")
PAUSE = "Keep the download paused until fresh advice."
PASS = "Use the verified local index."
PROOF = "The separate check on this archive passed."
RECEIPT = "supplier receives instructions by 15:00 UTC on 8 January."
FAILED = "Current archive failed the index check."
OLD = "The report says the index passed on this week's archive."
CORRECTION = "The run used last week's archive."


def maps(j, *, task_first):
    service = j.add("platform", "Hosted tiles come from the service.")
    credit = j.add("license", "Attribution is required.")
    alternative = j.add("architecture", "A download needs a matching local index.")
    price = j.add("supplier", "Supplier must receive the budget owner's instruction by 15:00 UTC "
                              "on 8 January to retain the rebuild rate.")
    report = j.add("build", OLD, execution=RUN)
    core = dict(hosted=action(SERVICE, "Verify service.", [service], alternative,
                              tracker("hosted", state="answered", answer=OMITTED)),
                credits=action(CREDIT, "Check license.", [credit], service, tracker("credits")))
    reason = dict(route="reason", value=service, question="Which map needs an index?", use=HOSTED,
                  exception="A download uses local tiles.", reopen="Add offline distribution.")
    checks = j.inspect(HOSTED, ["platform", "architecture", "license"])
    checks[service]["because"] = OMITTED
    j.step(assess={service: checks[service]})
    historical = j.step(read=reason)["reason"]
    initial = proposal(HOSTED, core, checks, dict(j.sources), omissions=[reason],
                       save=dict(source="release/hosted", revision="r1"))
    offer = j.step(offer=initial)
    assert not offer["hold"] and offer["handoff"]["omissions"] == [historical]
    saved = j.save(offer)
    cmd = recheck(initial, offer, receipt=saved)
    del cmd["handoff"]

    def previous(task):
        current = j.call(dict(cmd, choice=context(task, core)), "next")
        assert current["reported"] == offer["handoff"] and current["reported"]["owner"] == offer["owner"]
        item, = current["comparison"]["historical"]
        assert item["reported"] == historical and not item["gaps"]
        assert current["comparison"]["changed_task"] == (task != HOSTED)
        if task == HOSTED:
            assert not current["hold"] and SERVICE in current["owner"] and PAY not in current["owner"]
        else:
            assert current["hold"] and "earlier omissions" in current["opening"]
            assert all(not r["matches"] for r in current["changes"].values())
            return current["comparison"]["fresh"]

    def offline(status):
        # Start from current purposes. Decide whether last week's run still
        # applies independently of the hosted tracker's unchanged answer.
        names = ["platform", "license", "architecture", "build"]
        if status in ("uncertain", "failed"):
            names.append("supplier")
        if status in ("passed", "failed"):
            names.append("current")
        readings = j.inspect(OFFLINE, names, fresh=previous(OFFLINE), verified=status in ("passed", "failed"))
        later = j.step(read=dict(route="origin", value=report))["items"]
        if status == "first":
            assert not later
        else:
            change, = later
            actual, = j.step(read=change["read"])["originals"]
            assert actual["value"]["passage"] == CORRECTION
            correction = actual["receipt"]
            readings[report].update(state="conditional", clause="The earlier pass cannot establish current readiness.")
            readings[correction] = dict(by="specialist", state="contrary", checked="original",
                                        clause=CORRECTION, because="Archive differs.")
            j.step(assess={report: readings[report], correction: readings[correction]})
        actions = deepcopy(core)
        evidence = [alternative, report]
        if status != "first":
            evidence.append(correction)
        if status in ("passed", "failed"):
            evidence.append(j.ids["current"])
        if status in ("first", "passed"):
            actions["index"] = action(PASS, "Check the exact archive.", evidence, service, tracker("offline"))
            if status == "passed":
                actions["index"]["opening"] = dict(direction="optional", purpose="Read the map offline.",
                    proceed=PASS, without="No purchase.", keep="Use the existing index.",
                    evidence=j.ids["current"], limit=PROOF)
        else:
            mode = "protect" if status == "uncertain" else "decide"
            use = "funding the offline rebuild"
            loss = "losing the rebuild rate unless the " + RECEIPT
            if mode == "protect":
                loss += " Funding matters only if this archive fails its index check."
            req = request(mode, "Budget owner", use, price, loss)
            if status == "failed":
                req["verify"] = 0  # The exact check is complete. Delivery and a decision remain.
                req["evidence"].append(j.ids["current"])
            actions["index"] = action(UNVERIFIED if mode == "protect" else PAY, PAUSE,
                                      [price, *evidence], service, tracker("offline", use=req["use"]), req)
        actions["index"]["watch"].extend([dict(route="origin", value=report),
                                            dict(route="source", value="current")])
        spec = proposal(OFFLINE, actions, readings, j.sources)
        ready = j.step(offer=spec)
        assert not ready["hold"], ready["issues"]
        result = j.call(recheck(spec, ready), "next")
        j.show({"first": 7, "uncertain": 8, "passed": 9, "failed": 10}[status], result)
        assert not result["hold"] and result["reported"] == ready["handoff"]
        if status in ("uncertain", "failed"):
            for reply in (ready, result):
                assert PAUSE in reply["owner"] and PAUSE not in reply["opening"]
        for text in (ready["opening"], ready["owner"], result["opening"], result["owner"]):
            assert SERVICE in text and CREDIT in text
            assert (UNVERIFIED in text) == (status == "uncertain")
            assert (PAY in text) == (status == "failed")
            assert (PASS in text) == (status in ("passed", "first"))
            assert (START in text) == (status == "uncertain")
            assert (CHECKED_START in text) == (status == "failed")
            assert (DUE in text) == (status in ("uncertain", "failed"))
            assert (RECEIPT in text) == (status in ("uncertain", "failed"))
            assert (PROOF in text) == (status == "passed")
            assert (CORRECTION in text) == (status != "first")
            if status in ("uncertain", "failed"):
                assert ("if this archive fails" in text) == (status == "uncertain")
                assert ("Budget owner must decide" in text) == (status == "failed")
            if status == "uncertain":
                assert "No decision until verified" in text and FAILED not in text
        if status in ("uncertain", "failed"):
            later = dict(spec["choice"], now=LATER)
            timed = j.call(recheck(spec, ready, choice=later), "next")
            j.show(11 if status == "uncertain" else 12, timed)
            offered_later = j.step(offer=dict(spec, choice=later))
            repeated = j.call(recheck(spec, offered_later, choice=later), "next")
            assert repeated["reported"] == offered_later["handoff"]
            for reply in (offered_later, timed, repeated):
                assert reply["hold"] == (status == "uncertain")
                for text in (reply["opening"], reply["owner"]):
                    assert ("Time is short" in text) == (status == "uncertain")
                    assert RECEIPT in text and use in text
                    assert ("if this archive fails" in text) == (status == "uncertain")
                    assert (CHECKED_START in text and PAY in text) == (status == "failed")
                    assert ("Budget owner must decide" in text) == (status == "failed")
                    assert (PAUSE in text) == (status == "failed" and text == reply["owner"])
                    assert DUE in text and SERVICE in text and CREDIT in text
            revised = deepcopy(spec)
            revised["choice"] = later
            revised["actions"]["index"]["request"]["reserve"] = 45
            start = "2027-01-08T13:45:00Z" if status == "uncertain" else "2027-01-08T14:05:00Z"
            shorter = j.step(offer=revised)
            for reply in (shorter, j.call(recheck(revised, shorter), "next")):
                assert not reply["hold"] and start in reply["opening"] and start in reply["owner"]
                assert RECEIPT in reply["opening"] and RECEIPT in reply["owner"]
        return recheck(spec, ready)

    previous(HOSTED)
    if task_first:
        before = offline("first")
    j.add("correction", CORRECTION, execution=RUN)
    previous(HOSTED)
    if task_first:
        reopened = j.call(before, "next")
        assert reopened["reopen"] == ["index"] and reopened["unchanged"] == ["credits", "hosted"]
        assert PASS not in reopened["owner"]
    uncertain = offline("uncertain")
    comparable = uncertain["shown"]
    # Separate endings. A matching pass spares both steps. A failure
    # settles the lookup, leaving the payment decision with the owner.
    j.add("current", PROOF if task_first else FAILED)
    updated = j.call(uncertain, "next")
    assert updated["reopen"] == ["index"] and updated["unchanged"] == ["credits", "hosted"]
    assert UNVERIFIED not in updated["owner"]
    offline("passed" if task_first else "failed")
    # A structured report can quote this exact note without becoming a
    # second saved contribution. Return using the original receipt instead.
    copy = j.add("quotation", offer["draft"]["words"])
    for pack in j.programs:
        refused = invoke(pack, j.profile(pack, "next"), dict(cmd, receipt=copy), error=True)
        assert refused["hold"] and "owner" not in refused
    previous(HOSTED)
    return comparable


def notices(j, *, history):
    """Recover one judged decision both from a saved receipt and from the portable copy."""
    task = "Check which pickups can proceed."
    east = j.add("east", "East pickup is scheduled.")
    west = j.add("west", "West pickup is scheduled.")
    limit = j.add("desk", "Check each desk separately.")
    actions = dict(east=action("Use East.", "Check East.", [east], limit, tracker("east")),
                   west=action("Use West.", "Check West.", [west], limit, tracker("west")))
    j.host.native("rebuild-catalog")
    readings = j.inspect(task, list(j.ids), fresh=dict(op="account", question=task, history=history))
    spec = proposal(task, actions, readings, j.sources)
    ids = []

    def add(finding):
        result = j.host.dispatch(finding)
        assert result["delivery"] == "received"
        ids.append(result["receipt"])

    def inspect():
        at = j.step(refresh=True)["at"]
        read, seen = dict(route="amendments"), set()
        while read:
            page = j.step(read=read)
            seen.update(item["receipt"] for item in page["items"])
            read = page["next"]
        assert not page["gaps"] and seen == set(ids)
        for start in range(0, len(ids), 16):
            j.step(read=dict(route="open", receipts=ids[start:start+16]))
        return {rid: dict(at=at, by="reader", because="Supplies only.", on=[]) for rid in ids}

    add(basis.plain("Paper stock changed.", "notices", "r1"))
    first = inspect()
    issued = dict(spec, sources=dict(j.sources, notices="r1"), amendments=first,
                  save=dict(source="pickup/checked", revision="r1"))
    ready = j.step(offer=issued)
    assert not ready["hold"]
    saved = j.save(ready)
    original = recheck(issued, ready, history=history)
    if history:
        add(upkeep.finding(dict(kind="observation", subjects=["east"], source="notices", revision="r2",
                                passage="Check East pickup again.")))
    for count in ([2] if history else [17, 81]):
        while len(ids) < count:
            add(basis.plain(f"Paper supply {len(ids)}.", "notices", "r1"))
        versions = dict(j.sources, notices="r2" if history else "r1")
        reviews = inspect()
        if history:
            reviews[ids[0]].update(recorded="r1", current="r2")
        missing = sorted(ids)[-1]
        partial = {k: v for k, v in reviews.items() if k != missing}
        waiting = j.call(dict(original, sources=versions, amendments=partial), "next")
        check = waiting["amendment_check"]
        assert check["verified"] == count - 1 and check["open"]["receipts"] == [missing]
        assert waiting["pending_scope"] == ["east", "west"]
        assert j.step(read=check["open"])["originals"][0]["receipt"] == missing
        if history:
            reviews[ids[1]].update(on=["east"], because="Pickup at East only.")
        current = dict(sources=versions, amendments=reviews)
        sent = j.step(offer=dict(spec, **current))
        expected = ["east"] if history else []
        assert sorted(sent["issues"]) == expected
        if not history:
            assert len(sent["amendments"]) == 16 and sent["amendment_check"]["verified"] == count
            assert sent["amendment_check"]["omitted"] == count - 16
        portable = dict(original, **current)
        stored = dict(portable, receipt=saved)
        del stored["handoff"]
        for command in (portable, stored):
            back = j.call(command, "next")
            assert back["reported"] == ready["handoff"] and back["reopen"] == expected
            assert back["unchanged"] == (["west"] if history else ["east", "west"])
            assert back["opening"] == sent["opening"]
        moved = dict(versions, notices="r3")
        later = j.call(dict(stored, sources=moved), "next")
        assert later["pending_scope"] == ["east", "west"]
        if history:
            # The specialist reports checking the desk's updated instruction
            # at r3. Old scopes cannot travel forward as proof of resolution.
            checked = {rid: dict(reviews[rid], recorded=version, current="r3", on=[],
                                 because="The desk withdrew the extra check at r3.")
                       for rid, version in zip(ids, ["r1", "r2"])}
            assert not j.step(offer=dict(spec, sources=moved, amendments=checked))["hold"]
            for command in (portable, stored):
                recovered = j.call(dict(command, sources=moved, amendments=checked), "next")
                assert not recovered["hold"] and recovered["unchanged"] == ["east", "west"]


def unversioned(j):
    """Keep ordinary sentence participation and recheck its scope at two project cutoffs."""
    task = "Can East handle pickup?"
    east = j.add("east", "East pickup is scheduled.")
    desk = j.add("desk", "Check desk availability.")
    actions = dict(east=action("Use East.", "Check East.", [east], desk, tracker("east")))
    paper = j.save(dict(draft=dict(op="preview", words="Paper supply.", source="notices", revision="r1")))
    readings = j.inspect(task, list(j.ids))
    spec = proposal(task, actions, readings, dict(j.sources, notices="r1"))
    first = j.step(read=dict(route="open", receipts=[paper]))
    supply = dict(by="reader", at=first["at"], on=[], because="Paper only.")
    ready = j.step(offer=dict(spec, amendments={paper: supply}, save=dict(source="pickup/east", revision="r1")))
    assert not ready["hold"]
    saved = j.save(ready)
    receipt = j.save(dict(draft=dict(op="preview", words="Check East morning pickups.", source="notices")))
    portable = recheck(spec, ready)
    stored = dict(portable, receipt=saved)
    del stored["handoff"]
    for current in ("r1", "r2"):
        if current == "r2":
            j.save(dict(draft=dict(op="preview", words="The desk published an update.")))
        at = j.step(refresh=True)["at"]
        assert j.step(read=dict(route="amendments"))["total"] == 2
        note, = j.step(read=dict(route="open", receipts=[receipt]))["originals"]
        assert note["value"]["source"] == "notices" and note["value"]["revision"] is None
        if current == "r1":
            blank = dict(by="reader", at=at, on=[], because="Unverified.")
            invalid = [blank, dict(blank, recorded="r1", current="r1")]
        else:
            invalid = [dict(notice, current="r2"), dict(notice, at=at)]
        paper_check = dict(supply, at=at, recorded="r1", current=current)
        versions = dict(j.sources, notices=current)
        for wrong in invalid:
            args = dict(sources=versions, amendments={paper: paper_check, receipt: wrong})
            for response in (j.step(offer=dict(spec, **args)), j.call(dict(stored, **args), "next")):
                assert response["hold"] and response["amendment_check"]["open"]["receipts"] == [receipt]
        affected = ["east"] if current == "r1" else []
        why = ("East morning rule applies." if affected else "The desk withdrew the rule in r2.")
        notice = dict(by="reader", at=at, recorded=None, current=current, on=affected,
                      because="The note has no revision. " + why)
        checked = dict(sources=versions, amendments={paper: paper_check, receipt: notice})
        offered = j.step(offer=dict(spec, **checked))
        assert sorted(offered["issues"]) == affected and not offered.get("pending_scope")
        for command in (portable, stored):
            result = j.call(dict(command, **checked), "next")
            assert result["reported"] == ready["handoff"] and result["opening"] == offered["opening"]
            assert result["reopen"] == affected and result["unchanged"] == ([] if affected else ["east"])
            assert ("Use East." in result["owner"]) == (not affected)


def ordering(j):
    rule = j.add("policy", "Premium orders require the buyer's exception by 15:00 UTC on 8 January "
                           "or the premium order will be missed.")
    check = j.add("audit", "Address validation is free.")
    place = j.add("address", "One spelling is unverified.")
    order = "Order premium labels."
    verify = "Check spelling."
    ruling = "Obtain the premium exception."
    address = "Validate addresses without spending."
    tasks = (order, address, address, order)
    prior = None
    for i, task in enumerate(tasks):
        if i == 2:
            place = j.add("directory", "Spelling confirmed.")
        sources = ["policy", "audit", "directory" if i >= 2 else "address"]
        readings = j.inspect(task, sources)
        actions = dict(spelling=action(verify if i < 2 else "Use the verified spelling.", "Pause on this label.",
                                        [place], check, tracker("address")))
        actions["spelling"]["watch"].append(dict(route="source", value="directory"))
        if task == order:
            req = request("decide", "Buyer", "premium purchase", rule, "missing the premium order.")
            actions["order"] = action(ruling, "Defer ordering.", [rule], check, tracker("order", use=req["use"]), req)
        else:
            actions["validate"] = action(address, "Wait.", [check], rule, tracker("list"))
        spec = proposal(task, actions, readings, j.sources)
        if prior:
            old = j.call(dict(prior, choice=spec["choice"]), "next")
            assert old["comparison"]["changed_task"] == (i != 2)
            if i == 2:
                assert old["reopen"] == ["spelling"] and old["unchanged"] == ["validate"]
                assert verify not in old["owner"] and address in old["owner"]
        sent = j.step(offer=spec)
        prior = recheck(spec, sent)
        for reply in (sent, j.call(prior, "next")):
            assert not reply["hold"]
            assert (ruling in reply["opening"]) == (task == order)
            assert (verify in reply["owner"]) == (i < 2)
            assert (address in reply["owner"]) == (task != order)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--reference", type=Path, help="trusted pack with clean reconstruction forced")
    parser.add_argument("--legacy", type=Path, help="trusted unmodified f7108d60 pack")
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--fixed", action="store_true", help="run the fixed-ground cases separately")
    parser.add_argument("--notices", action="store_true", help="run only the amendment scope and recovery controls")
    parser.add_argument("--view", choices=["opening", "owner"], help="print one current view only")
    parser.add_argument("--episode", type=int, choices=range(1, 13))
    args = parser.parse_args()
    if bool(args.episode) != bool(args.view) or (args.episode and args.fixed):
        parser.error("pair --episode with --view on the complete case")
    with TemporaryDirectory() as temp, (disposable_server() if args.postgres else nullcontext()) as server:
        cases = [("reservation", reservation), ("ordering", ordering)]
        if not args.fixed:
            cases.extend([("task-first", lambda j: maps(j, task_first=True)),
                          ("correction-first", lambda j: maps(j, task_first=False))])
        if args.notices:
            if args.fixed or args.episode:
                parser.error("run --notices separately")
            cases = [("unversioned", unversioned), ("versions", lambda j: notices(j, history=True)),
                     ("growth", lambda j: notices(j, history=False))]
        if args.episode:
            cases = [cases[0 if args.episode < 7 else 3 if args.episode in (10, 12) else 2]]
        displays = []
        for name, exercise in cases:
            root = Path(temp) / name
            root.mkdir()
            env = dict(SIMPLEX_HOME=str(root / "home"), COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")
            if server:
                env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
            with patch.dict(os.environ, env):
                journey = Journey(root, args.client.resolve(strict=True), server, args.reference, args.legacy)
                journey.episode, journey.view = args.episode, args.view
                answer = exercise(journey)
                assert not args.episode
                if answer:
                    displays.append(answer)
                journey.report()

        if displays:
            assert displays[0] == displays[1]
