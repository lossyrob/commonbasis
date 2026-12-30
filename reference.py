"""Small, untrusted evidence references. No SQL, handles or authority travel with them."""
import json

from compare import fields, require, text
from investigate import digest, encode
from projection import position
from support import span
import upkeep


def source(row, part):
    f = row["finding"]
    value = upkeep.decode(row)
    if value:
        require(value["kind"] in upkeep.FINDINGS and part is None, "expected a whole evidence account")
        where, rev = value["source"], value["revision"]
        passage, execution = value["passage"], value["execution"]
    else:
        require(not f["note"].startswith("commonbasis:"), "unsupported evidence format")
        where, rev = text(f["source"]), text(f["source_revision"])
        first, last = span(f["note"], part)
        passage, execution = f["note"][first:last], None
    return dict(event=row["event"], receipt=row["receipt"], source=where, revision=rev,
                execution=execution, part=part, passage=digest(passage), finding=digest(f))


def issue(db, request, spec, answer, expanded):
    fields(request, "event use")
    event, use = request["event"], text(request["use"])
    require(type(event) is int and use in expanded["selected"], "expand the use first")
    seen = [*expanded["events"], *expanded["originals"].values(), *expanded["opposing"]]
    chosen = [r for r in seen if r.get("event") == event and r["status"] == "opened" and r["receipt"]]
    require(chosen and len({r["part"] for r in chosen}) == 1, "open an unambiguous receipt")
    raw, = db.execute("SELECT raw FROM events WHERE event=?", (event,)).fetchone()
    row = json.loads(raw)
    proof = answer["support"]
    require(any(r["event"] == event for r in proof["leads"]), "outside this check")
    ref = dict(format=1, at=answer["at"], audience=answer["coverage"], original=source(row, chosen[0]["part"]),
               question=spec["name"] or spec["proof"], versions=answer["versions"], use=use,
               artifact=proof["uses"][use]["use"], bounds=proof["coverage"],
               filter=digest([spec["sql"], spec["params"]]), matches=len(answer["matches"]),
               premises=proof["definition"], gaps=answer["gaps"], exclusions=proof.get("outside", {}),
               status="Opened at source. Independently verify the passage, applicability and conclusion.")
    require(len(encode(ref)) <= 32768, "reference exceeds disclosure limit")
    return ref


def verify(host, *, reference):
    """Check only the exact source. A matching reference cannot confer support."""
    fields(reference, "format at audience original question versions use artifact bounds filter matches "
           "premises gaps exclusions status")
    require(type(reference["format"]) is int and reference["format"] == 1
            and len(encode(reference)) <= 32768, "unknown or oversized reference")
    pin = reference["at"]
    position(pin, host.project)
    expected = reference["original"]
    rid = upkeep.receipt_id(expected["receipt"])
    page = host.read(pin, ["receipt:" + rid])
    row, = page["reports"]
    require(row["receipt"] == rid and row["project"] == host.project
            and encode(source(row, expected["part"])) == encode(expected), "source does not match")
    record = upkeep.decode(row)
    if record is None:
        f = row["finding"]
        first, last = span(f["note"], expected["part"])
        passage = f["note"][first:last]
    else:
        passage = record["passage"]
    return dict(at=pin, original=expected, passage=passage,
                status="Original matched in this project. Question, coverage, meaning and reliance unverified.")
