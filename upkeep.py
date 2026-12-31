"""Opt-in specialist contributions and decision-bound returns on the native journal."""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import uuid

from compare import require, text, unique
from investigate import digest, encode

DECODER = "upkeep/1"
MARK = "commonbasis:knowledge:v1\n"
SOURCE = "knowledge/upkeep"
OPS = {"draft", "contribute", "discover", "consider", "record-use", "recheck", "consequence"}
FINDINGS = {"observation", "interpretation", "refinement", "objection"}
COMMON = "version kind subjects execution conditions refs previous source revision passage"
READING = "proposition scope rivals check"
EXTRA = {
    "observation": "",
    "interpretation": READING,
    "refinement": READING,
    "objection": "proposition scope check",
    "opportunity": "owner route deadline question reader premises return_at end",
    "decision": "position rule grounds alternatives uncertainty next",
    "delivery": "survives uncertainty check draft",
    "response": "answer reason",
    "effect": "outcome reason",
    "close": "status remaining reopen acceptance",
}
USE = "use date authority assessment"
BINDING = ("source", "revision", "owner", "authority", "route")
MESSAGE = ("survives", "uncertainty", "check")
LIMIT = 512


def receipt_id(key):
    require(str(uuid.UUID(text(key))) == key, "expected canonical receipt")
    return key


def instant(value):
    require(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", text(value)),
            "use UTC date and time, YYYY-MM-DDTHH:MM:SSZ")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def strings(items):
    require(isinstance(items, list) and len(set(map(text, items))) == len(items), "expected distinct strings")


def execution_id(execution):
    require(isinstance(execution, dict) and execution.keys() == {"issuer", "project", "run", "attempt"},
            "give the evidence issuer, project, run and attempt")
    for value in execution.values():
        text(value)
    return digest(execution)


def check_assessment(a):
    require(isinstance(a, dict) and a.keys() == {
        "at", "decoder", "coverage", "versions", "evidence", "support", "gaps", "matches", "reading"
    }, "invalid assessment")
    for field in ("at", "decoder", "coverage", "evidence", "support"):
        text(a[field])
    require(isinstance(a["versions"], dict) and a["versions"]
            and all(text(k) and text(v) for k, v in a["versions"].items()), "invalid versions")
    require(type(a["matches"]) is int and a["matches"] >= 0, "invalid count")
    strings(a["gaps"])
    if a["reading"] is not None:
        require(re.fullmatch("[a-f0-9]{64}", text(a["reading"])), "invalid reading reference")


def validate(value, *, staging=False):
    kind = value["kind"]
    require(kind in EXTRA and type(value["version"]) is int and value["version"] == 1,
            "unsupported upkeep record")
    decision = kind not in FINDINGS
    fields = set((COMMON + " " + EXTRA[kind] + (" " + USE if decision else "")).split())
    if staging:
        fields.remove("assessment")
    require(value.keys() == fields, "expected fields " + ", ".join(sorted(fields)))
    for key in fields:
        x = value[key]
        if key in ("subjects", "refs", "conditions", "rivals", "alternatives", "premises"):
            strings(x)
        elif key in ("date", "deadline", "return_at"):
            instant(x)
        elif key not in ("version", "previous", "execution", "assessment"):
            text(x)
    require(value["subjects"], "give a subject")
    for ref in value["refs"]:
        receipt_id(ref)
    if value["previous"] is not None:
        receipt_id(value["previous"])
    if value["execution"] is not None:
        require(not decision, "a decision report is not an execution")
        execution_id(value["execution"])
    if kind in ("interpretation", "refinement"):
        require(value["refs"] and value["rivals"], "link evidence and give a rival explanation")
    if kind == "refinement":
        require(value["previous"], "name the earlier interpretation")
    if kind == "objection":
        require(value["refs"] or value["execution"] or value["conditions"], "give the disputed input")
    if decision:
        if not staging:
            check_assessment(value["assessment"])
        require(kind == "opportunity" or value["previous"], "name the prior use receipt")
    if kind == "opportunity":
        require(value["reader"] in ("catalog", "query") and value["premises"]
                and value["return_at"] <= value["deadline"], "check question, premises and return time")
    if kind == "decision":
        require(value["position"] in ("provisional", "relied", "rejected"), "state the actual decision")
    if kind == "delivery":
        require(re.fullmatch("[a-f0-9]{64}", value["draft"]), "supply the original draft digest")
    if kind == "response":
        require(value["answer"] in ("changed", "retained", "open"), "invalid response")
    if kind == "effect":
        require(value["outcome"] in ("changed", "retained", "open", "unknown"), "invalid outcome")
    if kind == "close":
        require(value["status"] in ("completed", "cancelled", "transferred"), "invalid close")
    require(len(encode(value)) <= 32768, "split a large finding")
    return value


def words(label):
    return {word.lower() for word in re.findall(r"[^\W_]+", label)}


def links(v):
    return set(v["refs"]) | ({v["previous"]} if v["previous"] else set())


def terms(v):
    keys = {"upkeep:source:" + v["source"]}
    for group, name in (("subjects", "subject"), ("conditions", "condition")):
        keys.update("upkeep:" + name + ":" + label for label in v[group])
    if v["execution"]:
        keys.add("upkeep:execution:" + execution_id(v["execution"]))
    if "use" in v:
        keys.add("upkeep:use:" + v["use"])
    return keys


def envelope(v):
    validate(v)
    keys = terms(v) | {"upkeep:ref:" + ref for ref in links(v)}
    labels = [v["source"], v["passage"], *v["subjects"], *v["conditions"]]
    for name in ("use", "owner", "question", "proposition", "scope", "rule", "grounds", "check"):
        if name in v:
            labels.append(v[name])
    keys.update("upkeep:word:" + w for label in labels for w in words(label))
    require(len(keys) <= 256, "use a shorter passage or a permitted evidence reference")
    return dict(kind="upkeep", keys=sorted(keys), value=v, previous=v["previous"])


def finding(record):
    value = dict(dict(version=1, execution=None, previous=None, refs=[], conditions=[]), **record)
    obj = envelope(value)
    return dict(note=MARK + encode(obj).decode(), source=SOURCE, source_revision=digest(obj), relation=None)


def decode(row):
    """One decoder for catalog reads and the optional investigation projection."""
    f = row["finding"]
    note = f["note"]
    if not note.startswith(MARK):
        require(f.get("source") != SOURCE, "malformed upkeep marker")
        return None
    try:
        obj = json.loads(note[len(MARK):], object_pairs_hook=unique)
        if f.get("source") != SOURCE and obj.get("kind") != "upkeep":
            return None
        require(f.get("source") == SOURCE and not f.get("relation")
                and digest(obj) == f["source_revision"]
                and obj == envelope(obj["value"]), "invalid upkeep envelope")
        return obj["value"]
    except (AttributeError, KeyError, TypeError, RecursionError, OverflowError) as exc:
        raise ValueError("invalid upkeep record") from exc


def predecessor(v, old):
    if v["kind"] in FINDINGS:
        allowed = ("interpretation", "refinement") if v["kind"] == "refinement" else (v["kind"],)
        return old and old["kind"] in allowed
    if not old or old.get("use") != v["use"] or v["date"] < old["date"]:
        return False
    expected = {"response": "delivery", "effect": "response"}
    if v["kind"] in expected:
        return old["kind"] == expected[v["kind"]]
    return old["kind"] != "close" or v["kind"] == "opportunity"


def references(host, at, v):
    refs = links(v)
    if not refs:
        return {}
    page = host.read(at, ["receipt:" + ref for ref in refs])
    result = {r["receipt"]: r for r in page["reports"]}
    require(result.keys() == refs, "unavailable reference at this pin")
    if v["previous"]:
        old = decode(result[v["previous"]])
        require(predecessor(v, old), "invalid predecessor")
    return result


def contribute(host, record, draft=False):
    require(record["kind"] in FINDINGS, "expected a specialist finding")
    note = finding(record)
    value = decode(dict(finding=note))
    at = host.head()["pin"]
    references(host, at, value)
    if draft:
        return dict(at=at, record=value)
    return host.dispatch(note)


def interval(host, before, at, *, boundaries=None):
    """Use the same fixed-end and page continuity checks as the private view."""
    from projection import pages
    # Record the full revision at each boundary only after exhausting the
    # checked pages. A second reader can use an exact suffix of this interval.
    count = 0
    if boundaries is not None:
        from projection import position
        revision, _ = position(before, host.project)
        pins = {before}
    for rows in pages(host, before, at):
        for entry in rows:
            if entry["kind"] == "receipt":
                decode(entry)
            if boundaries is not None:
                revision += entry["kind"] == "publication"
                pins.add(f"at:{host.project}:{revision}:{entry['event']}")
        count += len(rows)
    if boundaries is not None:
        boundaries.update(pins)
    return count


def lookup_keys(clue, receipt, subject, condition, execution, source, use):
    keys = set()
    if clue:
        tokens = words(text(clue))
        keys.update("term:upkeep:word:" + w for w in tokens)
        keys.update("word:" + w for w in tokens)
    if receipt:
        keys.add("receipt:" + receipt_id(receipt))
    if execution is not None:
        keys.add("term:upkeep:execution:" + execution_id(execution))
    if source:
        keys.add("source:" + text(source))
    for field, value in (("subject", subject), ("condition", condition), ("source", source), ("use", use)):
        if value:
            keys.add("term:upkeep:" + field + ":" + text(value))
    require(keys, "give a clue or an exact key")
    return keys


def matches(row, v, searched):
    f = row["finding"]
    keys = {"receipt:" + row["receipt"], "source:" + (f["source"] or "")}
    if v:
        keys.update("term:" + k for k in envelope(v)["keys"])
    else:
        keys.update("word:" + w for w in words(f["note"] + " " + (f["source"] or "")))
        if (not f["note"].startswith("commonbasis:") and f.get("source") != SOURCE
                and any(k.startswith("mention:") for k in searched)):
            keys.update("mention:" + token for token in set(f["note"].split()) |
                        {f.get("source"), f.get("source_revision")} if token and len(token) == 64)
    if f["relation"]:
        keys.add("reply:" + next(iter(f["relation"].values())))
    reasons = sorted(keys & searched)
    if not reasons:
        reasons.append("native reply thread")
    return reasons


def catalog_round(host, at, todo, searched, audit):
    """A design inventory may fan out to many more keys than receipts."""
    split = audit is not None and audit.get("batch_keys")
    if split:
        require(len(todo) + len(searched) <= 16 * LIMIT, "too many design keys")
    if len(todo) <= LIMIT:
        return host.read(at, todo, follow=True)
    require(split, "too many keys")
    keys = sorted(todo)
    found = {"history": {}, "reports": {}}
    for offset in range(0, len(keys), LIMIT):
        page = host.read(at, keys[offset:offset + LIMIT], follow=True)
        for label, rows in found.items():
            for row in page[label]:
                prior = rows.setdefault(row["event"], row)
                require(prior == row and len(rows) <= LIMIT, "inconsistent or incomplete catalog round")
    return {label: [rows[e] for e in sorted(rows)] for label, rows in found.items()}


def collect(host, at, seeds, gaps, audit=None, *, prefix=False):
    rows, pubs, searched = {}, {}, set()
    todo = set(seeds)
    # A checked finite prefix resolves keys in memory. Each round consumes
    # unseen keys and only newly reached receipts can propose more of them.
    rounds = 0
    while todo and (prefix or rounds < 8):
        rounds += 1
        page = host.read(at, todo, follow=True) if prefix else catalog_round(host, at, todo, searched, audit)
        if audit is not None:
            audit["rounds"].append(sorted(todo))
        searched.update(todo)
        todo = set()
        for pub in page["history"]:
            pubs[pub["event"]] = pub
        for row in page["reports"]:
            receipt = row["receipt"]
            if receipt in rows:
                continue
            require(row["project"] == host.project, "wrong project")
            require(prefix or len(rows) < LIMIT, "too many candidates")
            try:
                v = decode(row)
            except ValueError:
                gaps.append("unreadable receipt " + receipt)
                if audit is not None:
                    audit["errors"].append(dict(kind="unreadable", receipt=receipt))
                v = None
            rows[receipt] = row, v, matches(row, v, searched)
            todo.update(("term:upkeep:ref:" + receipt, "reply:" + receipt))
            if audit is not None:
                # Preserve links to reports on an administrative record without
                # making every delivery and response a new source of evidence.
                f = row["finding"]
                if v and v["kind"] in FINDINGS:
                    todo.add("source:" + v["source"])
                    if v.get("execution"):
                        identity = execution_id(v["execution"])
                        todo.update(("word:" + identity, "mention:" + identity))
                elif v is None and f.get("source") and f["source"] != SOURCE:
                    todo.update(("source:" + f["source"], "term:upkeep:source:" + f["source"]))
                elif v and v.get("use"):
                    continue
            if v:
                todo.update("term:" + term for term in terms(v))
                todo.update("receipt:" + ref for ref in links(v))
        todo -= searched
    if todo:
        gaps.append("unexamined continuation")
        if audit is not None:
            audit["errors"].append(dict(kind="depth", remaining=len(todo)))
    return rows, sorted(pubs.values(), key=lambda p: p["event"])


def discover(host, *, clue=None, receipt=None, subject=None, condition=None, execution=None,
             source=None, use=None, at=None, before=None, seeds=None, audit=None):
    # The audit path checks this exact pin on the first catalog request.
    # Empty or omitted cutoffs must still be resolved against the host.
    if audit is None or not at:
        at = host.head(at)["pin"]
    keys = seeds or lookup_keys(clue, receipt, subject, condition, execution, source, use)
    gaps = []
    checked = None
    try:
        if before:
            if audit is not None and "boundaries" in audit:
                checked = interval(host, before, at, boundaries=audit["boundaries"])
            else:
                checked = interval(host, before, at)
        rows, pubs = collect(host, at, keys, gaps, audit)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        rows, pubs = {}, []
        gaps.append("incomplete catalog or interval, verify the cutoff and bounds")
        if audit is not None:
            audit["errors"].append(dict(kind="coverage"))
    if receipt and receipt not in rows:
        gaps.append("receipt unavailable at this pin")
        if audit is not None:
            audit["errors"].append(dict(kind="missing", receipt=receipt))
    result = describe(at, before, checked, rows, pubs, gaps, audit)
    require(len(encode(result["records"])) <= 8 * 1024 * 1024, "incomplete discovery, narrow the clue")
    return result


def describe(at, before, checked, rows, pubs, gaps, audit):
    """Apply identical review, reference and fork rules to the reached evidence."""
    items, native, objections = [], [], []
    executions, successors = {}, {}
    reviews = {}
    for p in pubs:
        change = p["change"]
        for inp in change["inputs"]:
            reviews.setdefault(inp["receipt"], []).append(dict(
                event=p["event"], revision=p["revision"], reviewer=p["reviewer"],
                claim=change["claim"], holds=change["holds"], input=inp))
    for key, (row, value, why) in sorted(rows.items(), key=lambda pair: pair[1][0]["event"]):
        f = row["finding"]
        if value:
            for dep in sorted(links(value)):
                if audit is not None and "use" in value and dep not in rows:
                    continue  # administrative links are outside evidence traversal
                if dep not in rows or rows[dep][0]["event"] >= row["event"]:
                    gaps.append("missing or late reference " + dep)
                    if audit is not None:
                        audit["errors"].append(dict(kind="reference", receipt=key, target=dep))
            if value["execution"]:
                executions.setdefault(execution_id(value["execution"]), []).append(key)
            if value["previous"]:
                prior = value["previous"]
                successors.setdefault(prior, []).append(key)
                if prior in rows and not predecessor(value, rows[prior][1]):
                    gaps.append("wrong predecessor " + prior)
                    if audit is not None:
                        audit["errors"].append(dict(kind="predecessor", receipt=key, target=prior))
            if value["kind"] == "objection":
                objections.append(key)
        if f["relation"] and "challenges" in f["relation"]:
            native.append(key)
        evaluations = reviews.get(key, [])
        if audit is not None:
            audit["digests"][key] = digest(f)
        items.append(dict(receipt=key, event=row["event"], actor=row["actor"], request=row["request"],
                          reporter=row["run"], received_at=row["received_at"], matched=why,
                          value=value, finding=None if value else f, reviews=evaluations,
                          whole_reviewed=any("part" not in r["input"] for r in evaluations)))
    forks = {ref: children for ref, children in successors.items() if len(children) > 1}
    if forks:
        gaps.append("competing successors")
    return dict(at=at, before=before, interval=checked, records=items, native_challenges=native,
                structured_objections=objections, executions=executions, forks=forks, gaps=sorted(set(gaps)),
                scope="Catalog leads and review history only. Check original sources, scope and current decisions.")


def next_pin(host, at, event, reviewed=0):
    _, project, base, end = at.split(":")
    expected = f"at:{project}:{int(base) + reviewed}:{int(end) + 1}"
    try:
        return event == int(end) + 1 and host.head()["pin"] == expected
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        # Preserve the dispatch acknowledgement even if checking the tail fails.
        return False


def consider(host, *, inputs, statement, scope, authority, reason, unknown, check,
             at=None, approve=None):
    """Explicit native review. No automatic publication of a linked record."""
    pin = host.head()["pin"]
    require(inputs and isinstance(inputs, dict) and all(
        d in ("incorporated", "no_change") for d in inputs.values()), "give exact dispositions")
    require(approve is None and at is None or approve and at == pin, "preview again at current head")
    preview = discover(host, at=pin, seeds={"receipt:" + receipt_id(r) for r in inputs})
    records = {r["receipt"]: r for r in preview["records"]}
    require(not preview["gaps"] and inputs.keys() <= records.keys(), "verify unresolved inputs")
    evidence = []
    for ref in sorted(inputs):
        v = records[ref]["value"]
        require(v, "use native review for ordinary notes")
        evidence.append(dict(source=v["source"], revision=v["revision"], passage=v["passage"], sha256="auto"))
    claim = dict(id="upkeep-" + digest([scope, sorted(inputs)])[:32], text=text(statement), scope=text(scope))
    change = dict(project=host.project, base=int(pin.split(":")[2]), claim=claim,
                  evidence=evidence, reason=text(reason), holds="Review authority: " + text(authority),
                  unknown=text(unknown), next=text(check),
                  inputs=[dict(receipt=r, disposition=inputs[r], reason=reason) for r in sorted(inputs)])
    with TemporaryDirectory() as d:
        path = Path(d) / "change.json"
        path.write_bytes(encode(change))
        p = host.native("preview", str(path))
        # The native digest alone does not bind a pending structured objection.
        expected = digest([pin, p["digest"], preview["records"]])
        if approve is None:
            return dict(at=pin, digest=expected, change=p["candidate"], challenges=p["challenges"],
                        related=preview["records"], stale=host.head()["pin"] != pin)
        require(text(approve) == expected and host.head()["pin"] == pin, "preview changed")
        published = host.native("publish", str(path), "--digest", p["digest"])
        return dict(publication=published, recheck=not next_pin(host, pin, published["event"], 1))


def journey(host, use, at):
    """Resolve a single chain, preserving forks for inspection via discover."""
    steps = []
    page = host.read(at, ["term:upkeep:use:" + text(use)])
    previous = None
    for row in page["reports"]:
        v = decode(row)
        require(v and v.get("use") == use and v["previous"] == previous
                and (predecessor(v, steps[-1][1]) if steps else v["kind"] == "opportunity"),
                "unknown or competing use, inspect discover")
        marker, project, revision, end = v["assessment"]["at"].split(":")
        require(marker == "at" and project == row["project"] == host.project and
                0 <= int(revision) <= int(end) < row["event"], "wrong assessment cutoff")
        previous = row["receipt"]
        steps.append((previous, v))
    return steps


def binding(v):
    return {field: v[field] for field in BINDING}


def catalog_answer(host, reg, pin, previous):
    keys = {"term:upkeep:subject:" + s for s in reg["subjects"]}
    keys.update("term:upkeep:condition:" + c for c in reg["conditions"])
    keys.update("receipt:" + ref for ref in reg["refs"])
    keys |= lookup_keys(reg["question"], None, None, None, None, None, None)
    answer = discover(host, at=pin, seeds=keys, before=previous and previous["at"])
    records = [row for row in answer["records"]
               if not row["value"] or row["value"].get("use") != reg["use"]]
    return dict(at=pin, coverage="Bounded catalog clues, subjects, conditions and receipt links",
                versions=dict(decoder=DECODER, predicate=digest(sorted(keys))), matches=records,
                gaps=answer["gaps"], support=None)


def assess(host, reg, pin, previous, *, save=False):
    if reg["reader"] == "query":
        # Only the host maps the alias to a private query. No SQL from receipts.
        before = previous and previous["reading"]
        try:
            answer = host.fresh(reg["question"], pin, before=before, save=save)
            if before:
                comparison = answer.get("changes", {})
                require((comparison.get("before"), comparison.get("earlier"), comparison.get("prior_versions"))
                        == (before, previous["at"], previous["versions"]), "mismatched earlier assessment")
        except ValueError:
            if not before:
                raise
            # A current grant may still allow an answer. It cannot re-create
            # an earlier grant or establish that the two readings agree.
            answer = host.fresh(reg["question"], pin, save=save)
            answer["gaps"].append("Prior reading unavailable, verify the comparison separately")
        if save:
            require(answer.get("reading"), "missing private assessment")
    else:
        answer = catalog_answer(host, reg, pin, previous)
    require(answer["at"] == pin and isinstance(answer["matches"], list)
            and all(isinstance(m, dict) for m in answer["matches"]), "wrong or incomplete fresh read")
    gaps = answer["gaps"]
    strings(gaps)
    support = answer["support"]
    if support is not None:
        require(isinstance(support, dict), "invalid support")
        gaps = sorted(set(gaps + support.get("gaps", [])))
        support = {k: v for k, v in support.items() if k not in ("through", "decoded", "candidates", "leads")}
        if "accounts" in support:
            import inquiry
            support = inquiry.stable(support)
    summary = dict(at=pin, decoder=DECODER, coverage=answer["coverage"], versions=answer["versions"],
                   evidence=digest(answer["matches"]), support=digest(support),
                   matches=len(answer["matches"]), reading=answer.get("reading"),
                   gaps=["incomplete " + digest(gaps)] if gaps else [])
    check_assessment(summary)
    return summary, answer


def changes(previous, assessment):
    return [field for field in ("coverage", "decoder", "versions", "evidence", "support", "gaps")
            if not previous or previous[field] != assessment[field]]


def opportunity(steps):
    require(steps and steps[-1][1]["kind"] != "close", "no active opportunity")
    return next(v for _, v in reversed(steps) if v["kind"] == "opportunity")


def baseline(steps):
    return next((v["assessment"] for _, v in reversed(steps) if not v["assessment"]["gaps"]), None)


def notice(use, current, message, assessment):
    return digest([use, current, message, {k: v for k, v in assessment.items() if k not in ("at", "reading")}])


def clock():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def recheck(host, *, use, current, message=None):
    pin = host.head()["pin"]
    steps = journey(host, use, pin)
    reg = opportunity(steps)
    last = steps[-1][0]
    require(current == binding(reg), "owner or artifact differs, inspect and register the move")
    old = baseline(steps)
    new, answer = assess(host, reg, pin, old)
    stale = host.head()["pin"] != pin
    late = clock() > reg["deadline"]
    result = dict(at=pin, use=use, previous=last, current=current, assessment=new,
                  last_complete=old and old["at"], expired=late,
                  answer=answer, changed=changes(old, new), stale=stale,
                  incomplete=bool(stale or new["gaps"]), deadline=reg["deadline"],
                  scope="Recheck through this pin only. Verify the interval to external action separately.")
    if message is not None:
        require(isinstance(message, dict) and message.keys() == set(MESSAGE)
                and all(text(s) for s in message.values()), "give surviving grounds, uncertainty and check")
        draft = notice(use, current, message, new)
        repeated = False
        for _, v in reversed(steps):
            if v["kind"] == "close" or (v["kind"] == "opportunity" and binding(v) != current):
                break
            if v["kind"] == "delivery":
                repeated = v["draft"] == draft
                break
        result.update(draft=draft, message=message, repeat=repeated,
                      hold=bool(stale or new["gaps"] or late or repeated))
    return result


def record_use(host, *, record, current=None):
    """Journal a report of an action. Only the owner can authorize that action."""
    require(host.use_id and text(record["use"]) == host.use_id, "wrong or missing decision grant")
    require(record["kind"] in EXTRA.keys() - FINDINGS and "assessment" not in record,
            "give a decision record without an assessment")
    initial = host.head()
    pin = initial["pin"]
    owner = record["kind"] in ("response", "effect") and getattr(host, "stewardship", None) is not None
    if owner:
        import stewardship
        access = stewardship.access(host)
        cfg = stewardship.authorize(host, initial["actor"])
        steps, _, _, _ = stewardship.assignment(host, pin, host.use_id, cfg)
    else:
        steps = journey(host, host.use_id, pin)
    last = steps[-1][0] if steps else None
    require(last == record.get("previous"), "refresh the use trail")
    v = dict(dict(previous=None, refs=[], conditions=[], execution=None, version=1), **record)
    kind = v["kind"]
    if kind == "opportunity":
        reg = v
        require(current is None, "give the current binding in the opportunity")
    else:
        reg = opportunity(steps)
        require(current == binding(reg), "wrong current artifact or owner")
        v.setdefault("subjects", reg["subjects"])
        require(v["subjects"] == reg["subjects"], "register changed subjects first")
        if "conditions" not in record:
            v["conditions"] = reg["conditions"]
    # Validate before resolving any host-held question.
    validate(v, staging=True)
    # The validated journey at this full pin already opened this exact
    # predecessor. Extra references still require their own exact lookup.
    if owner and not v["refs"]:
        require(predecessor(v, steps[-1][1]), "invalid predecessor")
    else:
        references(host, pin, v)
    old = baseline(steps)
    summary, _ = assess(host, reg, pin, old, save=True)
    v["assessment"] = summary
    changed_during_delivery = False
    if kind == "delivery":
        message = {field: v[field] for field in MESSAGE}
        changed_during_delivery = notice(host.use_id, current, message, summary) != v["draft"]
    note = finding(v)
    if owner:
        require(host.head() == initial and stewardship.access(host) == access,
                "new arrivals or changed authority, refresh the use trail")
        result = host.dispatch(note, actor=initial["actor"])
    else:
        result = host.dispatch(note)
    quiet = result["delivery"] == "received" and next_pin(host, pin, result["event"])
    changed = changes(old, summary)
    result.update(assessment=summary, changed=changed, last_complete=old and old["at"],
                  recheck=bool(summary["gaps"] or changed_during_delivery or not quiet
                               or (changed and kind in ("decision", "effect", "close"))),
                  missed=kind == "delivery" and v["date"] > reg["deadline"],
                  scope="Reported action only, verify against the original.")
    return result


def handle(host, role, command):
    args = dict(command)
    op = args.pop("op")
    if op == "discover" and role in ("read", "maintain", "contribute"):
        require("seeds" not in args and "audit" not in args, "unsupported discovery input")
        return discover(host, **args)
    if (op, role) in (("draft", "read"), ("contribute", "contribute")):
        require(args.keys() == {"record"}, "give one record")
        return contribute(host, args["record"], draft=op == "draft")
    if op == "consider" and role == "maintain":
        return consider(host, **args)
    if op == "record-use" and role == "use":
        return record_use(host, **args)
    if op in ("recheck", "consequence") and role == "use":
        require(host.use_id and args["use"] == host.use_id, "wrong or missing decision grant")
        require((op == "consequence") == ("message" in args), "give a message only for consequence")
        return recheck(host, **args)
    raise ValueError("operation not permitted")
