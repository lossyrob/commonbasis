"""Run with an absolute or relative path to a trusted local CommonBasis client."""

from copy import deepcopy
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import basis
import derivation
import operations

NAME = "late-reply"


def load(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def exercise(home, exe):
    os.environ.update(SIMPLEX_HOME=str(home), SIMPLEX_BACKEND="local")
    os.environ.pop("SIMPLEX_PROJECT", None)
    args, _, _ = derivation.prepare(home, operations.client(home, exe), load("proposal"), name=NAME)
    config = (exe, "local", args[1], args[3])
    host = basis.Host(*config, journal=home, reporter="author")
    parts = basis.split(load("model"), load("inputs"), [load("rules")])
    saved = host.save(NAME, int(args[5]), args[7], parts, aliases=["tests/workstream.py"],
                      words=["reply", "request", "comparison"])

    def select(ref, why):
        request = dict(name=NAME, receipt=ref["receipt"], reason=why)
        preview = host.review(**request)
        assert not preview["challenges"]
        host.review(**request, base=preview["base"], approve=preview["digest"])
        return host.head()["pin"]

    def verify(label, reading, late, revised, counts):
        rows = reading["checks"]
        due = [] if late == "supported" else ["late"]
        expected = {"early": ("supported", []), "late": (late, due), "guide": ("supported", due),
                    "revised": (revised, [] if revised == "supported" else ["revised"])}
        actual = {k: (v["goal"], v["owed"]) for k, v in rows.items()}
        assert actual == expected, actual
        detail = reading["explanation"]["checks"]
        assert tuple(len(detail[k]["goal"]["proofs"]) for k in ("guide", "late", "revised")) == counts
        assert rows["guide"]["route"] == late
        focus = {k: rows[k] for k in ("late", "guide")}
        print(label, "guide needs", due, "late", late, "revised", revised)
        return focus

    clean = select(saved, "Compare request IDs with the full stream at line 164.")
    # Return using the client and destination alone. All inputs now come from the project.
    host = basis.Host(*config, journal=home, reporter="reader")
    host.native("rebuild-catalog")
    assert NAME in host.find("tests/workstream.py")["candidates"]
    first = host.ask(NAME, explain=True)
    focus = verify("source", first, "supported", "excluded", (2, 1, 0))
    assert host.ask(NAME, check="guide")["checks"] == focus
    original = host.inputs(NAME)
    evidence = original["parts"]["evidence"]

    # A hypothetical extraction error, never a native answer to N.
    wrong = deepcopy(evidence)
    wrong["attributes"]["D"]["link"] = "N"
    wrong["notes"] = ["Deliberate error. Assign D to the latest matching words instead of its request."]
    draft = host.amend(NAME, {"evidence": wrong}, original["version"])
    staged = host.ask(NAME, draft=draft["receipt"], before=clean, explain=True)
    focus = verify("misindexed", staged, "excluded", "supported", (1, 0, 1))
    assert staged["changes"]["now_owed"] == ["late"] and staged["changes"]["spared"] == ["revised"]
    assert host.ask(NAME)["checks"] == first["checks"]
    bad = select(draft, "Exercise an intentionally wrong transcription in a disposable project.")
    assert host.ask(NAME, before=clean)["checks"] == staged["checks"]
    assert host.ask(NAME, check="guide", before=clean)["checks"] == focus

    repair = host.amend(NAME, {"evidence": evidence}, draft["receipt"])
    fixed = select(repair, "Restore D's explicit reference to O per lines 140, 147, 164 and 166.")
    restored = host.ask(NAME, before=bad, explain=True)
    focus = verify("corrected", restored, "supported", "excluded", (2, 1, 0))
    assert host.ask(NAME, check="guide", before=bad)["checks"] == focus
    assert len(host.consumers(original["manifest"]["parts"]["rule:replies-to-v1"]["receipt"])) == 3
    assert restored["changes"]["now_owed"] == ["revised"] and restored["changes"]["spared"] == ["late"]
    assert host.ask(NAME, at=fixed)["checks"] == first["checks"]
    assert host.ask(NAME, before=clean, changes={"evidence": wrong})["checks"] == staged["checks"]
    assert host.ask(NAME, at=bad, before=clean)["checks"] == staged["checks"]
    assert host.ask(NAME, at=clean)["checks"] == first["checks"]

    limited = deepcopy(evidence)
    del limited["attributes"]["D"]["link"]
    gap = host.ask(NAME, changes={"evidence": limited}, explain=True)
    verify("link withheld", gap, "unknown", "unknown", (1, 0, 0))
    model = dict(original["parts"]["model"], challenges=[
        dict(observation="D", atom="answer", reason="Confirm the late entry is an answer.")])
    disputed = host.ask(NAME, changes={"model": model}, explain=True)
    verify("role disputed", disputed, "conditional", "excluded", (1, 0, 0))
    assert host.ask(NAME)["checks"] == first["checks"] and host.head()["pin"] == fixed


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("Run python3 -B tools/derivation/replies/replay.py PATH_TO_CLIENT")
    with TemporaryDirectory() as home:
        exercise(Path(home).resolve(), Path(sys.argv[1]).resolve(strict=True))
