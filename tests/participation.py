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
    first, retry = maintainer("activity", "--operation-filter", "inspect")["attempts"]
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
