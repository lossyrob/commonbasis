"""Exercise the packed catalog, guarded review and owner return in disposable stores."""
import argparse
from contextlib import nullcontext
from copy import copy
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

from focus_cost import basis, client, disposable_server, fill, packed, size, upkeep, OBJECTION
from stewardship_case import START, ORIGINAL, READING, seed, publish, approve, preview, registration
from upkeep_case import refuses
import stewardship as d


REPORT = dict(date=START, authority="waiver owners", source="notice/4", revision="1",
              passage="Timing disputed. The citation needs checking.")
MSG = dict(survives="The second drill remains a candidate.", uncertainty="Scope of the first drill.",
           check="Check the first citation against the original log.")


def measure(host, role, command):
    before = host.cost.copy()
    start = monotonic()
    result = basis.handle(host, role, command)
    after = monotonic()
    data = dict(role=role, op=command["op"], sent=size(command), received=size(result),
                ms=round(1000*(after-start)), **{k: v-before[k] for k, v in host.cost.items()})
    print(json.dumps(data), flush=True)
    return result


def reuse(host, program, old, legacy):
    second = copy(host)
    second.reporter = "second team"
    first = packed(program, host, dict(op="contribute", record=ORIGINAL), "contribute")["receipt"]
    interpretation = dict(ORIGINAL, refs=[first], **READING)
    subject = packed(program, host, dict(op="contribute", record=interpretation), "contribute")["receipt"]
    clue = {"execution": ORIGINAL["execution"]}
    trace = measure(second, "read", dict(op="trace", **clue))
    assert trace == packed(program, second, dict(op="trace", **clue))
    assert [r["receipt"] for r in trace["records"]] == [first, subject]
    question = dict(proposition="Startup precedes confirmed isolation.")
    args = dict(op="extend", receipt=subject, at=trace["at"], changes=question, aliases=["wall"])
    delta = packed(program, second, args)
    assert {"execution", "passage", "revision", "source", "rivals"} <= set(delta["inherited"])
    assert delta["record"]["refs"] == [subject, first]
    original = dict(op="draft", record=dict(interpretation, kind="refinement", previous=subject,
                                             refs=[subject, first], subjects=["startup", "wall"], **question))
    if legacy:
        earlier = copy(second)
        earlier.base = [str(old), *second.base[1:]]
        found = packed(legacy, earlier, dict(op="discover", **clue))
        assert [r["receipt"] for r in found["records"]] == [first, subject]
        prior = packed(legacy, earlier, original)
        assert prior["record"] == delta["record"]
        print("Equal discovery and draft, earlier / D bytes",
              size(dict(op="discover", **clue))+size(found)+size(original)+size(prior),
              size(dict(op="trace", **clue))+size(trace)+size(args)+size(delta),
              "draft input bytes", size(original), size(args), flush=True)
    saved = measure(second, "contribute", dict(args, confirm=delta["confirm"]))
    assert saved["delivery"] == "received"
    at = second.head()["pin"]
    again = packed(program, second, dict(args, at=at), "contribute")
    assert again["delivery"] == "already_present" and second.head()["pin"] == at
    found = packed(program, host, dict(op="trace", subject="wall"))
    assert {r["receipt"] for r in found["records"]} == {first, subject, saved["receipt"]}


def return_path(host, case, pub, program):
    opts = dict(use="waiver", current=host.stewardship["uses"]["waiver"]["binding"],
                selection=dict(case["selector"], review=pub["revision"]))
    args = dict(op="return-use", **opts)
    draft = measure(host, "use", args)
    assert draft == packed(program, host, args, "use")
    assert not draft["hold"]
    assert draft["checked"] is None and draft["disposition"]["effective"]
    report = dict(op="log-return", **opts, previous=draft["previous"], draft=draft["draft"],
                  message=MSG, report=REPORT)
    actor = host.stewardship["actor"]
    original, head, dispatch = d.revisit, host.head, host.dispatch
    switched = False

    def revisit(*args, **kwargs):
        nonlocal switched
        result = original(*args, **kwargs)
        switched = True
        return result

    def change_account(at=None):
        current = head(at)
        return dict(current, actor="replacement") if switched and at is None else current

    with patch.object(d, "revisit", revisit), patch.object(host, "head", change_account), \
            patch.object(host, "dispatch") as attempted:
        refuses(basis.handle, host, "use", report)
        assert switched and not attempted.called

    def check_ticket(note, **kwargs):
        # Once approved, dispatch must not choose another identity.
        with patch.object(host, "head", side_effect=AssertionError("unbound ticket")):
            return dispatch(note, **kwargs)

    with patch.object(host, "dispatch", check_ticket):
        receipt = measure(host, "use", report)
    assert json.loads((host.journal / receipt["request"]).read_bytes())["actor"] == actor
    assert receipt["delivery"] == "received" and not receipt["missed"] and not receipt["recheck"]
    refuses(basis.handle, host, "use", report)
    # Controlled reports only. Neither the response nor the effect is observed owner behavior.
    for kind, extra in (("response", dict(answer="changed", reason="Qualified the first citation.")),
                        ("effect", dict(outcome="changed", reason="Observed in the fixture checklist."))):
        step = dict(REPORT, previous=receipt["receipt"], use="waiver", kind=kind, **extra)
        receipt = measure(host, "use", dict(op="record-use", current=opts["current"], record=step))
        assert receipt["delivery"] == "received"
    pin = host.head()["pin"]
    quiet = measure(host, "use", args)
    assert quiet["hold"] and quiet["repeat"] and not quiet["changed"] and host.head()["pin"] == pin
    print("Controlled catalog return through response and effect",
          "stored outbox bytes", sum(p.stat().st_size for p in host.journal.iterdir()
                                     if p.is_file() and (len(p.name) == 36 or p.name.startswith("rule-"))),
          flush=True)


def old_edit(host, old, pub, selector):
    prior = copy(host)
    prior.base = [str(old), *host.base[1:]]
    change = dict(pub["change"], holds="Ordinary old review", base=int(host.head()["pin"].split(":")[2]))
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"legacy.json"
        path.write_bytes(basis.encode(change))
        native = prior.native("preview", str(path))
        row = prior.native("publish", str(path), "--digest", native["digest"])
        assert row["revision"] > pub["revision"]
    assert not d.standing(host, **selector)["effective"]
    assert not d.standing(host, **selector, review=pub["revision"])["effective"]


def catalog(host, program, old, legacy):
    case = seed(host)
    selector = case["selector"]
    before = preview(host, case)
    host.leave("Unrelated report after preview.")
    refuses(approve, host, before)
    assert not d.standing(host, **selector)["effective"]
    native = host.native
    for lose in (False, True):
        prepared = measure(host, "maintain", dict(op="rule", **case["review"]))

        def race(*a, **kw):
            if a[0] == "publish" and not lose:
                host.leave("Unrelated between the last host check and native publication.")
            value = native(*a, **kw)
            if a[0] == "publish" and lose:
                raise InterruptedError("lost publication reply")
            return value
        with patch.object(host, "native", race):
            result = approve(host, prepared)
        assert result["delivery"] == "unknown"
        host.leave("Advance the head before reconciliation.")
        recovered = packed(program, host, dict(op="recover-rule", request=result["request"]), "maintain")
        assert recovered["delivery"] == ("published" if lose else "not_published")
    pub = recovered["publication"]
    assert pub["revision"] == 1 and pub["change"]["inputs"][0]["receipt"] == case["accepted"]
    assert recovered == d.recover(host, request=pub["request"])
    chosen = host.head()["pin"]
    current = packed(program, host, dict(op="standing", **selector))
    assert current["effective"] and len(current["terms"]["accounts"]) == 4
    assert not d.standing(host, **dict(selector, use="control"))["effective"]
    if legacy:
        earlier = copy(host)
        earlier.base = [str(old), *host.base[1:]]
        earlier.use_id = earlier.stewardship = None
        earlier.view = None
        prior = packed(legacy, earlier, dict(op="discover", receipt=case["anchor"]))
        assert prior["gaps"] == ["competing successors"] and prior["forks"]
    grant = host.stewardship["uses"]["waiver"]
    with patch.dict(grant, mandates=grant["mandates"]*2):
        assert not d.standing(host, **selector)["effective"]
        refuses(preview, host, case)
    with patch.object(upkeep, "clock", return_value="2099-01-01T00:00:01Z"):
        assert "expired" in d.standing(host, **selector)["reasons"]
    with patch.dict(host.stewardship, generation="another"):
        assert not d.standing(host, **selector)["effective"]
    ranked = packed(program, host, dict(op="agenda", subjects=["waiver"]), "maintain")
    assert [r["use"] for r in ranked["items"]] == ["control", "waiver"] and not ranked["errors"]
    return_path(host, case, pub, program)
    publish(host, case, "withdraw")
    assert d.standing(host, **selector)["reasons"] == ["withdrawn"]
    assert d.standing(host, at=chosen, **selector)["effective"]
    pub = publish(host, case)
    old_edit(host, old, pub, selector)
    print("Guarded rollback, lost reply, distinct authority, historical withdrawal, old writer verified",
          host.base[2], flush=True)


def mention(host, old):
    case = seed(host)
    publish(host, case)
    pin = host.head()["pin"]
    selector = case["selector"]
    host.native("rebuild-catalog")
    prior = copy(host)
    prior.base = [str(old), *host.base[1:]]
    identity = upkeep.execution_id(ORIGINAL["execution"])
    row = prior.leave("Ordinary note, no subject link.", "other/source", identity)
    assert row["delivery"] == "received"
    now = host.head()["pin"]

    def verify():
        hits = d.trace(host, execution=ORIGINAL["execution"], at=now)
        hit, = [r for r in hits["records"] if r["receipt"] == row["receipt"]]
        assert hit["matched"] == ["mention:" + identity]
        assert not d.standing(host, **selector)["effective"]
        earlier = d.standing(host, at=pin, **selector)
        assert earlier["effective"] and earlier["historical"]

    verify()
    prior.native("rebuild-catalog")
    for reader in (prior, host):
        assert {"kind": "coverage"} in d.trace(reader, execution=ORIGINAL["execution"])["causes"]
        assert not d.standing(reader, **selector)["effective"]
    host.native("rebuild-catalog")
    verify()
    assert host.head()["pin"] == now
    assert prior.read(now, ["word:ordinary"])["reports"][0]["receipt"] == row["receipt"]
    print("Revision-only lead in old writer tail and rebuilt catalog. Old index refused.", flush=True)


def contrary(host):
    case = seed(host)
    proposed = preview(host, case)
    native = host.native

    def intervene(*args, **kw):
        if args[0] == "publish":
            row = upkeep.contribute(host, dict(OBJECTION, subjects=["other-name"], conditions=["different"]))
            assert row["delivery"] == "received"
        return native(*args, **kw)

    with patch.object(host, "native", intervene):
        pending = approve(host, proposed)
    assert pending["delivery"] == "unknown"
    assert d.recover(host, request=pending["request"])["delivery"] == "not_published"
    assert not native("history")["revisions"]
    refuses(preview, host, case)
    print("Differently named non-reply inside approval window left zero publications", host.base[2], flush=True)


def move(host, program):
    from focus_cost import QUERY, recovery
    host.use_id = "waiver"
    reg = dict(registration("waiver", None), refs=[])
    grant = dict(binding=upkeep.binding(reg), audience="team", mandates=[], executions=[ORIGINAL["execution"]])
    host.stewardship = dict(project=host.project, destination=host.destination, actor=host.head()["actor"],
                            audience="team", generation="original", uses={"waiver": grant})
    grant["registration"] = packed(program, host, dict(op="record-use", record=reg), "use")["receipt"]

    def draft():
        return packed(program, host, dict(op="return-use", use=host.use_id, current=grant["binding"]), "use")

    def deliver(state):
        assert not state["hold"]
        r = packed(program, host, dict(op="log-return", use=host.use_id, current=grant["binding"],
                                     previous=state["previous"], draft=state["draft"],
                                     report=REPORT, message=MSG), "use")
        assert r["delivery"] == "received"
        return r["receipt"]

    initial = draft()
    assert not initial["evidence"]
    # An independently authorized investigator can use the same history.
    # The alternative spelling in the finding maps to the same control.
    investigator = copy(host)
    directory = host.journal / "checked"
    directory.mkdir(mode=0o700)
    scope = recovery("independent")
    scope["conditions"]["other"] = scope["conditions"]["isolation"]
    investigator.view = dict(directory=str(directory), project=host.project, destination=host.destination,
                             actor=host.head()["actor"], audience="team", grant="read",
                             generation="original", focus={}, author=True,
                             queries={"west": dict(sql=QUERY["sql"], params=QUERY["params"], scope=scope)})
    empty = packed(program, investigator, dict(op="focus", query=QUERY, at=initial["at"]))
    assert empty["rows"] == 0 and not empty["incomplete"]
    move = dict(reg, previous=deliver(initial), owner="replacement", route="new-desk")
    new = packed(program, host, dict(op="record-use", record=move), "use")
    packed(program, host, dict(op="return-use", use=host.use_id, current=grant["binding"]), "use", error=True)
    grant["binding"] = upkeep.binding(move)
    grant["registration"] = new["receipt"]
    after_move = draft()
    assert after_move["changed"] == ["recipient"] and not after_move["evidence"]
    moved = packed(program, investigator, dict(op="refresh-focus", before=empty["ref"],
                                               query=QUERY, at=after_move["at"]))
    assert moved["rows"] == 0 and moved["obligations"] == empty["obligations"]
    deliver(after_move)
    assert draft()["repeat"]
    changed = upkeep.contribute(host, dict(OBJECTION, subjects=["alternate-name"], conditions=["other"]))
    after_evidence = draft()
    assert after_evidence["changed"] == ["evidence"] and changed["receipt"] in after_evidence["evidence"]
    assert after_evidence["causes"] == [dict(kind="objection", receipt=changed["receipt"])]
    checked = packed(program, investigator, dict(op="refresh-focus", before=moved["ref"],
                                                 query=QUERY, at=after_evidence["at"]))
    impacts = checked["obligations"]
    assert checked["rows"] == 1 and "retire" in impacts["survives"]["goal"]
    assert ["waiver", "first"] in impacts["lost_last"]["citation"]
    assert ["waiver", "second"] in impacts["survives"]["citation"]
    opened = packed(program, investigator, dict(op="expand", before=checked["ref"], query=QUERY,
                    uses=["waiver"], reference=dict(use="waiver", event=changed["event"])))
    ref = opened["reference"]
    assert ref["original"]["execution"] == ORIGINAL["execution"] and "sql" not in ref
    assert host.view is None
    verified = packed(program, host, dict(op="verify-reference", reference=ref))
    assert verified["passage"] == OBJECTION["passage"]
    altered = dict(ref, original=dict(ref["original"], revision="v2"))
    packed(program, host, dict(op="verify-reference", reference=altered), error=True)
    deliver(after_evidence)
    at = host.head()["pin"]
    quiet = draft()
    assert quiet["hold"] and quiet["repeat"] and not quiet["changed"] and host.head()["pin"] == at
    final = packed(program, investigator, dict(op="refresh-focus", before=checked["ref"], query=QUERY))
    assert final["obligations"] == impacts and host.head()["pin"] == at
    print("Empty use moved, execution-only objection surfaced, no additional interruption due", flush=True)


def scaling(host, server, count, refs):
    fill(host.journal / "simplex.sqlite", server[0] if server else None, host.project, 0, count)
    assert host.native("rebuild-catalog")["covered"] == count
    case = seed(host)
    row = publish(host, case)
    before = host.cost.copy()
    start = monotonic()
    state = d.standing(host, **case["selector"], review=row["revision"])
    assert state["effective"]
    counters = {k: v-before[k] for k, v in host.cost.items()}
    for k, v in counters.items():
        assert v <= 2*refs.setdefault(k, v), (count, counters, refs)
    print("Standing", count, counters, "ms", round((monotonic()-start)*1000), flush=True)


def run(root, server, args):
    old, exe = (p.resolve(strict=True) for p in (args.old, args.client))
    program = root / "reader.pyz"
    basis.pack(program)
    legacy = None
    if args.older_reader:
        legacy = root / "legacy.pyz"
        subprocess.run([sys.executable, "-B", args.older_reader, "pack", legacy], check=True)
    measurements = {}
    tasks = ["reuse", "catalog", "mention", "contrary", "move"]
    if args.scale:
        tasks += [1000, 10000, 100000]
    for task in tasks:
        home = root / str(task)
        env = dict(SIMPLEX_HOME=str(home))
        if server:
            env.update(SIMPLEX_PG_PASSWORD=server[1]["SIMPLEX_PG_PASSWORD"])
        with patch.dict(os.environ, env):
            _, run, _ = client(home, exe, server, "postgres")
            run("migrate")
            project = run("project", "create", "test-" + str(task))["id"]
            dest = run("--project", project, "destination")["destination"]
            host = basis.Host(exe, "case" if server else "local", project, dest, journal=home, reporter="case")
            if task == "reuse":
                reuse(host, program, old, legacy)
            elif task == "catalog":
                catalog(host, program, old, legacy)
            elif task == "mention":
                mention(host, old)
            elif task == "contrary":
                contrary(host)
            elif task == "move":
                move(host, program)
            else:
                scaling(host, server, task, measurements)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("client", type=Path)
    parser.add_argument("--older-reader", type=Path)
    parser.add_argument("--scale", action="store_true")
    parser.add_argument("--postgres", action="store_true")
    args = parser.parse_args()
    with (disposable_server() if args.postgres else nullcontext()) as server, TemporaryDirectory() as root:
        run(Path(root), server, args)
