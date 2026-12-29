"""An older exact match and a later proposal reached via a pending use."""
from functools import partial
import json
from pathlib import Path
import sys
import uuid


def prepare(home, run):
    project = run("project", "create", "related")["id"]
    destination = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", destination]
    write = partial(run, *args)
    path = home / "related.json"
    source = "jobs/scan.py"
    pin = lambda: write("view")["pin"]

    def entry(where, kind, **fields):
        payload = dict(source=where, revision="v1", basis=pin(),
                       entry=dict(by="operator", reason="Measure the return",
                                  action=dict(kind=kind, **fields)))
        path.write_text(json.dumps(payload), encoding="utf-8")
        return write("workstream", "--record", path, "--request", str(uuid.uuid4()))

    def check(name, **fields):
        return dict(id=name, consumer="reader", outcome=name, verify="Compare the runs", **fields)

    old = entry(source, "proposal", intent="Measure named lookup", checks=[check("integrate")])["event"]
    entry("earlier", "assess", proposal=old, check="integrate", state="observed",
          next="Repeat after lookup changes")
    new = entry("handoff", "proposal", intent="Measure returns", checks=[
        check("scale"), check("integrate", requires=["scale"]), check("unrelated")])["event"]
    assessment = entry("run/1", "assess", proposal=new, check="scale", state="observed",
                       next="Recheck if report refresh changes")
    before = pin()
    link = write("relate", assessment["receipt"], "Measures refresh only. Excludes named lookup.",
                 "--source", source, "--basis", before)
    after = pin()
    challenge = write("note", "Was the same client used?", "--challenges", link["receipt"])
    return args, dict(older=old, newer=new, assessment=assessment["event"], receipt=assessment["receipt"],
                      source=source, before=before, after=after, disputed=pin(), link=link["receipt"],
                      suggestion=link["event"], objection=challenge["event"], question=challenge["receipt"])


def exercise(home, run, other=None):
    args, case = prepare(home, run)
    write = partial(run, *args)
    read = partial(other or run, *args, "--session", "related-reader")
    source, old, new = case["source"], case["older"], case["newer"]

    def follow(page, action, event=None, more=()):
        chosen, = (r for r in page["guide"]["reads"]
                   if r["action"] == action and r.get("event") == event)
        assert chosen["why"] and page["pin"] in chosen["args"]
        response = read(*chosen["args"], *more)
        assert response["pin"] == page["pin"]
        return response

    def work(pin):
        return read("workstream", "--source", source, "--at", pin)

    def ids(page):
        return [(i["event"], i["check"], i["reported"]) for i in page["items"]]

    earlier = follow(work(case["before"]), "impact")
    assert ids(earlier) == [(old, "integrate", "observed")]
    direct = work(case["after"])
    assert direct["matched"] == [old] and str(new) not in direct["checks"]
    page = follow(direct, "impact", more=["--limit", "1"])
    assert page["checks_only"] and page["total"] == 3 and page["all_items"] > 3
    assert ids(page) == [(new, "integrate", None)] and page["next_after"] == 1
    first, = page["items"]
    assert first["route"] == "suggested" and first["path"][1]["suggestion"] == case["suggestion"]
    assert first["path"][1]["reason"].endswith("Excludes named lookup.")
    assert not follow(page, "workstream", new)["checks"][str(new)]["integrate"]["reports"]
    second = follow(direct, "impact", more=["--after", "1"])
    assert second["next_after"] is None
    assert ids(second) == [(old, "integrate", "observed"), (new, "scale", "observed")]
    assert not any(s.get("thread_objection") for s in first["path"])

    disputed = follow(work(case["disputed"]), "impact")
    hop = disputed["items"][0]["path"][0]
    assert hop["thread_objection"] == case["objection"]
    assert hop["objection_target"] == dict(event=case["suggestion"], suggested_use=True,
                                           relation={"challenges": case["link"]}, partial=False)
    assert not follow(disputed, "workstream", new)["streams"][str(new)]["objections"]
    notes = follow(disputed, "explain")["notes"]
    assert any(n["arrival"]["event"] == case["objection"] for n in notes)

    # From the assessment, inspect separately proposed uses even if impact
    # does not lead back to the suggestion. A challenge to one use is local.
    for selector in (["--receipt", case["receipt"]], ["--event", str(case["assessment"])]):
        result = read("workstream", *selector, "--at", case["disputed"])
        reverse = follow(result, "explain")
        assert {m["event"] for m in reverse["matches"]} == {case["assessment"], case["suggestion"]}
        assert follow(follow(result, "impact"), "explain") == reverse

    # A later correction of the question is on the same thread. The
    # target is neither the use at the start of the path nor the report.
    response = write("note", "The client matched. Check the inputs.", "--corrects", case["question"],
                     "--part", "client")
    replied = read("impact", "--source", source)
    steps = next(i["path"] for i in replied["items"] if i["event"] == new and i.get("check") == "scale")
    assert steps[0]["thread_objection"] == response["event"]
    assert steps[0]["objection_target"] == dict(event=case["objection"], suggested_use=False,
                                                relation={"corrects": case["question"]}, partial=True)

    focused = read("impact", "--checks", "--source", source, "--limit", "1", "--at", replied["pin"])
    assert focused["items"][0]["path"][0]["objection_target"] == steps[0]["objection_target"]
    for target, reply, at in [(hop["objection_target"], case["objection"], case["disputed"]),
                              (steps[0]["objection_target"], response["event"], replied["pin"])]:
        target_id, = target["relation"].values()
        thread, = read("view", target_id, "--at", at)["threads"]
        notes = {note["event"] for note in [thread["original"], *thread["replies"]]}
        assert {target["event"], reply} <= notes

    write("note", "This file now does named lookups only", "--withdraws", case["link"])
    replacement = "--replacement path"
    write("relate", case["receipt"], "Refresh moved here. Replaces " + case["link"],
          "--source=" + replacement)
    last = read("workstream", "--source=" + replacement)
    assert last["matched"] == []
    corrected = follow(last, "impact")
    assert ids(corrected) == [(new, "integrate", None), (new, "scale", "observed")]
    assert corrected["items"][0]["path"][1]["reason"].endswith(case["link"])
    retired = follow(work(last["pin"]), "impact")
    assert ids(retired)[0] == (old, "integrate", "observed")
    assert {i["check"]: i["route"] for i in retired["items"] if i["event"] == new} == {
        "scale": "historical", "integrate": "historical"}
    reverse = follow(read("workstream", "--receipt", case["receipt"], "--at", last["pin"]), "explain")
    assert reverse["withdrawn_matches"]
    assert any(m["event"] > case["objection"] for m in reverse["matches"])
    assert follow(retired, "explain")["withdrawn_matches"]
    assert follow(work(case["disputed"]), "impact") == disputed
    assert follow(work(case["after"]), "impact", more=["--limit", "1"]) == page

    # A present start with no related check is different from no start.
    write("note", "No dependent work recorded", "--source", "lone")
    empty = follow(read("workstream", "--source", "lone"), "impact")
    assert empty["total"] == 0 and empty["all_items"] == 1 and empty["next_after"] is None
    missing = follow(read("workstream", "--source", "missing"), "impact")
    assert missing["total"] == missing["all_items"] == 0
    read("impact", "--checks", "--source", source, "--after", "1", error="required")
    read("impact", "--checks", "--source", source, "--at", case["after"], "--after", "4",
         error="invalid impact offset")
    calls = read("activity", "--session-filter", "related-reader")["attempts"]
    captured = next(c for c in calls if c["operation"] == "impact" and c["pin"] == replied["pin"])
    assert any(step.get("objection_target") == steps[0]["objection_target"]
               for item in captured["result"]["items"] for step in item["path"])
    # The first focused page displays the target ID only inside the
    # relation. Recover that attempt without a scan or a plan ID.
    by_question = read("activity", "--receipt", case["question"])["attempts"]
    first = next(c for c in by_question if c["operation"] == "impact" and c["pin"] == replied["pin"]
                 and c["request"].get("checks"))
    assert case["question"] in first["result"]["receipts"]
    read("activity", "record", first["id"], "--kind", "consulted", "--receipt", case["question"],
         "--source", "disposable/review")
    saved = next(c for c in calls if c["operation"] == "impact" and c["result"]
                 and c["result"]["more"] and c["pin"] == case["after"])
    assert saved["request"]["checks"] and saved["result"]["checks_only"]
    assert saved["result"]["guide"]["reads"][0] == {"action": "workstream", "event": new}
    assert "Excludes named" not in json.dumps(saved["result"])
    assert "args" not in json.dumps(saved["result"]["guide"])


if __name__ == "__main__":
    import operations

    home = Path(sys.argv[2]).resolve()
    home.mkdir()
    args, case = prepare(home, operations.client(home, Path(sys.argv[1]).resolve(strict=True)))
    print(json.dumps(dict(project=args[1], destination=args[3], **case)))
