"""Compare proposed cutovers, then return from the receiving file on either store."""

from copy import deepcopy
from functools import partial
import json


def exercise(home, run, other=None):
    project = run("project", "create", "cutover")["id"]
    destination = run("--project", project, "destination")["destination"]
    args = ["--project", project, "--expect-destination", destination]
    author = partial(run, *args, "--session", "proposer")
    reader = partial(other or run, *args, "--session", "receiving")
    source = "src/return.rs"
    path = (home / "cutover.json").resolve()

    def write(value):
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def publish(base, key, text, links=()):
        note = author("note", text, "--source", "decisions")["receipt"]
        draft = dict(
            project=project, base=base, claim=dict(id=key, kind="condition", text=text,
                                                  scope="cutover", links=links),
            holds="Retain both clients.", reason=text, unknown="Other clients", next="Check builds.",
            inputs=[dict(receipt=note, disposition="incorporated", reason=text)],
            evidence=[dict(source=source, revision=str(base + 1), passage=text, sha256="auto")])
        preview = author("preview", write(draft))
        author("publish", path, "--digest", preview["digest"])
        return note

    publish(0, "retention", "Keep the original database until the second reader returns.")
    publish(1, "context", "An older rehearsal.")
    links = [dict(target="retention", revision=1, kind="depends_on", reason="Allow rollback."),
             dict(target="context", revision=2, kind="mentions", reason="Background only.")]
    decision = publish(2, "two-way", "Lookups are visible from both clients.", links)
    basis = reader("context", "--source", source)["pin"]
    plan = dict(
        basis=basis, source=source, intent="Account for lookups while changing clients.",
        outcomes=[
            dict(id="reverse", change="B sees A.", requires=["store"], claims=["two-way"],
                 check="Compare A's returned digest on B."),
            dict(id="store", change="The store accepts lookups.", check="Match a read locally."),
            dict(id="forward", change="A sees B.", requires=["store"], check="Match B on A."),
            dict(id="interval", change="The intervening lookup is recorded.",
                 check="Match the caller output during the switch, including older clients.")],
        uses=[dict(consumer="local", needs=["store"]),
              dict(consumer="both", needs=["forward", "reverse"]),
              dict(consumer="audit", needs=["interval", "forward", "reverse"])],
        proposals=[dict(id="upgraded", offers=["store", "forward", "reverse", "interval"]),
                   dict(id="rolling", offers=["store", "forward", "reverse"])])

    projected = author("reconcile", write(plan))
    local = projected["consumers"]["local"]
    assert local["unproven"] == ["store"] and not local["unmapped_dependencies"]
    both = projected["consumers"]["both"]
    assert both["needs"] == ["forward", "reverse", "store"]
    assert both["missing_from"] == {"upgraded": [], "rolling": []}
    assert projected["consumers"]["audit"]["missing_from"] == {"upgraded": [], "rolling": ["interval"]}
    assert both["unmapped_dependencies"] == ["retention"]
    check = projected["suggested_checks"]["retention"]
    assert check["consumers"] == ["audit", "both"] and check["revision"] == 1
    assert "original database" in check["question"] and check["recorded_next"] == "Check builds."
    assert projected["other_source_claims"] == ["context", "retention"]
    assert projected["pin"] == basis and not projected["results_through"]

    def result(key, revision, state="observed", **kw):
        return dict(outcome=key, source="release/log", revision=revision, state=state,
                    by="release owner", reason="See the dated cutover entry.", **kw)

    plan["results"] = [result("store", "00:01"), result("forward", "00:02"),
                       result("reverse", "00:03", "deferred"),
                       result("reverse", "00:04", replaces=3)]
    assert author("reconcile", write(plan), "--results-through", "0") == projected
    sent = author("note", "Proposed cutover and return", "--source", source, "--revision", "v1",
                  "--basis", basis, "--retain", path)["receipt"]
    path.unlink()
    # The receiving side only has the file name and an independent client.
    found = reader("context", "--source", source)
    hit, = found["matches"]
    assert hit["receipt"] == sent
    at = ["--at", found["pin"]]
    read = ["reconcile", "--receipt", hit["receipt"]]

    def prefix(n):
        return reader(*read, *at, "--results-through", str(n))

    partial_read, wait, final = [prefix(n) for n in (2, 3, 4)]
    assert partial_read["pin"] == wait["pin"] == final["pin"] == found["pin"]
    assert len({r["prefix_sha256"] for r in (partial_read, wait, final)}) == 3
    assert partial_read["consumers"]["local"] == wait["consumers"]["local"] == final["consumers"]["local"]
    assert not partial_read["consumers"]["local"]["unproven"]
    assert partial_read["consumers"]["both"]["unproven"] == ["reverse"]
    assert "reverse" not in partial_read["consumers"]["both"]["latest"]
    assert "00:03" not in json.dumps(partial_read)
    assert wait["consumers"]["both"]["latest"]["reverse"] == 3
    assert wait["plan"]["results"][2]["by"] == "release owner"
    assert wait["consumers"]["both"]["unproven"] == ["reverse"]
    assert not final["consumers"]["both"]["unproven"]
    assert final["consumers"]["audit"]["unproven"] == ["interval"]
    assert reader(*read) == final

    attempts = reader("activity", "--receipt", sent)["attempts"]
    result_read = attempts[-1]
    assert result_read["operation"] == "reconcile" and result_read["pin"] == found["pin"]
    assert "two-way" in result_read["result"]["claims"]
    assert result_read["result"]["prefix_sha256"] == final["prefix_sha256"]
    assert "release/log" not in json.dumps(result_read)
    reader(*read, "--at", basis, error="not available")
    reader(*read, "--results-through", "5", error="beyond supplied history")
    reader(*read, "--at", "rev:" + project + ":3", error="revision pin")
    reader("reconcile", "--receipt", decision, error="no pinned bytes")

    # Revisit just the affected use when new reviewed and unreviewed evidence arrives.
    author("note", "B used the old build.", "--challenges", decision)
    challenged = reader(*read)
    assert challenged["consumers"]["both"]["reconsider"] == ["two-way"]
    assert challenged["consumers"]["local"] == final["consumers"]["local"]
    publish(3, "retention", "Keep the original until the next release.")
    withdrawn = author("note", "Replace this plan.", "--withdraws", sent)["receipt"]
    changed = reader(*read)
    assert [e["receipt"] for e in changed["thread"]] == [sent, withdrawn]
    assert changed["thread"][-1]["relation"] == {"withdraws": sent}
    assert changed["original"]["retention"]["last_reviewed"] == 1
    assert changed["records"]["retention"]["last_reviewed"] == 4
    assert changed["consumers"]["both"]["reconsider"] == ["retention", "two-way"]
    assert reader(*read, *at) == final
    assert reader(*read)["pin"] == changed["pin"]

    # Same end checks, same caller evidence. Only the intervening client's
    # ability to record this exact lookup differs. These are supplied judgments.
    variants = []
    for state, version, why in [
        ("observed", "upgraded", "Captured attempt matches the caller output."),
        ("contradicted", "older", "Build predates capture. The caller ran the lookup."),
        ("unknown", "missing", "Caller evidence unavailable. Capture history silent."),
    ]:
        variant = deepcopy(plan)
        variant["results"].insert(1, result("interval", "00:01:30"))
        variant["results"][1].update(source="caller/17", revision=version, state=state, reason=why)
        variant["results"][-1].update(replaces=4)
        returned = author("reconcile", write(variant), "--at", basis)
        variants.append(returned)
        assert returned["consumers"]["both"] == final["consumers"]["both"] | {
            "latest": {"store": 1, "forward": 3, "reverse": 5}}
        audit = returned["consumers"]["audit"]
        assert audit["unproven"] == ([] if state == "observed" else ["interval"])
        assert returned["plan"]["results"][audit["latest"]["interval"] - 1]["state"] == state
    assert len({row["prefix_sha256"] for row in variants}) == 3

    # Two calls can return identical bytes on different clients. Their
    # capture results can both be true. Do not supersede one with the other.
    paired = deepcopy(plan)
    paired["outcomes"].append(dict(id="older-call", change="The older call is recorded.",
                                   check="Compare caller/18 and its matching capture."))
    paired["uses"].append(dict(consumer="older-audit", needs=["older-call", "forward", "reverse"]))
    paired["results"].extend([
        dict(variants[0]["plan"]["results"][1]),
        dict(variants[1]["plan"]["results"][1], outcome="older-call", source="caller/18")])
    pair = author("reconcile", write(paired), "--at", basis)["consumers"]
    assert not pair["audit"]["unproven"] and pair["audit"]["latest"]["interval"] == 5
    assert pair["older-audit"]["unproven"] == ["older-call"]
    assert pair["older-audit"]["latest"]["older-call"] == 6
    assert pair["both"] == final["consumers"]["both"]

    def reject(term, edit):
        bad = deepcopy(plan)
        edit(bad)
        author("reconcile", write(bad), error=term)

    reject("duplicate plan entry", lambda p: p["uses"].append(p["uses"][0]))
    reject("256 bytes", lambda p: p["outcomes"][1].update(id="x" * 257))
    reject("256 bytes", lambda p: p["proposals"][0].update(id="long" * 1024))
    reject("256 bytes", lambda p: p["uses"][1].update(consumer="é" * 129))
    reject("256 bytes", lambda p: p["outcomes"][0].update(claims=["x" * 257]))

    def many_uses(p):
        p["uses"] = [dict(consumer=str(n), needs=["reverse", "forward", "interval"])
                     for n in range(13000)]

    reject("split this comparison", many_uses)
    # A small matrix with a dense prerequisite graph must also stop at the
    # visit limit. The comparison has only 500 * 40 * 2 = 40,000 cells.
    def repeated_edges(p):
        p["results"] = []
        p["outcomes"] = [dict(id=str(i), change="Change", check="Check",
                              requires=list(map(str, range(i)))) for i in range(40)]
        p["uses"] = [dict(consumer=str(n), needs=["39"]) for n in range(500)]
        p["proposals"] = [dict(id=name, offers=[]) for name in ("A", "B")]

    reject("fewer dependency references", repeated_edges)
    reject("cyclic", lambda p: p["outcomes"][1].update(requires=["reverse"]))
    reject("unknown outcome", lambda p: p["proposals"][1]["offers"].append("absent"))
    reject("unknown claim", lambda p: p["outcomes"][0].update(claims=["other"]))
    reject("must explicitly replace", lambda p: p["results"][3].update(replaces=2))
    reject("invalid view pin", lambda p: p.update(basis="at:" + project + ":0:6"))
    foreign = run("project", "create", "foreign")["id"]
    reject("different project", lambda p: p.update(basis="at:" + foreign + ":0:0"))
    author("reconcile", write(plan), "--at", "at:" + project + ":0:0", error="later than return")
    plan["results"].append(result("reverse", "00:05", "contradicted", replaces=4))
    assert author("reconcile", write(plan))["consumers"]["both"]["unproven"] == ["reverse"]
