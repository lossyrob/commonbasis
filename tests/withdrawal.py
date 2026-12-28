"""Seed disposable return cases for a reader, and exercise them on both stores."""

import json
from pathlib import Path
import tempfile


CASES = [("north", "421", "shipping"), ("west", "318", "shipping"), ("east", "512", "preview")]


def seed(home, run, name, other_run, other_format, *, summary=False):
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
    if summary:
        # A normal later review selects only a summary without the original bytes.
        add("audit", "proof", passed, other_format, "audit/summary",
            "The audit summary still says passed.", [check])
        path.write_text(json.dumps(items[-1]), encoding="utf-8")
        cli("publish", path, "--digest", cli("preview", path)["digest"])
        saved = cli("view")["pin"]
    cli("note", "Run 318 used the wrong reader. Disregard all copies.", "--withdraws", first)
    return cli, dict(project=project, destination=token, after=saved)


def exercise(home, run):
    for name, origin, scope in CASES:
        summary = scope == "shipping"
        cli, start = seed(home, run, name, origin, scope, summary=summary)
        page = cli("changes", "--after", start["after"])
        event, = page["events"]
        assert event["kind"] == "receipt" and page["next_cursor"] is None
        receipt = event["receipt"]
        # A quiet release page ends at the dependency. The incoming proof
        # and its withdrawal are visible from the prerequisite at this pin.
        returned = cli("revisit", "--source", "release", "--since", start["after"], "--at", page["pin"])
        assert returned["next_after"] is None and returned["total"] == 5
        assert "trace --at PIN -- TARGET" in returned["scope"]
        assert all(row["kind"] in ("claim", "link") for row in returned["items"])
        dependency, = [row for row in returned["items"]
                       if row["claim"] == "rollout" and row.get("relation") == "depends_on"]
        target = cli("trace", "--at", returned["pin"], "--", dependency["target"])
        withdrawn, = [r["receipt"] for record in target["records"].values()
                      for r in record["challenges"] if "withdraws" in r["finding"]["relation"]]
        assert withdrawn == receipt
        trace = ["trace", "--withdrawal", withdrawn, "--at", returned["pin"]]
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
        key = audit["inputs"][0]["receipt"]
        if summary:
            assert result["records"]["audit"]["last_reviewed"] == 7
            cli("evidence", key, "--at", page["pin"], error="evidence_unavailable")
            prior, = result["earlier_inputs"]["audit"]
            assert prior["revision"] == 3
            original, = cli("history", "--after-revision", "2", "--limit", "1",
                            "--at", page["pin"])["revisions"]
            assert prior["inputs"] == original["change"]["inputs"]
            key = prior["inputs"][0]["receipt"]
        else:
            assert "earlier_inputs" not in result
        report = result["input_receipts"][key]
        assert f"run {origin}." in report["finding"]["note"]
        arrival = cli("reports", key, "--at", page["pin"])["reports"][0]["arrival"]
        assert report == {field: arrival[field] for field in ("actor", "run", "finding", "event")}
        log = cli("evidence", key, "--at", page["pin"])["content"]
        assert f"run={origin} " in log and f"format={scope} " in log
        assert ("reader=7 " in log) == (origin != "318")
        first = cli("evidence", result["report"]["receipt"], "--at", page["pin"])["content"]
        assert (first == log) == (origin == "318")
        if first == log:
            # A new reader starts at a checklist that missed the withdrawal.
            # A suggestion lets them recover the same gap without repairing it.
            lookup = ["context", "--source", "rollout/checklist"]
            miss = cli(*lookup)
            assert not miss["matches"] and not miss["reviewed_ids"]
            suggested = cli("relate", receipt, "The audit cites the same run as the lab.",
                            "--source", "rollout/checklist", "--basis", miss["pin"])
            found = cli(*lookup)
            hit, = found["matches"]
            assert hit["via"]["receipt"] == suggested["receipt"]
            assert hit["receipt"] == receipt
            recovered = cli("trace", "--withdrawal", hit["receipt"], "--at", found["pin"])
            assert recovered == dict(result, pin=found["pin"])
            assert cli(*lookup, "--at", miss["pin"]) == miss
            pending = cli("reports", "--pending", "--at", found["pin"])
            assert [r["arrival"]["receipt"] for r in pending["reports"]] == [receipt, suggested["receipt"]]
        cli("note", "Recheck the second source too.", "--challenges", key)
        assert cli("trace", "--withdrawal", receipt)["records"]["audit"]["challenges"]
        assert cli(*trace) == result
        cli("trace", "--withdrawal", receipt, "--at", start["after"], error="not available")
        cli("trace", "--withdrawal", key, error="expected the receipt")
        cli("trace", "--withdrawal", receipt, "--at", f"rev:{start['project']}:6", error="expected a view pin")
        cli("trace", "lab", "--withdrawal", receipt, error="cannot be used")


if __name__ == "__main__":
    from operations import binary, client

    folder = Path(tempfile.mkdtemp(prefix="commonbasis-withdrawal-"))
    local = client(folder, binary("debug"))
    print(json.dumps(dict(home=str(folder), backend="local", cases=[
        seed(folder, local, *case)[1] for case in CASES
    ]), indent=2))
