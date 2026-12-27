"""Recover a decision across client sessions in one disposable project store."""

from functools import partial
import json


def exercise(home, run, other=None):
    def create(name):
        project = run("project", "create", name)["id"]
        destination = run("--project", project, "destination")["destination"]
        return project, ["--project", project, "--expect-destination", destination]

    project, args = create("participation")
    reader = partial(run, *args, "--session", "reader")
    maintainer = partial(other or run, *args, "--session", "maintainer")

    def publish(base, key, kind, text, receipt):
        draft = dict(
            project=project, base=base, claim=dict(id=key, kind=kind, text=text, scope="downgrade"),
            holds="Version 7 must read shipping files.", reason=text, unknown="Other formats",
            next="Check the next shipping build.",
            inputs=[dict(receipt=receipt, disposition="incorporated", reason=text)],
            evidence=[dict(source="review/log", revision=str(base + 1), passage=text, sha256="auto")])
        path = (home / "participation.json").resolve()
        path.write_text(json.dumps(draft), encoding="utf-8")
        return maintainer("publish", path, "--digest", maintainer("preview", path)["digest"])

    source = "src/archive.rs"
    report = maintainer("note", "Version 7 opened build 8 files.", "--source", "old/save.rs")["receipt"]
    publish(0, "compatibility", "condition", "Keep build 8 files readable in version 7.", report)
    via = maintainer("relate", report, "The writer moved here.", "--source", source)["receipt"]
    later = maintainer("note", "Check compression too.", "--source", source)["receipt"]

    # The same session, operation label and path can occur in another project.
    _, separate = create("other-participation")
    lookup = ["--operation-id", "inspect", "context", "--source", source, "--explain", "--limit", "1"]
    assert not run(*separate, "--session", "reader", *lookup)["matches"]
    page = reader(*lookup)
    assert reader(*lookup) == page
    reader("context", "--source", "missing.rs")
    reader("trace", "unknown", error="unknown claim")
    correction = reader("note", "The run used preview files.", "--corrects", report, "--basis", page["pin"])
    decision = publish(1, "repeat", "decision", "Repeat the check on shipping files.", correction["receipt"])

    # The maintainer can see the reader's attempts. Neither first page proves
    # completion or reliance, even though both led to the same reviewed claim.
    filtered = maintainer("activity", "--operation-filter", "inspect")
    assert filtered["filter"] == {"operation_id": "inspect"}
    first, retry = filtered["attempts"]
    assert first["id"] != retry["id"] and first["seq"] < retry["seq"]
    for attempt in (first, retry):
        assert attempt["session"] == "reader" and attempt["request"]["selector"] == {"source": source}
        assert attempt["pin"] == page["pin"] and attempt["next_after"] == page["next_after"]
        result = attempt["result"]
        assert result["more"] and not result["miss"] and later not in result["receipts"]
        assert result["matches"][0]["via"]["receipt"] == via
        assert result["explanation"]["records"]["compatibility"]["last_reviewed"] == 1
        assert not attempt["statements"]
    _, _, miss, failed, submitted = maintainer("activity", "--session-filter", "reader")["attempts"]
    assert miss["status"] == "ok" and miss["result"]["miss"] and not miss["result"]["more"]
    assert failed["status"] == "error" and failed["result"] is None
    assert not submitted["statements"]

    reader("activity", "record", first["id"], "--to", submitted["id"], "--kind", "relied",
           "--source", "review/42", "--receipt", report)

    # Start with only the decision ID. Follow its reviewed input to the
    # correction, then the attributed statement to the exact lookup.
    preview, published = reader("activity", "--claim", "repeat")["attempts"]
    assert preview["operation"] == "preview" and published["operation"] == "publish"
    assert published["session"] == "maintainer" and published["result"]["event"] == decision["event"]
    assert published["result"]["revision"] == decision["revision"] == 2
    selected, = published["result"]["change"]["inputs"]
    assert selected["receipt"] == correction["receipt"]
    note, *reviews = reader("activity", "--receipt", selected["receipt"])["attempts"]
    assert reviews == [preview, published] and note["result"]["relation"]["corrects"] == report
    link, = note["statements"]
    assert link["kind"] == "relied" and link["source"] == "review/42" and link["receipt"] == report
    assert link["from"] == first["id"] and link["to"] == submitted["id"] == note["id"]
    origin, = maintainer("activity", "--attempt", link["from"])["attempts"]
    assert origin["statements"] == [link] and origin["result"] == first["result"]
    assert not maintainer("activity", "--attempt", retry["id"])["attempts"][0]["statements"]

    # Going forward recovers the same correction and publication. Neither
    # inspection nor attribution changes the original project read.
    target, = maintainer("activity", "--attempt", origin["statements"][0]["to"])["attempts"]
    assert maintainer("activity", "--receipt", target["result"]["receipt"])["attempts"][-1] == published
    assert maintainer(*lookup, "--at", origin["pin"]) == page

    # A retry from a second session returns the original receipt and actor.
    replay = maintainer("note", "The run used preview files.", "--corrects", report,
                        "--basis", page["pin"], "--request", correction["request"], "--run", "new-run")
    assert replay == correction
    history = reader("activity", "--receipt", correction["receipt"])["attempts"]
    retry_note = history[-1]
    assert retry_note["session"] == "maintainer" and retry_note["request"]["run"] == "new-run"
    assert retry_note["result"]["run"] == note["result"]["run"] == correction["run"]
    assert retry_note["result"]["already_at_observed_head"]
    assert not note["result"]["already_at_observed_head"]

    # Unknown influence, explicit accounts and cross-project boundaries.
    reader("activity", "record", first["id"], "--kind", "received", "--receipt", later,
           "--source", "reader", error="absent from source")
    run(*separate, "activity", "record", first["id"], "--kind", "received",
        "--source", "reader", error="unknown attempt")
    prior = reader("activity")
    reader("activity", "record", retry["id"], "--kind", "independent", "--source", "decision/earlier")
    reader("activity", "record", first["id"], "--kind", "clipped", "--source", "caller/log")
    assert reader("activity", "--through", str(prior["through"])) == prior
    revised = reader("activity", "--attempt", retry["id"])["attempts"][0]
    assert [s["kind"] for s in revised["statements"]] == ["independent"]
    assert reader("activity", "--revision", "2")["attempts"] == [published]
    start = reader("activity", "--limit", "2")
    assert start["next_after"] and start["through"] > start["next_after"]
    payload = "</script><img src=x onerror=alert(1)>"
    maintainer("find", payload)
    rest = reader("activity", "--after", str(start["next_after"]), "--through", str(start["through"]))
    assert start["attempts"] + rest["attempts"] == reader(
        "activity", "--through", str(start["through"]))["attempts"]
    latest = reader("activity")
    assert latest["attempts"][-1]["request"]["selector"] == {"text": payload}
    html = home / "activity.html"
    exported = reader("activity", "--html", html)
    assert exported["exported"] == len(latest["attempts"])
    doc = html.read_text(encoding="utf-8")
    assert payload not in doc
    data = doc.split('<script id="activity" type="application/json">')[1].split("</script>")[0]
    assert json.loads(data)["attempts"] == latest["attempts"]
    reader("activity", "--html", html, error="expected a new file")

    # Clear only a disposable third project, with an unchanged high-water
    # mark and the expected destination. Retain the main case for readers.
    third, guard = create("disposable-history")
    sample = partial(run, *guard)
    saved = sample("note", "Keep this report.")
    before = sample("view")
    end = str(sample("activity")["through"])
    sample("receipt", saved["receipt"])
    sample("activity", "clear", "--through", end, error="activity changed")
    current = sample("activity", "--limit", "1")
    resume = str(current["next_after"])
    high = str(current["through"])
    run("--project", third, "activity", "clear", "--through", high, error="require --expect")
    sample("activity", "clear", "--through", high)
    empty = sample("activity")
    assert not empty["attempts"] and empty["cleared_through"] == int(high)
    sample("activity", "--through", end, error="cleared activity")
    sample("activity", "--after", resume, "--through", high, error="cleared activity")
    assert sample("view", "--at", before["pin"]) == before
    fresh = sample("activity")
    assert fresh["attempts"][0]["seq"] > int(high)
    assert sample("activity", "--after", high, "--through", str(fresh["through"]))["attempts"] == fresh["attempts"]
    assert reader("activity") == latest and len(run(*separate, "activity")["attempts"]) == 1
    return project, args[-1]


def upgrade(home, run, exe):
    """Old schema 4, a failed migration and a failed capture in a disposable home."""
    from contextlib import closing
    import os
    import sqlite3
    import subprocess

    a = run("project", "create", "a")["id"]
    b = run("project", "create", "b")["id"]
    args = ["--project", a]
    second = ["--project", b]
    lookup = ["context", "--source", "distinctive-path"]
    receipt = run(*args, "note", "Original report.")
    view = run(*args, *lookup)
    env = dict(os.environ, SIMPLEX_HOME=str(home), SIMPLEX_BACKEND="local")
    env.pop("COMMONBASIS_ACTIVITY", None)
    env.pop("SIMPLEX_RUN", None)
    retry = ["note", "Original report.", "--request", receipt["request"]]

    def invoke(*command):
        return subprocess.run([exe, *args, *command], env=env, capture_output=True,
                              cwd=home, check=True, timeout=45)

    def warned():
        for command, expected in [(lookup, view), (retry, receipt)]:
            result = invoke(*command)
            assert json.loads(result.stdout) == expected
            lines = result.stderr.decode().splitlines()
            if command == retry:
                assert lines.pop(0) == f"project={a} request={receipt['request']}"
            assert len(lines) == 1
            assert json.loads(lines[0]) == {"format": 1, "warning": "activity unavailable; project result unchanged"}

    with closing(sqlite3.connect(home / "simplex.sqlite")) as db:
        db.executescript("""
            DROP TABLE simplex_activity_statement;
            DROP TABLE simplex_activity_ref;
            DROP TABLE simplex_activity;
            DROP TABLE simplex_activity_head;
            DROP TABLE simplex_activity_schema;
        """)
        run("migrate")
        for project in (args, second):
            assert not run(*project, "activity", "status")["tables_visible"]
        warned()
        env["COMMONBASIS_ACTIVITY"] = "off"
        quiet = invoke(*lookup)
        assert not quiet.stderr and json.loads(quiet.stdout) == view
        env.pop("COMMONBASIS_ACTIVITY")
        run(*args, "activity", error="activity unavailable")
        db.execute("CREATE TABLE simplex_activity_statement (project_id TEXT)")
        db.commit()
        run("migrate", "--activity", error="already exists")
        assert not run(*args, "activity", "status")["tables_visible"]
        db.execute("DROP TABLE simplex_activity_statement")
        db.commit()
        run("migrate", "--activity")
        run("migrate", "--activity")
        for project in (args, second):
            status = run(*project, "activity", "status")
            assert status["tables_visible"] and status["client_capture"]
            assert "all projects" in status["scope"] and "backups" in status["scope"]
            assert not run(*project, "activity")["attempts"]
        assert run(*args, *lookup) == view
        enabled = run(*args, "activity", "status")
        for value in ("off", "OFF", " Off ", "0", "false", "no", ""):
            env["COMMONBASIS_ACTIVITY"] = value
            assert json.loads(invoke("activity", "status").stdout) == {**enabled, "client_capture": False}
            assert json.loads(invoke(*lookup).stdout) == view
        env.pop("COMMONBASIS_ACTIVITY")
        recorded = run(*args, "activity")
        assert len(recorded["attempts"]) == 1
        db.executescript("""
            CREATE TRIGGER stop_capture BEFORE INSERT ON simplex_activity
            BEGIN SELECT RAISE(ABORT, 'synthetic failure'); END;
        """)
        warned()
        assert run(*args, "activity") == recorded
        db.execute("DROP TRIGGER stop_capture")
        db.commit()
        assert run(*args, *lookup) == view
        assert not run(*second, "activity")["attempts"]
        # Simulate a previous account in this disposable SQLite database.
        previous = "previous-" + receipt["actor"]
        db.execute("UPDATE simplex_receipt SET actor=? WHERE id=?", (previous, receipt["receipt"]))
        db.commit()
        old = run(*args, "receipt", receipt["receipt"])
        assert old["actor"] == previous
        another = run(*args, *retry)
        assert another["actor"] == receipt["actor"] and another["receipt"] != old["receipt"]
        assert run(*args, "receipt", "--request", receipt["request"]) == another
        read, new, _ = run(*args, "activity")["attempts"][-3:]
        assert read["actor"] == new["actor"] == another["actor"]
        assert read["result"]["actor"] == previous and new["result"]["actor"] == another["actor"]
        assert not new["result"]["already_at_observed_head"]
        db.execute("UPDATE simplex_activity_schema SET checksum='unknown'")
        db.commit()
        run("migrate", "--activity", error="incompatible activity schema")
        assert run(*args, *retry) == another
