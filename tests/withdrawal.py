"""Seed disposable return cases for a reader, and exercise them on both stores."""

import json
from pathlib import Path
import tempfile


CASES = [("north", "421", "shipping"), ("west", "318", "shipping"), ("east", "512", "preview")]


def seed(home, run, name, other_run, other_format):
    project = run("project", "create", name)["id"]
    token = run("--project", project, "destination")["destination"]

    def cli(*args, **kwargs):
        return run("--project", project, "--expect-destination", token, *args, **kwargs)

    items = []

    def add(key, kind, text, scope, source, note, links=(), origin=None, **fields):
        attachment = []
        if origin:
            log = home / "run.log"
            reader = 8 if origin == "318" else 7
            log.write_bytes(f"run={origin} writer=8 reader={reader} format={scope} result=pass\n".encode())
            attachment = ["--retain", log]
        receipt = cli("note", note, "--source", source, "--revision", "8", *attachment)["receipt"]
        claim = dict(id=key, text=text, scope=scope, kind=kind, links=links, **fields)
        items.append(dict(
            project=project, base=len(items), claim=claim, holds=text, reason="Read the report.",
            unknown="Future builds", next="Recheck before cutover.",
            inputs=[dict(receipt=receipt, disposition="incorporated", reason="Checked this scope.")],
            evidence=[dict(source=source, revision="8", passage=text, sha256="auto")],
        ))
        return receipt

    def link(kind, target, revision, reason):
        return dict(kind=kind, target=target, revision=revision, reason=reason)

    requirement = "Build 7 must read build 8 shipping files after rollback."
    add("rollback", "condition", requirement, "shipping", "policy", requirement)
    check = link("checks", "rollback", 1, "Test the reader on files written by the new build.")
    passed = "Build 7 read a build 8 file."
    first = add("lab", "proof", passed, "shipping", "lab/results",
                "Run 318 used the shipping writer and build 7 reader.", [check], origin="318")
    add("audit", "proof", passed, other_format, "audit/digests",
        f"Copied from run {other_run}. Build 7 reopened build 8 {other_format} files.",
        [check], origin=other_run)
    add("rollout", "work", "Skip the repeat if verified before cutover.", "upgrade", "release",
        "Re-run only if no valid shipping result remains.",
        [link("depends_on", "rollback", 1, "Keep downgrade available.")], owner="release")
    add("cache", "work", "Reuse the same-build cache.", "same build", "cache",
        "Build 8 reopens its own files. Discard on downgrade.",
        [link("mentions", "rollback", 1, "Caches are discarded on downgrade.")])
    add("handoff", "work", "Send results.", "operations", "handoff", "Tell support.",
        [link("depends_on", "rollout", 4, "Wait for the rollout.")])
    path = home / "withdrawal.json"
    path.write_text(json.dumps(items), encoding="utf-8")
    saved = cli("publish-set", path, "--digest", cli("preview-set", path)["digest"])["pin"]
    cli("note", "Run 318 used the wrong reader. Disregard all copies.", "--withdraws", first)
    return cli, dict(project=project, destination=token, after=saved)


def exercise(home, run):
    for name, origin, scope in CASES:
        cli, start = seed(home, run, name, origin, scope)
        page = cli("changes", "--after", start["after"])
        event, = page["events"]
        assert event["kind"] == "receipt" and page["next_cursor"] is None
        receipt = event["receipt"]
        trace = ["trace", "--withdrawal", receipt, "--at", page["pin"]]
        result = cli(*trace)
        assert result["pin"] == page["pin"] and result["withdrawal"]["receipt"] == receipt
        assert result["report"]["receipt"] == event["finding"]["relation"]["withdraws"]
        assert result["open_challenges"] == ["lab"] and result["selected_at"] == {}
        assert result["distance"] == {"lab": 0, "rollback": 1, "audit": 2, "cache": 2, "rollout": 2}
        assert result["boundary"] == ["rollout"]
        assert "handoff" in cli("trace", "rollout", "--at", page["pin"])["records"]
        assert {r["from"]: r["link"]["kind"] for r in result["links"]} == {
            "lab": "checks", "audit": "checks", "rollout": "depends_on", "cache": "mentions"}
        audit = result["records"]["audit"]["change"]
        assert audit["claim"]["scope"] == scope
        report = result["input_receipts"][audit["inputs"][0]["receipt"]]
        assert f"run {origin}." in report["finding"]["note"]
        log = cli("evidence", report["receipt"], "--at", page["pin"])["content"]
        assert f"run={origin} " in log and f"format={scope} " in log
        assert ("reader=7 " in log) == (origin != "318")
        first = cli("evidence", result["report"]["receipt"], "--at", page["pin"])["content"]
        assert (first == log) == (origin == "318")
        cli("note", "Recheck the second source too.", "--challenges", report["receipt"])
        assert cli("trace", "--withdrawal", receipt)["records"]["audit"]["challenges"]
        assert cli(*trace) == result
        cli("trace", "--withdrawal", receipt, "--at", start["after"], error="not available")
        cli("trace", "--withdrawal", report["receipt"], error="expected the receipt")


if __name__ == "__main__":
    from operations import binary, client

    folder = Path(tempfile.mkdtemp(prefix="commonbasis-withdrawal-"))
    local = client(folder, binary("debug"))
    print(json.dumps(dict(home=str(folder), backend="local", cases=[
        seed(folder, local, *case)[1] for case in CASES
    ]), indent=2))
