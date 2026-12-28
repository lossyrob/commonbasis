"""Measure discovery in a disposable SQLite project. Pass a standalone release binary."""

import json
from pathlib import Path
import sqlite3
import statistics
import sys
import tempfile
import uuid

from workstream_cost import client, sizes


def measure(home, exe):
    call, run, select = client(home, exe, None, None)
    project = run("project", "create", "discovery")["id"]
    select(project)
    db = home / "simplex.sqlite"
    # One real question, suggestion and selected decision. Add only unrelated
    # receipt rows in bulk so fixture setup doesn't dominate the measurement.
    a = run("note", "Check the deployment scope", "--source", "handoff")
    run("relate", a["receipt"], "Compare with the rollout plan", "--topic", "subject-integration")
    path = home / "decision.json"
    text = "Local integration requires two reviews"
    path.write_text(json.dumps(dict(
        project=project, base=0, claim=dict(id="subject-integration", text=text, scope="prototype"),
        inputs=[dict(receipt=a["receipt"], disposition="incorporated", reason="Local scope")],
        reason="The deployment is separate", holds=text, unknown="Review owner", next="Ask the lead",
        evidence=[dict(source="local", revision="1", passage=text, sha256="auto")],
    )), encoding="utf-8")
    run("publish", path, "--digest", run("preview", path)["digest"])
    original = run("discover", "local integration")
    assert original["items"][0]["claim"] == "subject-integration"
    previous = 0
    for count in (0, 1000, 10000):
        if count:
            with sqlite3.connect(db) as conn:
                conn.executemany(
                    """INSERT INTO simplex_receipt(project_id,id,event,actor,request_id,run_id,
                       client_build,finding,received_under) VALUES(?,?,?,'fixture',?,'seed','seed',?,1)""",
                    ((project, str(uuid.uuid4()), i + 3, str(uuid.uuid4()),
                      json.dumps({"note": "Unrelated measurement", "source": f"file/{i}"}))
                     for i in range(previous + 1, count + 1)))
                conn.execute("UPDATE simplex_project SET last_event=? WHERE id=?", (count + 3, project))
            conn.close()
        previous = count
        for label, question in [("sparse", "local integration"), ("broad", "measurement")]:
            args = ["discover", question]
            expected = run(*args)
            assert expected["total"] == (original["total"] if label == "sparse" else count)
            before, _ = sizes(None, None, db)
            times = []
            for _ in range(5):
                data, ms = call(*args, capture=True)
                assert json.loads(data) == expected
                times.append(ms)
            after, _ = sizes(None, None, db)
            print(json.dumps(dict(extra=count, query=label, median_ms=statistics.median(times),
                                  bytes=len(data), detail_bytes_for_five=after-before, calls_ms=times)))
        assert run("discover", "local integration", "--at", original["pin"]) == original


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        measure(Path(tmp) / "home", Path(sys.argv[1]).resolve(strict=True))
