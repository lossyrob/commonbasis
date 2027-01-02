"""Scripted retrieval and reply visibility, independent of discovery or use."""
from functools import partial


def exercise(host, send, peer, run):
    native = partial(run, "--project", host.project, "--expect-destination", host.destination)
    source = "ops/upload.log"
    sentence = "Yesterday's identifier appeared again in this morning's batch."
    draft = send(dict(op="preview", words=sentence, source=source, revision="r7"))
    sent = send(draft["submit"])
    assert sent["delivery"] == "received"
    receipt = sent["receipt"]

    question = dict(op="consult", question="Can we clear completed orders at midnight?")
    start = peer(question)
    pin = start["at"]
    purpose, amendment, claim, term = [peer(s["read"]) for s in start["sources"]]
    assert peer(purpose["reads"][1])["account"]["value"]["passage"] == "Protect replay."
    assert peer(amendment["reads"][0])["original"]["finding"]["note"] == "[proposal] Retain one check."
    assert claim["at"] == pin
    literal = peer(start["reads"][-1])
    for page in (purpose, amendment, term, literal):
        assert not page["gaps"] and receipt not in {i["receipt"] for i in page["matches"]}

    # Replay protection depends on recognizing a repeated order. The script
    # supplies this inference. The contributor supplied neither topic nor use.
    def follow(at):
        found = peer(dict(op="search", words="identifier", at=at))
        assert not found["gaps"] and [i["receipt"] for i in found["matches"]] == [receipt]
        original = peer(found["reads"][0])
        opened = peer(original["reads"][0])
        assert found["at"] == original["at"] == opened["at"] == at and not opened["gaps"]
        row = original["original"]
        assert row["finding"] == dict(note=sentence, source=source, source_revision="r7", relation=None)
        assert row["actor"] == sent["actor"] and row["run"] == sent["reporter"]
        assert opened["account"]["receipt"] == receipt and not opened["account"]["whole_reviewed"]
        return opened

    first = follow(pin)
    assert not first["reads"]
    direct = peer(dict(op="locate", source=source, at=pin))
    assert [i["receipt"] for i in direct["matches"]] == [receipt]

    # These saved routes are separate from the reader's first lookup.
    web = native("relate", receipt, "Check overnight submissions.", "--topic", "web")["receipt"]
    kiosk = native("relate", receipt, "Check delayed batches.", "--topic", "kiosk")["receipt"]
    challenge = native("note", "Web orders expire before midnight.", "--challenges", web)
    correction = native("note", "Only kiosks submitted this batch.", "--corrects", receipt,
                        "--source", "ops/roster", "--revision", "r8")
    native("note", "This batch excludes web orders.", "--withdraws", web)

    fresh = peer(question)["at"]
    assert fresh != pin
    returned = follow(fresh)
    assert returned["account"]["finding"] == first["account"]["finding"]
    corrected, = [peer(r) for r in returned["reads"]]
    assert corrected["account"]["receipt"] == correction["receipt"]
    assert corrected["at"] == fresh and corrected["account"]["finding"] == correction["finding"]
    assert corrected["account"]["finding"]["relation"] == {"corrects": receipt}
    assert not follow(pin)["reads"]

    def topic(name, reply):
        page = native("context", "--topic", name, "--at", fresh)
        notes = {n["arrival"]["receipt"]: n["arrival"]["finding"] for n in page["notes"]}
        assert notes[reply["receipt"]] == reply["finding"]
        return page

    retired = topic("web", challenge)
    assert not retired["matches"]
    old, = retired["withdrawn_matches"]
    assert old["via"]["receipt"] == web and old["via"]["withdrawn"] and not old["withdrawn"]
    neighbor = topic("kiosk", correction)
    live, = neighbor["matches"]
    assert live["receipt"] == receipt and live["via"]["receipt"] == kiosk
    assert not live["withdrawn"] and not live["via"]["withdrawn"]
    print("Scripted cross-source read, linked correction and separate topic withdrawal checked", flush=True)
