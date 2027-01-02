"""Try one participation handoff with a trusted client and a fresh, disposable local store."""
import argparse
from functools import partial
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from consultation_case import basis, client, invoke, lose_reply, register, settings, setup, stdio
from participate_guard import checksum


REPO = "example/orders"
ISSUE = "https://github.com/" + REPO + "/issues/"
QUESTION = "Can we skip the clean startup check?"
REPORT = "The overnight job started the worker successfully."
USE = "Check whether the overnight run covers clean startup."
REPLY = "Was the cache empty?"
UPDATE = "Only a warm restart ran. It reused yesterday's cache."


def contribute(program, profile, send, reader):
    draft = dict(op="preview", words=REPORT, source="ops/overnight.log#startup", revision="r7")
    assert reader(draft, error=True)["hold"]
    submit = send(draft)["submit"]
    lose_reply(program, profile, submit)
    retry = send(draft)
    assert "submit" not in retry and retry["recover"]["request"] == submit["request"]
    found = send(retry["recover"])
    assert found["delivery"] == "received" and send(retry["recover"]) == found
    assert send(draft)["repeats"] == [found["receipt"]]
    assert not invoke(program, profile, flag="--pending")["pending"]
    print("Recovered the original sentence after losing its reply. One receipt.", flush=True)
    return found["receipt"]


def file_pages(reader, native, original):
    path = "ops/overnight.log#startup"
    for revision in range(8, 14):
        native("note", "Scheduled run.", "--source", path, "--revision", "r"+str(revision))
    native("note", "Different section.", "--source", "ops/overnight.log#other", "--revision", "r7")
    request = dict(op="consult", question="What did this check cover?", work=dict(file=path, revision="r7"))
    first = reader(request)
    route, = first["work"]["routes"]
    assert route["source"] == path and first["work"]["requested"] == request["work"]
    assert route["direct"][0] == dict(receipt=original, revision="r7", withdrawn=False)
    more, = [r for r in first["reads"] if r["op"] == "work-context"]
    native("note", "Later run.", "--source", path, "--revision", "r14")
    assert reader(dict(more, cursor=dict(more["cursor"], source="other")), error=True)["hold"]
    page = reader(more)
    assert page["at"] == first["at"] != page["later"]
    assert [r["revision"] for r in route["direct"] + page["route"]["direct"]] == [
        "r7", "r8", "r9", "r10", "r11", "r12", "r13"]


def exercise(root, reader, native, original):
    # The maintainer saves two suggested uses. A separate note matches the URL literally.
    clean = native("relate", original, USE, "--source", "issue/7")["receipt"]
    warm = native("relate", original, "Check recovery with existing state.", "--source", ISSUE+"8")["receipt"]
    challenge = native("note", REPLY, "--challenges", clean)["receipt"]
    other = native("note", "The issue was assigned.", "--source", ISSUE+"7")["receipt"]
    literal = reader(dict(op="locate", source=ISSUE+"7"))
    assert [m["receipt"] for m in literal["matches"]] == [other]
    assert not reader(dict(op="locate", source="issue/7"))["matches"]
    for source in (ISSUE+"7", "issue/8"):
        assert "margin_notes" not in native("context", "--source", source, "--at", literal["at"])

    request = dict(op="consult", question=QUESTION, work=dict(issue=ISSUE+"7"))
    first = reader(request)
    assert not first["gaps"] and first["at"] == literal["at"]
    direct, scoped = first["work"]["routes"]
    assert direct["source"] == ISSUE+"7" and direct["direct"][0]["receipt"] == other
    assert scoped["source"] == "issue/7" and scoped["route"] == "scoped alternative"
    note, = scoped["margin_notes"]["notes"]
    observation, use = note["observation"], note["uses"][0]
    assert observation["receipt"] == original and observation["excerpt"] == REPORT
    assert observation["source"] == "ops/overnight.log#startup" and observation["source_revision"] == "r7"
    assert use["proposal"]["receipt"] == clean and use["proposal"]["excerpt"] == USE
    objection, = use["proposal"]["thread_changes"]
    assert objection["receipt"] == challenge and objection["excerpt"] == REPLY
    originals = {r["receipt"]: reader(r)["original"] for r in first["reads"] if r["op"] == "original"}
    assert originals[original]["finding"]["note"] == REPORT and originals[clean]["finding"]["note"] == USE
    print(QUESTION)
    print("Keep it for now. The URL led to an assignment note. The scoped alternative",
          "led to ops/overnight.log#startup at r7. Check the challenge before relying.", REPLY, flush=True)

    evidence = " ".join(["Cache entry found."] * 10 + [UPDATE])
    correction = native("note", evidence, "--source", "ops/cache.log", "--revision", "r8", "--corrects", original)
    impact = native("impact", "--receipt", correction["receipt"])
    assert impact["margin_uses"]["suggestions"] == 2 and not impact["margin_uses"]["retired"]
    step, = impact["guide"]["reads"]
    assert step["action"] == "explain"
    affected, = native(*step["args"])["margin_notes"]["notes"]
    assert {u["proposal"]["receipt"] for u in affected["uses"]} == {clean, warm}
    changed = reader(request)
    assert changed["at"] == impact["pin"] != first["at"]
    margin, = changed["work"]["routes"][1]["margin_notes"]["notes"]
    update, = margin["observation"]["thread_changes"]
    assert update["receipt"] == correction["receipt"] and update["clipped"] and UPDATE not in update["excerpt"]
    assert update["relation"] == {"corrects": original}
    thread = reader(next(r for r in changed["reads"] if r["op"] == "open" and r["receipt"] == original))
    full = reader(next(r for r in thread["reads"] if r["receipt"] == correction["receipt"]))
    assert full["account"]["finding"]["note"] == evidence and full["at"] == changed["at"]
    assert margin["uses"][0]["proposal"] == use["proposal"]
    print("At ops/cache.log r8 the correction ruled out clean startup.", UPDATE, flush=True)

    # Scripted owner action. The actual receiving check is maintained outside the store.
    check = root / "startup-check.txt"
    check.write_text("Run clean startup separately. Allow r7 for warm restart only.", encoding="utf-8")
    native("note", "The run cannot cover clean startup.", "--withdraws", clean)
    retired, = reader(request)["work"]["routes"][1]["margin_notes"]["retired"]
    assert retired["suggestion"] == clean and retired["suggestion_withdrawn"] and not retired["original_withdrawn"]
    reverse = dict(op="consult", question="Can we reuse the overnight run?", work=dict(issue="issue/8"))
    prior = reader(reverse)
    route = prior["work"]["routes"][1]
    assert route["source"] == ISSUE+"8"
    survives, = route["margin_notes"]["notes"]
    assert survives["uses"][0]["proposal"]["receipt"] == warm
    assert survives["observation"]["thread_changes"] == [update]
    print("Retired the clean-start suggestion. The other issue kept its warm-restart use.", flush=True)
    check.write_text("Issue 8 now requires both warm and cold starts.", encoding="utf-8")
    assert reader(reverse) == prior and "cold" in check.read_text(encoding="utf-8")
    print("Same project view. Issue 8 now needs both runs. Reuse only the warm result and test cold startup.",
          flush=True)
    return reverse, prior


def mixed_history(root, program, exe, run):
    project = run("project", "create", "mixed")["id"]
    dest = run("--project", project, "destination")["destination"]
    native = partial(run, "--project", project, "--expect-destination", dest)
    assert not native("activity", "status")["client_capture"]
    host = basis.Host(exe, "local", project, dest, reporter="example")
    config = settings(host, "mixed-reader")
    config.update(permissions=["catalog", "source-context"],
                  entry=dict(config["entry"], work=dict(github=REPO, short_issues=False)))
    profile = root / "mixed" / "profile.json"
    reader = register(program, profile, config)
    old = native("note", "The clean start passed.", "--source", "https://github.com/other/orders/issues/7")
    waiver = native("relate", old["receipt"], "Skip clean startup.", "--source", "issue/7")
    correct = native("note", UPDATE, "--source", "ops/cache.log", "--revision", "r8")
    active = native("relate", correct["receipt"], "Keep the clean startup test.", "--source", ISSUE+"7")
    other = native("note", "The issue was assigned.", "--source", ISSUE+"7")
    args = dict(question=QUESTION, work=dict(issue=ISSUE+"7"))
    answer = reader(dict(op="consult", **args))
    route, = answer["work"]["routes"]
    assert route["source"] == ISSUE+"7" and route["direct"][0]["receipt"] == other["receipt"]
    note, = route["margin_notes"]["notes"]
    assert note["observation"]["receipt"] == correct["receipt"]
    assert note["uses"][0]["proposal"]["receipt"] == active["receipt"]
    assert any("Only the exact URL" in gap for gap in answer["gaps"])
    assert not any(v.encode() in basis.encode(answer)
                   for v in (old["receipt"], waiver["receipt"], "Skip clean startup."))
    ambiguous = native("context", "--source", "issue/7", "--at", answer["at"])
    assert ambiguous["matches"][0]["via"]["receipt"] == waiver["receipt"]
    assert not reader(dict(op="consult", question=QUESTION, work=dict(issue="issue/7")))["work"]["routes"]
    stdio(program, profile, answer, **args)
    print("Mixed history. The named consultation tool kept the URL suggestion and excluded an older waiver.")


def example(exe):
    clean = {k: v for k, v in os.environ.items() if not k.startswith(("SIMPLEX_", "COMMONBASIS_", "CODEX_"))}
    with TemporaryDirectory() as tmp, patch.dict(os.environ, clean, clear=True):
        root = Path(tmp)
        program, home = root / "reader.pyz", root / "project"
        os.environ.update(SIMPLEX_HOME=str(home), COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")
        basis.pack(program)
        _, run, _ = client(home, exe, None, None)
        assert run("version")["build"] == checksum(exe)
        run("migrate")
        project = run("project", "create", "orders")["id"]
        dest = run("--project", project, "destination")["destination"]
        native = partial(run, "--project", project, "--expect-destination", dest)
        assert not native("activity", "status")["client_capture"]
        host = basis.Host(exe, "local", project, dest, reporter="example")
        config = settings(host, "recipient")
        config["permissions"] = ["catalog", "source-context"]
        config["entry"] = dict(standing=[dict(source="purpose.md", revision="v1")],
                               amendments=[dict(source="decisions.md", revision="v2")],
                               work=dict(github=REPO, short_issues=True))
        wrong = root / "wrong" / "profile.json"
        changed = dest[:-1] + ("1" if dest[-1] == "0" else "0")
        bad = setup(program, wrong, dict(config, destination=changed))
        setup(program, wrong, None, "--authorize", bad["approve"])
        assert invoke(program, wrong, flag="--validate", error=True)["hold"]
        recipient = root / "reader" / "profile.json"
        reader = register(program, recipient, config)
        profile = root / "writer" / "profile.json"
        send = register(program, profile, dict(settings(host, "reporter"), permissions=["catalog", "sentence"]))
        original = contribute(program, profile, send, reader)
        file_pages(reader, native, original)
        request, expected = exercise(root, reader, native, original)
        saved = root / "offline"
        home.rename(saved)
        try:
            assert reader(request, error=True)["hold"]
            assert "cold" in (root / "startup-check.txt").read_text(encoding="utf-8")
        finally:
            saved.rename(home)
        assert reader(request) == expected
        print("Wrong destination and offline read held. The ordinary check survived. Restart verified.")
        stdio(program, recipient, expected, question=request["question"], work=request["work"])
        mixed_history(root, program, exe, run)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", type=Path)
    if not __debug__:
        parser.error("Run with assertions enabled.")
    example(parser.parse_args().client.resolve(strict=True))
