"""Read, compose, change meaning and rebuild through the packed and native paths."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import basis
from test_support import launcher


def grant(host, directory, generation):
    return dict(directory=directory, project=host.project, destination=host.destination,
                actor=host.head()["actor"], generation=generation, audience="team", grant="example",
                author=True, queries={"guide": dict(scope=launcher(), sql="SELECT event FROM events LIMIT 1")})


def question():
    return dict(sql="""SELECT b.event, e.receipt, k.kind FROM bindings b
        JOIN events e ON e.receipt=b.target JOIN knowledge k ON e.event=k.event
        JOIN temp.published p ON p.target=b.event
        WHERE b.name=:name AND b.part=:part ORDER BY b.event""",
                definitions={"published": "SELECT DISTINCT target FROM inputs"},
                params={"name": "launcher", "part": "use:guide"}, key=["event"])


def verify(host, home, call, write):
    with TemporaryDirectory(dir=home) as directory:
        view = Path(directory) / "grant.json"
        config = grant(host, directory, "original")
        view.write_bytes(basis.encode(config))
        call("read", "query", error=True, **question())
        call("submit", "query", error=True, view=view, **question())
        call("read", "query", error=True, view=view, sql="SELECT * FROM _state")
        result = call("read", "query", view=view, save=True, **question())
        assert not result["gaps"] and len(result["matches"]) == 1, result
        row, = result["matches"]
        original = host.inputs("launcher")["manifest"]["parts"]["use:guide"]
        assert row["receipt"] == original["receipt"]
        pin = result["at"]
        detail = call("read", "inspect-event", view=view, at=pin, event=row["event"])
        assert json.loads(detail["event"]["finding"]["note"].split("\n", 1)[1])["kind"] == "manifest"
        editions = call("read", "query", view=view, sql="SELECT DISTINCT edition FROM editions ORDER BY edition")
        assert [r["edition"] for r in editions["matches"]] == list("abcde"), editions
        changed = dict(question(), params={"name": "launcher", "part": "model"})
        other = call("read", "query", view=view, proof="guide", before=result["reading"], **changed)
        assert other["changes"]["meaning"]["changed"] == [[row["event"]]]
        assert not other["changes"]["evidence"]["changed"]
        assert other["support"]["uses"]["windows"]["goal"]["impact"] == "survives"
        # A workstream-shaped quote in a reply must agree with native classification.
        action = dict(kind="proposal", intent="Check", checks=[
            dict(id="a", consumer="team", outcome="verify", verify="compare")])
        quote = "commonbasis:workstream:v1\n" + json.dumps(dict(by="tester", reason="reply", action=action))
        ordinary = host.leave("New reader boundary.")["receipt"]
        reply = write("note", quote, "--challenges", ordinary, "--basis", pin,
                      "--source", "reply-only", "--revision", "v1")
        fresh = call("read", "query", view=view, before=result["reading"], **question())
        assert fresh["at"] != pin and fresh["cost"]["passes"][0]["decoded"] == 2
        native = host.native("workstream", "--source", "reply-only", "--at", fresh["at"])
        assert not native["entries"] and not native["invalid"]
        quoted = call("read", "query", view=view, sql="SELECT r.event,w.action FROM replies r "
                      "LEFT JOIN entries w USING(event) WHERE r.event=:event", params={"event": reply["event"]})
        assert not quoted["gaps"] and quoted["matches"] == [dict(event=reply["event"], action=None)]
        old = call("read", "replay", view=view, reading=result["reading"])
        assert old["historical"] and old["chain"] == result["chain"] and old["matches"] == [row]
        call("read", "focus", view=view, query=question(), error=True)
        config["focus"] = {}
        view.write_bytes(basis.encode(config))
        choices = call("read", "orient", view=view, clue="guide")
        assert choices["questions"][0]["name"] == "guide"
        short = call("read", "focus", view=view, query=question())
        assert short["rows"] == 1 and short["at"] == fresh["at"]
        branch = call("read", "expand", view=view, before=short["ref"], query=question(), limit=1)
        assert branch["rows"] == [row]
        family = call("read", "trace", receipt=ordinary)
        assert any(r["receipt"] == ordinary for r in family["records"])
        config["author"] = False
        view.write_bytes(basis.encode(config))
        call("read", "replay", error=True, view=view, reading=result["reading"])


def restored(host):
    with TemporaryDirectory() as directory, patch.object(host, "view", grant(host, directory, "copy")):
        result = basis.handle(host, "read", dict(op="query", **question()))
        assert len(result["matches"]) == 5 and result["gaps"], result
        assert result["matches"][-1]["receipt"] == result["matches"][0]["receipt"] or (
            result["matches"][-1]["receipt"] ==
            host.inputs("launcher")["manifest"]["parts"]["use:guide"]["receipt"])
        assert result["cost"]["passes"][0]["rebuild"]
        assert result["matches"] == basis.handle(host, "read", dict(op="query", **question()))["matches"]
