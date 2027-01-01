"""Public guide and correction controls. Use only fresh disposable SQLite or loopback TLS."""
import argparse
from contextlib import nullcontext
from copy import deepcopy
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from consultation_case import register, settings, setup
from decision_case import clean, settled
from design_scan_case import receipt
import participate_case
from participate_case import (basis, client, configure, disposable_server, encode,
                              fill, invoke, launch, update, upkeep)
import consultation
import decision_sources
from investigate import digest
import projection


QUESTION = "What should we check before launching the map?"
RUN = dict(issuer="fixture", project="map", run="53", attempt="1")
CURRENT = "Verify the archive before relying on the local index."
FALLBACK = "Keep the download on hold."
LATE = "The verifier used last week's bundle."
EARLY = "Index inspection passed."


def source(n):
    return f"source-{n:033d}"


def pointer(n):
    return dict(source=source(n), revision="r"*64)


def finding(n):
    if n == 1:
        return basis.plain("An unrelated check.", source(253), "r"*64)
    if n in (2, 3, 4):
        idea, purpose = {2: ("delivery", "Keep the hosted map available."),
                         3: ("rollout", "Offer an offline download."),
                         4: ("accessibility", "Support a screen reader.")}[n]
        return upkeep.finding(dict(kind="observation", subjects=["design/1", "idea:"+idea],
                                   source="charter/"+idea, revision="1", passage=purpose))
    if n in (5, 6, 7, 520):
        place = {5: source(259), 6: "replica", 7: source(259), 520: source(519)}
        return upkeep.finding(dict(kind="observation", subjects=["fixture"], source=place[n],
                                   execution=dict(RUN, attempt="2") if n == 7 else RUN,
                                   revision="older" if n == 7 else "r"*64,
                                   passage=LATE if n == 520 else EARLY))
    if n == 8:
        return basis.plain("An unlocated report.")
    if n == 519:
        return basis.plain("The index must cover the current archive.", "release-check", "2")
    return basis.plain("Separate record.", "background", "1")


# Fail in the last native catalog call. Earlier empty or positive batches cannot escape.
INTERRUPT = """
import json, runpy, subprocess, sys
call = subprocess.run
def interrupt(args, **kwargs):
    if 'catalog' in args:
        keys = json.loads(kwargs['input']).get('keys', [])
        if 'term:upkeep:source:source-' + str(519).zfill(33) in keys:
            raise OSError('last lookup interrupted')
    return call(args, **kwargs)
subprocess.run = interrupt
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""


def broken(program, profile, flag=None):
    command = launch(program, profile, flag)
    return command[:2] + ["-c", INTERRUPT] + command[2:]


def exercise(root, exe, server):
    home = root / "home"
    _, run, select = client(home, exe, server, "postgres")
    run("migrate")
    project = run("project", "create", "discovery")["id"]
    dest = run("--project", project, "destination")["destination"]
    select(project)
    host = basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="example")
    program = root / "reader.pyz"
    basis.pack(program)
    public = dict(standing=[pointer(i) for i in range(520)])
    entry = dict(standing=public["standing"][:260], amendments=public["standing"][260:])
    entry = deepcopy(entry)
    entry["standing"][0]["source"] = 'entry / café "east"\\region'
    fill(home / "simplex.sqlite", server and server[0], project, 0, 1, finding=finding)

    def profile(name, guide, write=False, history=False):
        if history:
            view = root / (name + "-history")
            view.mkdir(mode=0o700)
            host.view = dict(directory=str(view), actor=host.head()["actor"], project=project,
                             destination=dest, audience="team", generation="original", grant=name, focus={})
        path = configure(root / name, program, host, writes=write, grant=name)
        update(path, "profile", dict(basis.strict(path.read_bytes()), entry=guide))
        host.view = None
        return path

    for group, route, n in (("standing", "purposes", 254), ("standing", "purposes", 255),
                            ("amendments", "amendments", 256), ("amendments", "amendments", 257)):
        guide = {group: [pointer(i) for i in range(n)]}
        path = profile(str(n), guide)
        journal = invoke(program, path, dict(op="account", question=QUESTION))["journal"]
        reply = invoke(program, path, dict(op="account", journal=journal, read=dict(route=route)))
        assert not reply["gaps"] and 1 in [i["event"] for i in reply["items"]]
        assert reply["total"] == 1
        print(group, n, len(encode(guide)), reply["total"], "matches", flush=True)

    fill(home / "simplex.sqlite", server and server[0], project, 1, 519, finding=finding)
    pin = host.head()["pin"]
    # The unindexed tail is over the catalog limit. A first lookup cannot
    # yet establish whether a receipt identifies a usable origin.
    pending = profile("pending", entry)
    unresolved = invoke(program, pending, dict(op="account", question=QUESTION))

    def again(previous, **step):
        return invoke(program, pending, dict(op="account", journal=previous["journal"], **step))

    unusable = again(unresolved, read=dict(route="origin", value=receipt(8)))
    usable = again(unusable, read=dict(route="origin", value=receipt(5)))
    assert unusable["retry"] and usable["retry"] and usable["gaps"]
    host.native("rebuild-catalog")
    resumed = again(usable, read=dict(route="purposes"))
    recovered = again(resumed, refresh=True)
    assert recovered["retired_origins"][0]["value"] == receipt(8)
    assert recovered["coverage"]["unresolved_routes"] == [usable["retry"]]
    explicit = again(resumed, read=unusable["retry"])
    assert explicit["retired_origin"]["at"] == pin and explicit["total"] is None
    assert explicit["coverage"]["unresolved_routes"] == [usable["retry"]]
    for previous in (recovered, explicit):
        settled_read = again(previous, read=usable["retry"])
        assert [r["event"] for r in settled_read["items"]] == [6, 7, 520]
        assert not settled_read["coverage"]["gaps"]
        assert not again(settled_read, refresh=True)["coverage"]["gaps"]
    rows = [r for page in projection.pages(host, None, pin, limit=100) for r in page]
    assert len(rows) == 520 and all(r["finding"] == finding(r["event"]) for r in rows)

    edge = deepcopy(public)
    edge["standing"][-1]["revision"] += "x" * (consultation.ENTRY_BYTES-len(encode(edge)))
    assert len(encode(edge)) == consultation.ENTRY_BYTES
    for label, guide in (("public", public), ("edge", edge)):
        read = register(program, root / label / "profile.json", dict(settings(host, label), entry=guide))
        first = read(dict(op="consult", question=QUESTION))
        reply = read(first["account"])
        assert reply["entry_version"] == digest(guide) and not reply["gaps"]
        assert reply["pointer_count"] == 520 and any(i["event"] == 520 for i in reply["items"])
    edge["standing"][-1]["revision"] += "x"
    setup(program, root / "over" / "profile.json", dict(settings(host, "over"), entry=edge), error=True)

    catalog = root / "registered" / "profile.json"
    registered = register(program, catalog, dict(settings(host, "registered"), entry=entry))
    first = registered(dict(op="consult", question=QUESTION))
    pointers = []
    pages = 0
    page = first
    while True:
        pages += 1
        assert (page["entry_version"], page["at"], page["offset"]) == (digest(entry), pin, len(pointers))
        pointers.extend({k: r[k] for k in ("source", "revision")} for r in page["sources"])
        assert page["through"] == len(pointers)
        more = next((r for r in page["reads"] if r["op"] == "grounds"), None)
        if not more:
            break
        page = registered(more)
    assert pointers == entry["standing"] + entry["amendments"]
    print("guide", len(encode(pointers)), "pointer bytes", pages, "pages", flush=True)
    broad = profile("dense", dict(amendments=[dict(source="background", revision="1")]))
    first_page = invoke(program, broad, dict(op="account", question=QUESTION))
    page = dict(route="amendments", limit=64)
    covered = []
    while page:
        step = invoke(program, broad, dict(op="account", journal=first_page["journal"], read=page))
        covered.extend(r["event"] for r in step["items"])
        assert bool(step["gaps"]) == bool(step["next"])
        page, first_page = step["next"], step
    assert covered == list(range(9, 519))
    assert registered(dict(first["account"], history=True), error=True)["hold"]
    writer = profile("writer", entry, write=True)
    unchanged = profile("successor", entry)
    changed = deepcopy(entry)
    changed["amendments"][-1]["revision"] = "s"*64
    altered = profile("altered", changed)
    assert invoke(program, altered, first["account"], error=True)["hold"]

    def journey(reader, history):
        costs, journal_sizes = [], []
        journal = None

        def call(command, fail=False):
            nonlocal journal
            while True:
                with patch.object(participate_case, "launch", broken if fail else launch):
                    measured = invoke(program, reader, command, flag="--measure")
                costs.append(measured["work"])
                reply = measured["result"]
                if (reply.get("progress") or {}).get("remaining"):
                    assert reply["hold"] and "journal" not in reply
                    command = reply["next"]
                    continue
                if history and "journal" in reply:
                    with patch.object(participate_case, "launch", clean):
                        fresh = invoke(program, reader, command)
                    for answer in (reply, fresh):
                        answer.pop("progress", None)
                    assert settled(reply) == settled(fresh)
                if "journal" in reply:
                    journal = reply["journal"]
                    journal_sizes.append(len(encode(journal)))
                return reply

        def step(**args):
            return call(dict(op="account", journal=journal, **args))

        begin = call(dict(op="consult", question=QUESTION))
        purpose = call(begin["account"])
        assert not purpose["gaps"] and purpose["entry_version"] == digest(entry)
        lead = next(i for i in purpose["items"] if i["event"] == 5)
        if not history:
            gap = call(dict(op="account", journal=journal, read=dict(route="amendments")), fail=True)
            assert gap["gaps"] and gap["coverage"]["amendments"] == "incomplete"
            assert not gap["items"] and gap["retry"] == dict(route="amendments")
            assert step(read=dict(route="source", value="release-check"))["coverage"]["gaps"]
        amendment = step(read=dict(route="amendments"))
        assert not amendment["gaps"] and [i["event"] for i in amendment["items"]] == [520]
        query = step(read=dict(route="planning"))
        assert not query["gaps"] and query["searched"]["amendments"]["matches"] == 1
        query_keys = [decision_sources.keys(dict(route=r), entry) for r in ("purposes", "amendments")]
        for group, keys in zip(("standing", "amendments"), query_keys):
            assert query["searched"][group]["key_digest"] == digest(sorted(keys))
        step(screen=[7])
        listing = step(read=dict(lead["related"], limit=1))
        seen = []
        while True:
            item, = listing["items"]
            seen.append((item["event"], item["same_execution"], item["same_locator"]))
            if not listing["next"]:
                break
            assert listing["gaps"]
            if len(seen) == 1:
                step(read=item["read"])
                host.native("rebuild-catalog")
            listing = step(read=listing["next"])
        assert seen == [(6, True, False), (7, False, True), (520, True, False)]
        assert listing["coverage"]["opened"] == 1 and listing["coverage"]["assessed"] == 0
        assert item["excerpt"] == LATE and not listing["gaps"]
        ids = [receipt(i) for i in (5, 6, 7, 519, 520)]
        opened = step(read=dict(route="open", receipts=ids))["originals"]
        assert all(item["finding"] == rows[item["event"]-1]["finding"] for item in opened)
        readings = {i["receipt"]: dict(by="reader", state="contrary" if i["event"] != 519 else "support",
                    checked="original", because="Checked the dated report.", clause=i["value"]["passage"])
                    for i in opened}
        step(assess=readings)
        step(weigh=dict(remaining=10, required=2, delivery=1, now=FALLBACK, choose="inspect",
                        alternatives=dict(inspect=dict(time=2, tradeoff="Spend time checking the archive.")),
                        because="The date matters.", reverse="Verified current copy."))
        tracker = dict(source="plan", revision="1", state="open")
        action = dict(do=CURRENT, fallback=FALLBACK, reopen="A matching run.", because=LATE,
                      alternative="Wait for independent evidence.", required=[receipt(519)],
                      challenge=receipt(5), independent="Charter and actual run.", tracker=tracker,
                      watch=[dict(route="amendments"), lead["related"]])
        for n in (6, 7, 520):
            readings[receipt(n)]["on"] = ["offline"]
        step(assess=readings)
        labels = {i["value"]["source"]: i["value"]["revision"] for i in opened}
        offered = dict(by="reader", actions=dict(offline=action), sources=labels,
                       answer="\n".join([CURRENT, FALLBACK, *(i["clause"] for i in readings.values())]),
                       save=dict(source="checklist", revision="1"))
        held = step(offer=offered)
        assert held["hold"] and "Changed or unidentified original" in str(held["issues"])
        # The conflicting labels cannot support a verdict on the coverage of
        # both runs. Answer the narrower question of which archive to verify.
        begin = call(dict(op="consult", question="Which archive needs verification?"))
        call(begin["account"])
        step(read=dict(route="amendments"))
        named = [receipt(519), receipt(520)]
        step(read=dict(route="open", receipts=named))
        step(assess={k: readings[k] for k in named})
        step(weigh=dict(remaining=8, required=1, delivery=1, now=FALLBACK, choose="inspect",
                        alternatives=dict(inspect=dict(time=1, tradeoff="Time to verify the archive.")),
                        because="Verify version.", reverse="Current report."))
        action.update(challenge=receipt(520), watch=[dict(route="amendments")])
        offered.update(sources={"release-check": "2", source(519): "r"*64},
                       answer="\n".join([CURRENT, FALLBACK, *(readings[k]["clause"] for k in named)]))
        if history:
            offered["lesson"] = dict(question="Which archive was used?", because=LATE, exception="New run.")
        ready = step(offer=offered)
        assert not ready["hold"] and CURRENT in ready["owner"] and LATE in ready["owner"], ready["issues"]
        revisit = dict(op="revisit-account", history=history, sources=offered["sources"],
                       shown=ready["owner"], trackers=dict(offline=tracker))
        current = call(dict(revisit, handoff=ready["handoff"]))
        assert not current["hold"] and current["reported"] == ready["handoff"]
        print("mixed", history, len(encode(entry)), len(costs), "calls", sum(c["native"]["calls"] for c in costs),
              "native", sum(c["request_bytes"]+c["response_bytes"] for c in costs), "bytes",
              sum(len(encode(sorted(keys))) for keys in query_keys), "guide key bytes", max(journal_sizes),
              "journal bytes", flush=True)
        # Separate probes, outside the journey measurement. Mistakes must
        # leave the exact previous journal usable, including on a history read.
        for value in (receipt(8), receipt(900), "release-check"):
            wrong = dict(op="account", journal=journal, read=dict(route="origin", value=value))
            refused = invoke(program, reader, wrong, error=True)
            assert refused["hold"] and "journal" not in refused and not refused.get("retry")
        retried = invoke(program, reader, dict(op="account", journal=journal, offer=offered))
        assert not retried["hold"] and retried["owner"] == ready["owner"]
        return ready, revisit

    ready, revisit = journey(catalog, False)
    history = profile("history", entry, history=True)
    retained, other = journey(history, True)
    assert retained["owner"] == ready["owner"]
    saved = []
    for reader, answer, request in ((unchanged, ready, revisit), (history, retained, other)):
        preview = invoke(program, writer, answer["draft"])
        sent = invoke(program, writer, preview["submit"])
        assert sent["delivery"] == "received"
        saved.append((reader, dict(request, receipt=sent["receipt"])))
        assert not invoke(program, reader, saved[-1][1])["hold"]
    for reference in (dict(handoff=ready["handoff"]), dict(receipt=saved[0][1]["receipt"])):
        difference = invoke(program, altered, dict(revisit, **reference))
        assert difference["hold"] and "Source guide changed" in str(difference["changes"])
    added = host.dispatch(basis.plain("A later check disputes this date.", source(519), "new"))
    for reader, request in saved:
        answer = invoke(program, reader, request)
        assert answer["reopen"] == ["offline"]
        assert answer["changes"]["offline"]["matches"][0]["added"] == [added["receipt"]]

    # A different grant proposes one reason. A new reader gets only a question.
    def ask(who, **args):
        return invoke(program, who, dict(op="account", **args))

    journal = ask(unchanged, question=QUESTION, beliefs=["private hypothesis"])["journal"]
    common = dict(source="plan", revision="1", by="example")
    report = dict(common, idea="rollout", state="deferred", reason="The hosted service supplies the map.",
                  revisit="Before enabling downloads.")
    delivery = dict(common, idea="delivery", state="served", reason="Home page check.")
    work = ask(unchanged, journal=journal, compare_work=dict(reports=[delivery, report]))
    assert work["work"]["unmapped"] == ["accessibility"]
    assert work["adequacy"]["reported_deferred"] == ["rollout"]
    assert work["adequacy"]["reported_served"] == ["delivery"]
    rid = receipt(4)
    opened = ask(unchanged, journal=work["journal"], read=dict(route="open", receipts=[rid]))
    assessment = dict(by="reader", state="open", because="No keyboard check was reported.", next="Inspect the UI.",
                      clause="Check accessibility before extending the map.")
    read = ask(unchanged, journal=opened["journal"], assess={rid: assessment})
    selected = ask(unchanged, journal=read["journal"],
                   read=dict(route="reason", value=rid, question="Can the map be used without a mouse?",
                             use="Map launch.", exception="An independent keyboard check.", reopen="Before rollout."))
    assert selected["comparison"]["states"] == {"accessibility": []}
    assert "private hypothesis" not in str(selected["draft"])
    assert not ask(unchanged, journal=selected["journal"], read=selected["prior"])["items"]
    assert invoke(program, unchanged, selected["draft"], error=True)["hold"]
    preview = invoke(program, writer, selected["draft"])
    assert not preview["repeats"] and preview["record"]["refs"] == [rid]
    posted = invoke(program, writer, preview["submit"])
    recovered = invoke(program, writer, dict(op="recover", request=posted["request"]))
    assert recovered["receipt"] == posted["receipt"]
    successor = profile("new", entry)
    start = invoke(program, successor, dict(op="consult", question=QUESTION))
    intent = invoke(program, successor, start["account"])
    page = ask(successor, journal=intent["journal"], read=start["after_purposes"])
    lead, = [r for r in page["items"] if r.get("reported_lesson", {}).get("use") == "Map launch."]
    assert lead["receipt"] == posted["receipt"] and lead["reported_lesson"]["state"] == "open"
    assert lead["reported_lesson"]["reopen"] == "Before rollout."
    report = ask(successor, journal=page["journal"], read=lead["read"])
    assert report["originals"][0]["value"] == preview["record"]
    old = ask(successor, journal=report["journal"], read=lead["reported_inputs"]["read"])
    assert old["originals"][0]["finding"] == finding(4)
    print("Draft, recovery and question-only return", posted["event"], flush=True)

    # A saved account may itself be the source of a subsequent question.
    # Recover both accounts independently, one with and one without a lesson.
    for index, (_, request) in enumerate(saved):
        before = request["receipt"]
        session = ask(unchanged, question=QUESTION)
        original = ask(unchanged, journal=session["journal"], read=dict(route="open", receipts=[before]))
        read = ask(unchanged, journal=original["journal"], assess={before: assessment})
        selected = ask(unchanged, journal=read["journal"],
                       read=dict(route="reason", value=before, question="Can the map be navigated by keyboard?",
                                 use="Map launch.", exception="Verified access.", reopen="When scope changes."))
        preview = invoke(program, writer, selected["draft"])
        newer = invoke(program, writer, preview["submit"])["receipt"]
        start = ask(successor, question=QUESTION)
        page = ask(successor, journal=start["journal"], read=dict(route="planning", limit=16))
        assert not page["gaps"]
        cards = {r["receipt"]: r for r in page["items"]}
        assert cards[newer]["reported_lesson"]["question"] == selected["reason"]["question"]
        assert cards[newer]["reported_inputs"]["read"]["receipts"] == [before]
        prior = ask(successor, journal=page["journal"], read=cards[newer]["reported_inputs"]["read"])
        assert prior["originals"][0]["finding"] == original["originals"][0]["finding"]
        if index:
            assert cards[before]["reported_lesson"] == retained["handoff"]["lesson"]
            assert cards[before]["reported_inputs"]["read"]["receipts"] == [receipt(519), receipt(520)]
        else:
            assert "reported_lesson" not in cards[before]

    # A single dense key remains limited. No fallback to ungranted retention.
    for suffix in ("one", "two", "three"):
        assert host.dispatch(basis.plain(suffix, "background", "1"))["delivery"] == "received"
    latest = ask(broad, question=QUESTION)
    failed = ask(broad, journal=latest["journal"], read=dict(route="amendments"))
    assert failed["gaps"] and not failed["items"] and failed["coverage"]["amendments"] == "incomplete"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    parser.add_argument("--postgres", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp, (disposable_server() if args.postgres else nullcontext()) as server:
        root = Path(tmp)
        env = dict(SIMPLEX_HOME=str(root / "home"), COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
        with patch.dict(os.environ, env):
            exercise(root, args.client.resolve(strict=True), server)
