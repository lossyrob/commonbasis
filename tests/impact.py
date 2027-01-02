"""A changed driver, two layers of reliance and a separate pending connection."""
from functools import partial
import json
from pathlib import Path
import sys
import uuid


def prepare(home, run):
    project = run("project", "create", "impact")["id"]
    dest = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", dest]
    write = partial(run, *args)
    path = home / "impact.json"
    pin = lambda: write("view")["pin"]
    source = "tests/postgres.py"
    report = write("note", "Ordinary tests skip this handoff", "--source", source,
                   "--revision", "driver-v1")

    def publish(base, claim, evidence, text, links, inputs=None, **extra):
        draft = dict(project=project, base=base, claim=dict(id=claim, text=text, scope="Linux",
                     links=links, **extra), inputs=inputs or [dict(receipt=write("note", text)["receipt"],
                     disposition="incorporated", reason="Reviewed the condition")],
                     reason="Check release conditions", holds="Other builds have their own tests",
                     unknown="Check current workflow", next="Locate the independent run before merge",
                     evidence=[dict(source=evidence, revision="v1", passage=text, sha256="auto")])
        path.write_text(json.dumps(draft), encoding="utf-8")
        write("publish", path, "--digest", write("preview", path)["digest"])

    def link(kind, target, revision, reason):
        return dict(kind=kind, target=target, revision=revision, reason=reason)

    publish(0, "restore", "agreements", "Restore over TLS must be exercised", [], kind="condition")
    publish(1, "driver", source, "Select the ignored test",
            [link("checks", "restore", 1, "Only this driver selects the separate test")],
            [dict(receipt=report["receipt"], disposition="incorporated", reason="Use this check")],
            kind="proof")
    publish(2, "ship", "release-plan", "Decide on the release candidate",
            [link("depends_on", "restore", 1, "Requires an independent recovery run")],
            kind="work", owner="release lead", wait="Before candidate freeze")
    publish(3, "archive", "past", "Archive old timings",
            [link("mentions", "restore", 1, "Historical comparison")], kind="work")

    def add(kind, **extra):
        draft = dict(source="work/ship", revision="design1", basis=pin(),
                     entry=dict(by="operator", reason="Compare the proof", action=dict(kind=kind, **extra)))
        path.write_text(json.dumps(draft), encoding="utf-8")
        return write("workstream", "--record", path, "--request", str(uuid.uuid4()))["event"]

    def check(key, **extra):
        return dict(id=key, consumer="maintainer", outcome="Verify " + key,
                    verify="Check the original run", **extra)

    p = add("proposal", intent="Prepare the release", checks=[
        check("qualify", claims=["ship"]), check("deliver", requires=["qualify"]), check("unrelated")])
    adopt = add("adopt", proposal=p, discretion="Compare", escalate="Release")
    assessed = add("assess", proposal=p, check="qualify", state="observed", next="Revisit if coverage changes")
    before = pin()
    suggestion = write("relate", report["receipt"], "Rollout relies on this driver. Recheck if the job moves.",
                       "--source", "workflow.yml")
    suggested = pin()
    objection = write("note", "New job might only package", "--challenges", suggestion["receipt"])
    questioned = pin()
    return args, dict(project=project, source=source, proposal=p, adoption=adopt,
                      receipt=report["receipt"], assessed=assessed, before=before,
                      suggestion=suggestion["receipt"], suggested=suggested,
                      objection=objection["event"], questioned=questioned)


def exercise(home, run, other=None):
    args, case = prepare(home, run)
    write = partial(run, *args)
    read = partial(other or run, *args, "--session", "impact-reader")
    impact = partial(read, "impact")
    source = case["source"]
    current = case["questioned"]
    locator = ["--source", "workflow.yml"]

    def ids(answer, name):
        return {row[name]: row for row in answer["items"] if name in row}

    # A caller needn't supply the release plan, owner or a workstream.
    direct = impact("--source", source)
    assert direct["pin"] == current and direct["items"][0]["claim"] == "ship"
    claims = ids(direct, "claim")
    decision = claims["ship"]
    assert not direct["path_claims"]
    small = impact("--source", source, "--limit", "1")
    assert sorted(small["path_claims"].values()) == ["driver", "restore"]
    assert decision["owner"] == "release lead" and decision["wait"] == "Before candidate freeze"
    assert [hop.get("link") for hop in decision["path"]] == [None, "checks", "depends_on"]
    assert decision["path"][0]["source_revision"] == "v1"
    assert claims["archive"]["route"] == "reference"
    checks = ids(direct, "check")
    assert set(checks) == {"qualify", "deliver"}
    assert checks["qualify"]["reported"] == "observed"
    assert checks["qualify"]["follow_up"] == [
        {"assessment": case["assessed"], "next": "Revisit if coverage changes"}]
    assert checks["deliver"]["adoptions"] == [case["adoption"]]
    assert checks["deliver"]["reported"] is None
    assert checks["deliver"]["path"][-1]["requires"] == "qualify"
    starting = impact("--claim", "restore")
    assert "driver" not in ids(starting, "claim")  # Use trace for other proofs.
    assert "ship" in ids(starting, "claim")
    focused = impact("--checks", "--claim", "restore", "--at", current)
    assert ids(focused, "check") == ids(starting, "check")
    assert sorted(focused["path_claims"].values()) == ["restore", "ship"]
    assert [r["event"] for r in focused["guide"]["reads"]] == [checks["qualify"]["event"]]
    by_event = impact("--event", str(case["assessed"]))
    assert ids(by_event, "check")["qualify"]["path"][-1]["assessment"] == case["assessed"]
    assert "ship" in ids(impact("--receipt", case["receipt"]), "claim")

    # Trust comes from the path. The destination may itself be reviewed.
    assert impact(*locator, "--at", case["before"])["total"] == 0
    earlier = impact(*locator, "--at", case["suggested"])
    joined = impact(*locator, "--at", current)
    assert "thread_objection" not in ids(earlier, "claim")["ship"]["path"][0]
    ship = ids(joined, "claim")["ship"]
    assert ship["route"] == "suggested" and ship["path"][0]["thread_objection"] == case["objection"]
    assert ship["path"][1]["reason"].endswith("if the job moves.")
    assert ids(joined, "check")["deliver"]["path"][0]["thread_objection"] == case["objection"]

    page = impact(*locator, "--limit", "1")
    # An off-page routine prerequisite must not hide a challenged suggestion
    # further back on a long route. Keep the two follow-ups distinct.
    checks = [dict(id=str(i), consumer="team", outcome="Qualify", verify="Check the original",
                   claims=[] if i else ["ship"], requires=[str(i-1)] if i else []) for i in range(12)]
    deep = dict(source="deep", revision="v1", basis=current, entry=dict(by="tester",
                reason="Beyond one preview", action=dict(kind="proposal", intent="Long route", checks=checks)))
    path = home / "deep.json"
    path.write_text(json.dumps(deep), encoding="utf-8")
    branch = write("workstream", "--record", path, "--request", str(uuid.uuid4()))["event"]
    long = impact(*locator, "--limit", "25")
    last = ids(long, "check")["11"]
    assert last["event"] == branch and len(last["path"]) == 8 and last["omitted_steps"] == 9
    assert last["omitted_attention"] == case["objection"]
    assert last["omitted_reconsider"] == {"proposal": branch, "check": "3"}
    write("note", "Retire this route", "--withdraws", case["suggestion"])
    rows = []
    while True:
        assert page["pin"] == current and page["after"] == len(rows)
        rows.extend(page["items"])
        if page["next_after"] is None:
            break
        page = impact(*locator, "--at", current, "--after", str(page["next_after"]), "--limit", "1")
    assert rows == joined["items"]
    assert ids(impact(*locator), "claim")["ship"]["route"] == "historical"
    assert ids(impact("--source", source), "claim")["ship"]["route"] == "recorded"
    assert impact(*locator, "--at", current) == joined

    # A cited source can link a suggestion even when the reviewer
    # never selected this particular report.
    adjacent = write("note", "File moved", "--source", source)["receipt"]
    alias = write("relate", adjacent, "Check the old driver", "--source", "other.yml")
    suggested = ids(impact("--source", "other.yml"), "claim")["ship"]
    assert suggested["route"] == "suggested"
    assert suggested["path"][2]["suggested_citation"] == claims["driver"]["event"]
    assert not any("input" in step for step in suggested["path"])
    write("note", "Wrong file", "--withdraws", alias["receipt"])
    assert ids(impact("--source", "other.yml"), "claim")["ship"]["route"] == "historical"

    # A reviewed proof may still depend on the withdrawn original input.
    changed = write("note", "No independent verification", "--withdraws", case["receipt"])
    revised = impact("--event", str(changed["event"]), "--limit", "25")
    assert ids(revised, "claim")["driver"]["open_challenges"] == 1
    assert any(hop.get("open_challenge") == changed["event"]
               for hop in ids(revised, "claim")["ship"]["path"])
    assert impact("--source", source, "--at", current) == direct
    # An updated plan no longer depends on restore. Keep the earlier path
    # available as historical context without transferring its scope.
    method = write("note", "Use a separate verification instead")["receipt"]
    draft = dict(project=case["project"], base=4,
                 claim=dict(id="ship", text="Alternative adopted", scope="revised", kind="decision"),
                 reason="New agreement", holds="Other changes", unknown="Rollout", next="Follow up",
                 inputs=[dict(receipt=method, disposition="incorporated", reason="New method")],
                 evidence=[dict(source="redesign", revision="v2", passage="No dependency", sha256="auto")])
    path = home / "redesign.json"
    path.write_text(json.dumps(draft), encoding="utf-8")
    write("publish", path, "--digest", write("preview", path)["digest"])
    history = impact("--source", source)
    revised_plan = ids(history, "claim")["ship"]
    assert revised_plan["route"] == "historical" and revised_plan["owner"] is None
    assert revised_plan["revision"] == 5 and revised_plan["path"][-1]["revision"] == 3
    assert ids(history, "check")["qualify"]["reconsider"] == [{"claim_event": revised_plan["event"]}]
    assert impact("--source", source, "--at", current) == direct
    impact(*locator, "--after", "1", error="required")
    impact(*locator, "--after", "500", "--at", current, error="invalid impact offset")
    impact(*locator, "--claim", "restore", error="cannot be used")
    impact(*locator, "--at", "rev:" + case["project"] + ":4", error="revision pin")

    calls = read("activity", "--session-filter", "impact-reader")["attempts"]
    assert any(c["result"] and c["result"]["miss"] for c in calls)
    saved = next(c for c in calls if c["operation"] == "impact" and c["pin"] == current
                 and c["result"]["more"] and c["request"]["selector"].get("source") == "workflow.yml")
    assert saved["request"]["selector"] == {"source": "workflow.yml"}
    assert saved["result"]["count"] == 1 and case["suggestion"] in saved["result"]["receipts"]
    assert "Rollout relies" not in json.dumps(saved["result"])
    changed_use(run, other)


def changed_use(run, other):
    """A changed premise can be several replies from the saved uses."""
    project = run("project", "create", "changed-use")["id"]
    dest = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", dest]
    write = partial(run, *args, "--session", "bench")
    read = partial(other or run, *args, "--session", "desk")
    impact = partial(read, "impact")

    report = write("note", "NA means missing.", "--source", "format")
    run1 = write("note", "All three runs retained NA.", "--corroborates", report["receipt"])
    matrix = write("note", "Live and batch both covered.", "--corroborates", run1["receipt"])
    plain = impact("--event", str(run1["event"]))
    assert "margin_uses" not in plain and "guide" not in plain
    direct = write("relate", report["receipt"], "Use with direct files.", "--source", "issue/9")
    batch = write("relate", run1["receipt"], "Skip the repeat on backfill.", "--source", "issue/7")
    live = write("relate", run1["receipt"], "Check live delivery.", "--topic", "digest")
    before = read("view")["pin"]
    correction = write("note", "All three runs used live mode. Batch replaces NA with zero.",
                       "--source", "lab/retest", "--revision", "b", "--corrects", matrix["receipt"])
    event = str(correction["event"])
    start = impact("--source", "lab/retest")
    end = start["pin"]
    assert "margin_uses" not in impact("--source", "lab/retest", "--at", before)
    assert impact("--event", str(run1["event"]), "--at", plain["pin"]) == plain
    # The links remain separate from recorded dependencies and check counts.
    assert {i["event"] for i in start["items"]} == {
        r["event"] for r in (report, run1, matrix, correction)}
    assert start["margin_uses"]["suggestions"] == 3
    assert start["margin_uses"]["receipts"] == 2
    assert start["margin_uses"]["retired"] == 0
    focused = impact("--checks", "--event", event)
    assert focused["total"] == 0 and focused["margin_uses"] == start["margin_uses"]

    steps = start["guide"]["reads"]
    assert {s["event"] for s in steps} == {report["event"], run1["event"]}
    for source in (["--event", event], ["--receipt", correction["receipt"]]):
        page = impact(*source, "--limit", "1")
        assert not page["guide"]["reads"]
        reads = []
        while True:
            assert page["pin"] == end and page["margin_uses"] == start["margin_uses"]
            for step in page["guide"]["reads"]:
                assert step["event"] == page["items"][0]["event"]
                reads.append(step)
            if page["next_after"] is None:
                break
            page = impact(*source, "--limit", "1", "--at", end, "--after", str(page["next_after"]))
        assert reads == steps
    follow, = (s for s in steps if s["event"] == run1["event"])
    assert follow["action"] == "explain"
    at_change = read(*follow["args"])
    note, = at_change["margin_notes"]["notes"]
    assert {u["proposal"]["receipt"] for u in note["uses"]} == {batch["receipt"], live["receipt"]}
    assert note["observation"]["thread_changes"][0]["receipt"] == correction["receipt"]

    # Only dispute the proposed waiver, then retire it. A challenge to
    # this use does not imply a reason to reopen the live or direct one.
    challenge = write("note", "Check this batch.", "--challenges", batch["receipt"])
    local = impact("--receipt", challenge["receipt"])
    step, = local["guide"]["reads"]
    assert step["event"] == batch["event"] and local["margin_uses"]["suggestions"] == 1
    connected, = read(*step["args"])["margin_notes"]["notes"][0]["uses"]
    assert connected["target"] == {"source": "issue/7"}
    receiving = read("context", "--source", "issue/7")
    margin, = receiving["margin_notes"]["notes"]
    assert margin["observation"]["thread_changes"][0]["receipt"] == correction["receipt"]
    waiver, = margin["uses"]
    assert waiver["proposal"]["thread_changes"][0]["receipt"] == challenge["receipt"]
    digest, = read("context", "--topic", "digest")["margin_notes"]["notes"][0]["uses"]
    assert not digest["proposal"]["thread_changes"]
    write("note", "Narrow the check.", "--withdraws", batch["receipt"], "--part", "backfill")
    assert impact("--event", event)["margin_uses"]["retired"] == 0
    write("note", "No waiver.", "--withdraws", batch["receipt"])
    later = impact("--event", event)
    assert later["margin_uses"]["retired"] == 1
    retired, = read("context", "--source", "issue/7")["margin_notes"]["retired"]
    assert retired["suggestion"] == batch["receipt"]
    for target, link in [(["--source", "issue/9"], direct), (["--topic", "digest"], live)]:
        assert read("context", *target)["matches"][0]["via"]["receipt"] == link["receipt"]
    write("note", "Wrong log.", "--withdraws", run1["receipt"])
    assert impact("--event", event)["margin_uses"]["retired"] == 2
    assert read(*follow["args"]) == at_change
    assert read("context", "--source", "issue/7", "--at", receiving["pin"]) == receiving
    assert impact("--source", "lab/retest", "--at", end) == start
    attempts = read("activity", "--session-filter", "desk", "--limit", "100")["attempts"]
    saved = next(a["result"] for a in attempts if a["operation"] == "impact"
                 and a["pin"] == end and a["request"]["selector"].get("source") == "lab/retest")
    assert saved["guide"]["reads"] == [dict(action="explain", event=s["event"]) for s in steps]
    assert "margin_uses" not in saved and "backfill" not in json.dumps(saved)


if __name__ == "__main__":
    import operations

    binary = Path(sys.argv[1]).resolve(strict=True)
    home = Path(sys.argv[2]).resolve()
    home.mkdir()
    print(json.dumps(prepare(home, operations.client(home, binary))[1]))
