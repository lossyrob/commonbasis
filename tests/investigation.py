"""Seed a disposable scanner investigation and check the ordinary pinned reads."""
import argparse
from functools import partial
import json
import os
import subprocess
import sys
from pathlib import Path
import uuid


def prepare(home, run):
    project = run("project", "create", "investigation")["id"]
    destination = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", destination]
    write = partial(run, *args)
    path = home / "investigation.json"
    source = "jobs/scan.py"

    def pin():
        return write("view")["pin"]

    def entry(where, reason, kind, **fields):
        payload = dict(source=where, revision="v1", basis=pin(),
                       entry=dict(by="operator", reason=reason, action=dict(kind=kind, **fields)))
        path.write_text(json.dumps(payload), encoding="utf-8")
        return write("workstream", "--record", path, "--request", str(uuid.uuid4()))

    def check(name, **fields):
        return dict(id=name, consumer="reader", outcome=name, verify="Compare the runs", **fields)

    older = entry(source, "Verify lookup by name.", "proposal",
                  intent="Check named lookup", checks=[check("integrate")])["event"]
    entry("earlier", "Named lookup matched.", "assess", proposal=older,
          check="integrate", state="observed", next="Repeat on a new build.")
    newer = entry("handoff", "Compare the cost of refresh.", "proposal", intent="Measure refresh",
                  checks=[check("scale"), check("integrate", requires=["scale"])])["event"]
    assessment = entry("run/1", "Ran scan.py --work on batch A.", "assess", proposal=newer,
                       check="scale", state="observed", next="Check the named path before integration.")
    pins = dict(before=pin())
    receipt = assessment["receipt"]
    link = write("relate", receipt, "Use this timing for the scanner.", "--source", source,
                 "--basis", pins["before"])
    pins["suggested"] = pin()
    support = write("note", "Second run of scan.py --work on batch A.",
                    "--source", "run/2", "--revision", "v1")
    pins["supported"] = pin()

    # The review selects only the count. The second challenge crosses its right boundary.
    claim, part = "batch-size", "100 jobs checked"
    report = write("note", "Batch A — 100 jobs checked (2 s).", "--source", "batch", "--revision", "v1")
    draft = dict(project=project, base=0, claim=dict(id=claim, kind="proof", text=part, scope="Batch A"),
                 reason="Read the batch summary.", holds="The count applies to this batch.",
                 unknown="Time on other clients", next="Check for duplicate jobs.",
                 inputs=[dict(receipt=report["receipt"], part=part,
                              disposition="incorporated", reason="Use the count only.")],
                 evidence=[dict(source="batch", revision="v1", passage=part, sha256="auto")])
    path.write_text(json.dumps(draft), encoding="utf-8")
    write("publish", path, "--digest", write("preview", path)["digest"])
    pins["reviewed"] = pin()
    disjoint = write("note", "Which clock?", "--challenges", report["receipt"], "--part", "(2 s)")
    pins["disjoint"] = pin()
    overlap = write("note", "Were retries counted?", "--challenges", report["receipt"],
                    "--part", "jobs checked (2 s)")
    pins["overlap"] = pin()
    reduced = write("note", "Run 2 used the wrong batch.", "--withdraws", support["receipt"])
    pins["reduced"] = pin()
    withdrawn = write("note", "The file now uses named lookup.", "--withdraws", link["receipt"])
    pins["withdrawn"] = pin()

    return args, dict(project=project, source=source, pins=pins, older=older, newer=newer,
                      assessment=assessment["event"], receipt=receipt, suggestion=link["event"], link=link["receipt"],
                      support=support["event"], support_receipt=support["receipt"], claim=claim, part=part,
                      report=report["event"], report_receipt=report["receipt"], disjoint=disjoint["event"],
                      overlap=overlap["event"], support_withdrawal=reduced["event"], withdrawal=withdrawn["event"])


def exercise(home, run, other=None):
    args, case = prepare(home, run)
    read = partial(other or run, *args, "--session", "investigation-reader")
    pins = case["pins"]
    older, newer = case["older"], case["newer"]
    exact = read("workstream", "--source", case["source"], "--at", pins["suggested"])
    assert exact["matched"] == [older] and exact["checks"][str(older)]["integrate"]["reported"] == "observed"
    assert str(newer) not in exact["checks"]

    def checks(at):
        work = read("workstream", "--event", str(newer), "--at", pins[at])
        assert not work["streams"][str(newer)]["objections"]
        return work["checks"][str(newer)]

    initial = checks("before")
    assert initial["integrate"]["reported"] is None
    assert initial["scale"]["reports"] == [case["assessment"]] and initial["scale"]["reported"] == "observed"
    assert initial == checks("withdrawn")
    page = read("context", "--source", case["source"], "--explain", "--at", pins["withdrawn"])
    hit, = page["withdrawn_matches"]
    assert hit["receipt"] == case["receipt"] and not hit["withdrawn"]
    assert hit["via"]["receipt"] == case["link"] and hit["via"]["withdrawn"]

    both = read("context", "scan.py --work", "--at", pins["overlap"])
    one = read("context", "scan.py --work", "--at", pins["reduced"])
    assert [m["event"] for m in both["matches"]] == [case["assessment"], case["support"]]
    assert [m["event"] for m in one["matches"]] == [case["assessment"]]
    assert [m["event"] for m in one["withdrawn_matches"]] == [case["support"]]

    def challenges(at):
        trace = read("trace", case["claim"], "--at", pins[at])["records"][case["claim"]]
        selected, = trace["change"]["inputs"]
        assert selected["receipt"] == case["report_receipt"] and selected["part"] == case["part"]
        return [reply["event"] for reply in trace["challenges"]]

    assert not challenges("disjoint") and challenges("overlap") == [case["overlap"]]
    return args, case


def verify(home, exe, writer, reader, backend="local", password=None):
    args, case = exercise(home, writer, reader)
    root = Path(__file__).resolve().parents[1]
    env = dict(os.environ, SIMPLEX_HOME=str(home))
    env.pop("COMMONBASIS_ACTIVITY", None)
    if password:
        env["SIMPLEX_PG_PASSWORD"] = password

    def inspect(pin, *extra, error=None):
        result = subprocess.run(
            [sys.executable, "-B", "investigate.py", "--client", exe, "--backend", backend,
             *args, "--at", case["pins"][pin], *extra],
            cwd=root, env=env, capture_output=True, timeout=90)
        if error:
            assert result.returncode and not result.stdout and error.encode() in result.stderr, result.stderr
            return
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)

    def model(rule, use="--proposal"):
        return ["--define", "runs=tools/investigation/runs.sql", "--define",
                f"comparable=tools/investigation/{rule}.sql", "--sql",
                "tools/investigation/answer.sql", "--param", f"use={use}"]

    saved = home / "saved.json"
    for pin, evidence in (("overlap", [1, 1]), ("reduced", [1, 0])):
        earlier = inspect(pin, *model("broad"))
        assert earlier["recipe"]["selectors"] == [case["older"], case["newer"]]
        assert [r[-1] for r in earlier["result"]["rows"]] == evidence
        later = inspect(pin, *model("exact"), "--retrospective")
        assert later["recipe"]["retrospective"]
        assert [r[-1] for r in later["result"]["rows"]] == [0, 0]
        same = inspect(pin, *model("exact", "--work"))
        assert [r[-1] for r in same["result"]["rows"]] == evidence
        saved.write_text(json.dumps(earlier), encoding="utf-8")

    guards = ["--expect-build", earlier["client"]["build"], "--expect-model", earlier["recipe"]["model"]]
    inspect("reduced", *model("exact"), *guards, error="definitions changed")
    inspect("reduced", *model("broad"), "--expect-build", "other", error="client build changed")
    replay = inspect("reduced", *model("broad"), *guards, "--page-size", "2", "--replay", saved)
    assert replay["recipe"] == earlier["recipe"]
    inspect("reduced", *model("exact"), "--replay", saved, error="definitions")
    sql = home / "question.sql"
    sql.write_text("""
        SELECT i.part, p.coverage, r.event, r.part
        FROM inputs i JOIN reports p ON i.target=p.event JOIN replies r ON r.target=i.target
        ORDER BY r.event""", encoding="utf-8")
    result = inspect("withdrawn", "--sql", sql, "--capture")
    assert result["result"]["rows"] == [
        [case["part"], "partial", case["disjoint"], "(2 s)"],
        [case["part"], "partial", case["overlap"], "jobs checked (2 s)"]]
    def attempts(response):
        return reader(*args, "activity", "--operation-filter", response["activity"]["operation"])["attempts"]

    assert not attempts(replay)
    recorded = attempts(result)
    assert len(recorded) == len(result["calls"]) - 1  # version is local
    assert all(row["status"] == "ok" and row["pin"] == case["pins"]["withdrawn"] for row in recorded)
    assert reader(*args, "view")["pin"] == case["pins"]["withdrawn"]
    sql.write_text("""
        SELECT e.event, w.proposal FROM events e JOIN entries w USING(event)
        JOIN routes r USING(event) JOIN checks c ON c.proposal=w.proposal AND c.check_id=w.check_id
        WHERE e.event=:n AND w.event=:n AND r.event=:n AND r.selector=:p AND c.proposal=:p""",
                   encoding="utf-8")
    numbered = inspect("withdrawn", "--sql", sql, "--param", f"n={case['assessment']}",
                       "--param", f"p={case['newer']}")
    assert numbered["result"]["rows"] == [[case["assessment"], case["newer"]]]
    sql.write_text("DELETE FROM events", encoding="utf-8")
    inspect("withdrawn", "--sql", sql, error="Incomplete investigation")
    assert writer(*args, "note", "After reversal")["event"] == case["withdrawal"] + 1
    inspect("reduced", *model("broad"), "--replay", saved)
    # Two revisions in one commit. Page 1 of the pair is a logical prefix.
    draft = dict(project=case["project"], claim=dict(scope="Batch A"),
                 holds="One batch", reason="Check the run", unknown="Other runs", next="Check again",
                 inputs=[dict(receipt=case["receipt"], disposition="incorporated", reason="Checked")],
                 evidence=[dict(source="run/1", revision="v1", passage="Batch A", sha256="auto")])
    pair = [dict(draft, base=i, claim=dict(draft["claim"], id=f"run-{i}", text=f"Run {i}"))
            for i in (1, 2)]
    path = home / "pair.json"
    path.write_text(json.dumps(pair), encoding="utf-8")
    preview = writer(*args, "preview-set", path)
    case["pins"]["pair"] = writer(*args, "publish-set", path, "--digest", preview["digest"])["pin"]
    sql.write_text("SELECT revision, claim FROM reviews ORDER BY revision", encoding="utf-8")
    full = inspect("pair", "--sql", sql, "--page-size", "1")
    assert full["result"]["rows"][-2:] == [[2, "run-1"], [3, "run-2"]]
    assert "logical prefix" in full["coverage"]["scope"].lower()


if __name__ == "__main__":
    import operations

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", required=True, type=Path, help="Absolute path to the CLI")
    parser.add_argument("--home", required=True, type=Path, help="New absolute directory for local SQLite")
    opts = parser.parse_args()
    if not opts.client.is_absolute() or not opts.client.is_file():
        parser.error("--client must be an absolute path to an existing executable")
    if not opts.home.is_absolute() or opts.home.exists():
        parser.error("--home must name a new absolute directory")
    opts.home.mkdir()
    args, case = prepare(opts.home, operations.client(opts.home, opts.client))
    print(json.dumps(dict(home=str(opts.home), destination=args[3], **case)))
