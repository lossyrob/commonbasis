"""Optional, on-demand work on contested evidence. A catalog ruling proves no use."""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import uuid

from compare import fields, require, text, unique
from investigate import digest, encode
from projection import position
import upkeep as u
import owner_evidence


OPS = {"extend", "trace", "rule", "recover-rule", "standing", "agenda", "return-use", "log-return"}
HEADER = "Scoped evidence review v1\n"
VERSION = "stewardship/1"
IDENTITY = ("use", "obligation", "premise", "anchor")
BINDINGS = ("source", "revision", "passage", "execution")
MAX_INTERVAL = 4096
INCOMPLETE = (AttributeError, ValueError, KeyError, TypeError, IndexError, OSError, OverflowError,
              RecursionError, subprocess.SubprocessError)


def trace(host, *, _boundaries=None, _batch_keys=False, **args):
    """Keep legacy gaps intact. An owner split and an evidence fork have different identities."""
    audit = dict(rounds=[], errors=[], digests={}, batch_keys=_batch_keys)
    if _boundaries is not None:
        audit["boundaries"] = _boundaries
    if "seeds" not in args and args.get("execution"):
        keys = u.lookup_keys(*(args.get(k) for k in
                               ("clue", "receipt", "subject", "condition", "execution", "source", "use")))
        identity = u.execution_id(args["execution"])
        args["seeds"] = keys | {"word:" + identity, "mention:" + identity}
    page = u.discover(host, audit=audit, **args)
    errors = audit["errors"]
    by_id = {r["receipt"]: r for r in page["records"]}
    for root, children in page["forks"].items():
        value = by_id.get(root, {}).get("value")
        kind = "fork" if value and value["kind"] in u.FINDINGS else "assignment"
        errors.append(dict(kind=kind, anchor=root, branches=sorted(children)))
    for row in page["records"]:
        receipt = row["receipt"]
        row["digest"] = audit["digests"][receipt]
        v = row["value"]
        if v and v["kind"] == "objection":
            errors.append(dict(kind="objection", receipt=receipt))
        elif row["finding"]:
            relation = row["finding"].get("relation")
            if relation and "corroborates" not in relation:
                errors.append(dict(kind="reply", receipt=receipt, target=next(iter(relation.values()))))
    page.update(causes=errors, rounds=[len(keys) for keys in audit["rounds"]],
                coverage="Reached receipts and exact linked evidence. Administrative records do not seed new evidence.")
    require(len(encode(page)) <= 8_000_000, "incomplete trace, narrow the clue")
    return page


def extend(host, *, changes, at, receipt=None, original=None, aliases=None, confirm=None, submit=False):
    """Draft a difference, then reconstruct the same draft at the approved pin on dispatch."""
    require((receipt is None) != (original is None), "give one receipt or one supplied source")
    require(isinstance(changes, dict) and (changes or aliases), "give a new distinction")
    require(not {"version", "refs", "previous"} & changes.keys(), "links are derived from the source")
    pin = host.head(text(at))["pin"]
    require(pin == at, "wrong original cutoff")
    if receipt is not None:
        key = "receipt:" + u.receipt_id(receipt)
        page = host.read(pin, [key])
        source, = page["reports"]
        require(source["receipt"] == receipt and source["project"] == host.project, "wrong receipt")
        prior = u.decode(source)
        if prior is None:
            f = source["finding"]
            require(not f["note"].startswith("commonbasis:"), "give a specific readable source")
            prior = dict(source=text(f["source"]), revision=text(f["source_revision"]),
                         passage=f["note"], kind="observation", execution=None, subjects=[], conditions=[])
        require(prior["kind"] in u.FINDINGS, "decisions are not new observations")
    else:
        fields(original, "source revision passage subjects", ["execution", "conditions"])
        prior = dict(dict(execution=None, conditions=[]), **original, kind="observation")

    kind = changes.get("kind", "refinement" if prior["kind"] in ("interpretation", "refinement")
                       else "interpretation" if receipt else "observation")
    require(kind in u.FINDINGS, "expected a specialist finding")
    keys = set((u.COMMON + " " + u.EXTRA[kind]).split()) - {"version", "previous", "refs", "kind"}
    require(changes.keys() <= keys | {"kind"}, "unexpected changed fields")
    inherited = {k: prior[k] for k in sorted(keys) if k in prior and k not in changes}
    record = dict(inherited, **changes)
    record["kind"] = kind
    if aliases is not None:
        u.strings(aliases)
        require(kind in ("interpretation", "refinement"), "propose an alias as an interpretation")
        record["subjects"] = list(dict.fromkeys(record["subjects"] + aliases))
    if receipt:
        record["refs"] = list(dict.fromkeys([receipt] + prior.get("refs", [])))
        if kind == "refinement":
            record["previous"] = receipt
        require(any(prior.get(k) != v for k, v in record.items()
                    if k not in ("kind", "refs", "previous")), "no new distinction")
    note = u.finding(record)
    value = u.decode(dict(finding=note))
    u.references(host, pin, value)
    existing = host.read(pin, ["term:upkeep:source:" + value["source"]])["reports"]
    repeats = [r["receipt"] for r in existing if r["finding"] == note]
    changed = [key for key in BINDINGS if value[key] != prior[key]]
    token = digest([host.destination, host.project, host.reporter, pin, receipt, note])
    if not submit:
        return dict(at=at, record=value, inherited=sorted(inherited), changed_bindings=changed,
                    aliases=aliases, confirm=token, repeats=repeats,
                    status="Supplied context only. No inherited verification, authority, equivalence or use.")
    if repeats:
        return dict(delivery="already_present", receipts=repeats)
    require(not changed or confirm == token, "confirm the changed source or execution at this cutoff")
    require(confirm is None or confirm == token, "different proposal")
    require(host.head()["pin"] == pin, "refresh the draft against current evidence")
    return host.dispatch(note)


def claim_id(use, obligation, premise, anchor):
    return "scope-" + digest([text(use), text(obligation), text(premise), u.receipt_id(anchor)])


def history(host, pin, key):
    return [p for p in host.read(pin, ["claim:" + key])["history"] if p["change"]["claim"]["id"] == key]


def authorize(host, actor):
    cfg = host.stewardship
    require(cfg and (cfg["project"], cfg["destination"], cfg["actor"]) ==
            (host.project, host.destination, actor), "check project, destination and reader authority")
    text(cfg["generation"])
    text(cfg["audience"])
    return cfg


def assignment(host, pin, use, cfg):
    grant = cfg["uses"].get(text(use))
    require(grant and grant["audience"] == cfg["audience"], "missing use or audience grant")
    steps = u.journey(host, use, pin)
    reg = u.opportunity(steps)
    require(u.binding(reg) == grant["binding"], "stale assignment or changed artifact")
    epoch = next(r for r, v in reversed(steps) if v["kind"] == "opportunity")
    require(epoch == grant.get("registration"), "verify the current registration and deadline")
    return steps, reg, epoch, grant


def delegated(grant, spec):
    matches = [m for m in grant["mandates"] if all(m[k] == spec[k] for k in IDENTITY[1:])]
    require(len(matches) == 1, "missing or conflicting mandate")
    mandate = matches[0]
    fields(mandate, "id reviewer obligation premise anchor until", ["definition"])
    for key in ("id", "reviewer"):
        text(mandate[key])
    if mandate.get("definition") is not None:
        require(re.fullmatch("[0-9a-f]{64}", text(mandate["definition"])), "invalid definition digest")
    u.instant(mandate["until"])
    return mandate


def evidence_keys(reg, grant):
    keys = {"term:upkeep:subject:" + s for s in reg["subjects"]}
    keys.update("term:upkeep:condition:" + c for c in reg["conditions"])
    keys.update("receipt:" + ref for ref in reg["refs"])
    keys.add("term:upkeep:use:" + reg["use"])
    for execution in grant.get("executions", []):
        identity = u.execution_id(execution)
        keys.update({"term:upkeep:execution:" + identity, "word:" + identity, "mention:" + identity})
    keys.update(u.lookup_keys(reg["question"], None, None, None, None, None, None))
    return keys


def accounts(page):
    out = {}
    for r in page["records"]:
        v = r["value"]
        if v and v["kind"] not in u.FINDINGS:
            continue
        out[r["receipt"]] = dict(event=r["event"], digest=r["digest"], kind=v["kind"] if v else "receipt")
    return out


def closure(host, pin, reg, grant, spec, page=None):
    key = spec["anchor"]
    if page is None:
        page = trace(host, at=pin, seeds=evidence_keys(reg, grant))
    require(page["at"] == pin and key in reg["refs"], "verify the registered anchor at this pin")
    found = accounts(page)
    require(not page["gaps"] or page["causes"], "incomplete catalog")
    require(all(c["kind"] == "fork" and c["anchor"] == key for c in page["causes"]),
            "other gap, new objection or incomplete coverage")
    children = page["forks"].get(key, [])
    require(children and set(children) == spec["branches"].keys(), "review every branch of exactly one fork")
    proposal = spec["proposal"]
    require(spec["branches"].get(proposal) == "accept" and
            all(v == "reject" for k, v in spec["branches"].items() if k != proposal),
            "identify one accepted proposal and all rejected branches")
    rows = {r["receipt"]: r["value"] for r in page["records"]}
    anchor = rows[key]
    require(anchor and anchor["kind"] in ("interpretation", "refinement") and
            key in reg["refs"] and spec["premise"] in reg["conditions"],
            "wrong anchor or condition for this use")
    require(all(rows[c]["kind"] in ("interpretation", "refinement") and
                spec["premise"] in rows[c]["conditions"] for c in [key, *children]),
            "missing branch identity or condition")
    require(not any(v and v.get("previous") in children for v in rows.values()),
            "later branch successors require a new review")
    originals = [k for k in rows[proposal]["refs"] if rows[k] and rows[k]["kind"] == "observation"]
    require(originals, "cite original observations for this proposal")
    citations = []
    for k in sorted(originals):
        v = rows[k]
        citations.append(dict(source=v["source"], revision=v["revision"], passage=v["passage"],
                              sha256=sha256(v["passage"].encode()).hexdigest()))
    return found, citations, page


def selector(spec):
    return {k: spec[k] for k in IDENTITY}


def candidate(host, pin, cfg, spec, prior):
    """Construct the entire stored change from the registration and the original accounts."""
    fields(spec, "use obligation premise anchor proposal branches grounds unknown next until action request_id")
    cid = claim_id(**selector(spec))
    u.receipt_id(spec["proposal"])
    u.receipt_id(spec["request_id"])
    require(spec["action"] in ("settle", "withdraw"), "expected settlement or withdrawal")
    for k in ("grounds", "unknown", "next"):
        text(spec[k])
    base, _ = position(pin, host.project)
    _, reg, epoch, grant = assignment(host, pin, spec["use"], cfg)
    mandate = delegated(grant, spec)
    u.instant(spec["until"])
    require(reg["date"] <= spec["until"] <= min(reg["deadline"], mandate["until"]),
            "review validity must fit the registration and mandate")
    found, citations, page = closure(host, pin, reg, grant, spec)
    prior_rev = prior and prior["revision"]
    if spec["action"] == "withdraw":
        require(prior is not None and prior["change"]["holds"].startswith(HEADER), "no ruling to withdraw")
        prev = decode(prior)
        require(prev["action"] == "settle" and prev["proposal"] == spec["proposal"],
                "withdraw the current treatment")
    terms = dict(spec, version=VERSION, approved=pin, prior=prior_rev,
                 prior_digest=digest(prior), accounts=found, search=digest(sorted(evidence_keys(reg, grant))),
                 reviewer=mandate["reviewer"], mandate=mandate["id"], registration=epoch,
                 mandate_digest=digest(mandate), definition=mandate.get("definition"),
                 context=digest([host.destination, cfg["generation"], cfg["audience"]]),
                 binding=u.binding(reg), registration_digest=digest(reg))
    require(len(encode(terms)) <= 65536, "narrow the review")
    summary = " ".join([spec["action"], spec["use"], spec["obligation"], spec["premise"]])
    claim = dict(id=cid, scope=summary, text=spec["grounds"])
    change = dict(project=host.project, base=base, claim=claim, reason=spec["grounds"],
                  evidence=citations, holds=HEADER + encode(terms).decode(), unknown=spec["unknown"],
                  next=spec["next"], inputs=[dict(receipt=spec["proposal"],
                                                   disposition=("incorporated" if spec["action"] == "settle"
                                                                else "no_change"),
                                                   reason=spec["grounds"])])
    return change, page


def decode(publication):
    s = publication["change"]["holds"]
    require(s.startswith(HEADER) and len(s.encode()) < 66000, "unrecognized replacement")
    terms = json.loads(s[len(HEADER):], object_pairs_hook=unique)
    require(terms["version"] == VERSION, "unrecognized review version")
    return terms


def preview_native(host, change):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "change.json"
        path.write_bytes(encode(change))
        preview = host.native("preview", str(path))
        require(preview["candidate"] == change and not preview["challenges"],
                "native candidate changed or challenged")
        return preview["digest"]


def journal(host, ticket):
    require(host.journal is not None, "need a private review outbox")
    path = host.journal / ("rule-" + ticket["request"])
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as out:
        out.write(encode(ticket))
        out.flush()
        os.fsync(out)
    if os.name != "nt":
        directory = os.open(host.journal, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


def delivered(host, ticket, result):
    base, through = position(ticket["at"], host.project)
    expect = dict(reviewer=ticket["actor"], event=through+1, revision=base+1,
                  request=ticket["request"], digest=ticket["digest"], change=ticket["change"])
    require(encode(expect) == encode(result), "unmatched publication")
    return dict(delivery="published", request=ticket["request"], publication=result,
                recheck=not u.next_pin(host, ticket["at"], result["event"], 1))


def dispatch(host, ticket):
    # Do not fall back to unguarded publication, even if an older writer rejects these flags.
    with TemporaryDirectory() as directory:
        path = Path(directory) / "change.json"
        path.write_bytes(encode(ticket["change"]))
        try:
            result = host.native("publish", str(path), "--digest", ticket["digest"],
                                 "--request", ticket["request"], "--expect-pin", ticket["at"],
                                 "--expect-reviewer=" + ticket["actor"])
            return delivered(host, ticket, result)
        except INCOMPLETE:
            return dict(delivery="unknown", request=ticket["request"],
                        next="Check the journaled request with recover-rule before previewing again.")


def rule(host, *, approve=None, at=None, request_id=None, action="settle", **spec):
    require((approve is None and at is None and request_id is None) or
            (approve is not None and at and request_id), "approve the exact preview")
    initial = host.head()
    pin, actor = initial["pin"], initial["actor"]
    cfg = authorize(host, actor)
    policy = digest(cfg)
    require(at is None or at == pin, "cutoff changed, preview again")
    spec.update(request_id=request_id or str(uuid.uuid4()), action=action)
    prior = history(host, pin, claim_id(**selector(spec)))
    change, page = candidate(host, pin, cfg, spec, prior[-1] if prior else None)
    terms = decode(dict(change=change))
    require(actor == terms["reviewer"] and u.clock() <= terms["until"], "reviewer or validity changed")
    native = preview_native(host, change)
    approval = digest([pin, actor, native, page["causes"], page["records"]])
    stale = host.head() != initial or u.clock() > terms["until"] or digest(host.stewardship) != policy
    if approve is None:
        return dict(at=pin, request=dict(spec, at=pin), digest=approval, change=change,
                    prior=prior[-1] if prior else None,
                    records=page["records"], causes=page["causes"], stale=stale)
    require(not stale and approval == approve, "preview changed, no dispatch")
    ticket = dict(request=spec["request_id"], project=host.project, actor=actor, destination=host.destination,
                  digest=native, approval=approval, reporter=host.reporter, change=change, at=pin)
    journal(host, ticket)
    return dispatch(host, ticket)


def recover(host, *, request):
    """Read-only reconciliation. Never replay a possibly stale approval as a new write."""
    require(host.journal is not None, "need a private review outbox")
    path = host.journal / ("rule-" + u.receipt_id(request))
    require(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1 and
            path.stat().st_size <= 8_000_000, "unknown review request")
    ticket = json.loads(path.read_bytes(), object_pairs_hook=unique)
    initial = host.head()
    authorize(host, initial["actor"])
    require((ticket["request"], ticket["project"], ticket["destination"], ticket["actor"], ticket["reporter"]) ==
            (request, host.project, host.destination, initial["actor"], host.reporter), "wrong recovery context")
    all_reviews = history(host, initial["pin"], ticket["change"]["claim"]["id"])
    for row in all_reviews:
        if row["reviewer"] == ticket["actor"] and row["request"] == request:
            return delivered(host, ticket, row)
    _, approved = position(ticket["at"], host.project)
    _, now = position(initial["pin"], host.project)
    return dict(delivery="not_published" if now > approved else "unknown", request=request,
                at=initial["pin"], next="No matching publication at this pin. Check any in-flight dispatch.")


def access(host):
    return digest([host.project, host.destination, getattr(host, "use_id", None), host.stewardship,
                   getattr(host, "view", None), VERSION, u.DECODER])


class Current:
    """Only the host creates this short-lived reading, never a caller or saved report."""

    def __init__(self, host, initial, use, assigned, page, permission, boundaries=()):
        self.host, self.initial, self.use = host, initial, use
        self.assigned, self.page = assigned, page
        self.permission, self.boundaries = permission, boundaries
        self.until = None

    def check(self, host, use, pin):
        require(self.host is host and self.use == use and self.initial["pin"] == self.page["at"] == pin
                and self.permission == access(host), "different grant, assignment or cutoff")
        require(self.until is None or u.clock() <= self.until, "expired while preparing return")
        return self.assigned

    def interval(self, host, before, pin):
        self.check(host, self.use, pin)
        if before not in self.boundaries or pin not in self.boundaries:
            u.interval(host, before, pin)


def standing(host, *, use, obligation, premise, anchor, at=None, review=None, evidence=False):
    """Check the latest claim and authorized scope again at the requested cutoff, even on a quiet read."""
    return _standing(host, use, obligation, premise, anchor, at, review, evidence=evidence)


def _standing(host, use, obligation, premise, anchor, at, review, snapshot=None, evidence=False):
    which = dict(use=use, obligation=obligation, premise=premise, anchor=anchor)
    cid = claim_id(**which)
    require(review is None or (type(review) is int and review > 0), "expected a review revision")
    require(type(evidence) is bool, "expected evidence flag")
    initial = snapshot.initial if snapshot else host.head()
    cfg = authorize(host, initial["actor"])
    require(use in cfg["uses"], "ungranted use")
    policy = digest(cfg)
    pin = initial["pin"] if at is None else text(at)
    result = dict(at=pin, claim=cid, review=None, terms=None, reasons=[], effective=False,
                  historical=pin != initial["pin"])
    check = "history"
    explanation = dict(format=1, selector=which, requested=review)
    try:
        pubs = history(host, pin, cid)
        require(pubs, "no ruling")
        chosen = pubs[-1]
        result["review"] = chosen["revision"]
        require(review is None or chosen["revision"] == review, "superseded or absent review")
        terms = decode(chosen)
        require(selector(terms) == which, "different scope")
        base, end = position(terms["approved"], host.project)
        require((base+1, end+1, terms["request_id"], terms["reviewer"]) ==
                (chosen["revision"], chosen["event"], chosen["request"], chosen["reviewer"]),
                "mismatched approval cutoff or reviewer")
        check = "withdrawal"
        require(terms["action"] != "withdraw", "withdrawn")
        check = "expiry"
        require(u.clock() <= terms["until"], "expired")
        check = "authority"
        if evidence:
            grant = cfg["uses"][use]
            mandate = delegated(grant, which)
            if mandate.get("definition") != terms["definition"]:
                check = "policy"
            elif (grant.get("registration") != terms["registration"] or
                  grant["binding"] != terms["binding"]):
                check = "recipient"
        spec = dict(which, **{k: terms[k] for k in
                             ("action", "request_id", "proposal", "branches", "grounds", "unknown", "next", "until")})
        prior = pubs[-2] if len(pubs) > 1 else None
        expected, approved = candidate(host, terms["approved"], cfg, spec, prior)
        require(encode(expected) == encode(chosen["change"]), "changed authority, original evidence or standing")
        check = "recipient"
        _, reg, epoch, grant = snapshot.check(host, use, pin) if snapshot else assignment(host, pin, use, cfg)
        require(terms["registration"] == epoch and terms["registration_digest"] == digest(reg),
                "changed use or assignment")
        # Bound the interval separately from the size of the historical prefix.
        check = "interval"
        _, through = position(pin, host.project)
        require(0 <= through - end <= MAX_INTERVAL, "incomplete interval, renew the review")
        if snapshot:
            snapshot.interval(host, terms["approved"], pin)
        else:
            u.interval(host, terms["approved"], pin)
        check = "coverage"
        keys = evidence_keys(reg, grant)
        page = snapshot.page if snapshot else trace(host, at=pin, seeds=keys)
        if evidence:
            explanation.update(owner_evidence.comparison(cfg, approved, page, keys, end))
            if explanation["current"]["complete"]:
                check = "contest"
        current, _, _ = closure(host, pin, reg, grant, spec, page)
        check = "membership"
        require(current == terms["accounts"], "changed evidence, inspect current accounts")
        check = "authority"
        final = host.head()
        result.update(head=final["pin"], historical=pin != final["pin"])
        require(final["actor"] == cfg["actor"] and digest(host.stewardship) == policy and
                delegated(grant, spec)["reviewer"] == terms["reviewer"],
                "authority changed")
        check = "currency"
        require(at is not None or not result["historical"], "head advanced, recheck standing")
        check = "expiry"
        require(u.clock() <= terms["until"], "expired")
        if snapshot:
            snapshot.until = terms["until"]
        result.update(terms=terms, effective=True)
    except ValueError as exc:
        result["reasons"].append(str(exc) if type(exc) is ValueError else "unavailable catalog or claim")
    except INCOMPLETE:
        result["reasons"].append("incomplete coverage or invalid review, inspect exact history")
    if evidence:
        # A suspended result can also disclose the reached inventory. Check
        # authority on that path even if closure failed before normal release.
        if not result["effective"]:
            final = host.head()
            require(final["actor"] == cfg["actor"] and digest(host.stewardship) == policy,
                    "authority changed")
            result.update(head=final["pin"], historical=pin != final["pin"])
        explanation.update(blocked_by=None if result["effective"] else check,
                           current_authority=result["effective"] and not result["historical"])
        result["catalog"] = explanation
        require(len(encode(result)) <= 8_000_000, "incomplete catalog, narrow the scope")
    return result


def handle(host, role, command):
    args = dict(command)
    op = args.pop("op")
    require(not any(k.startswith("_") for k in args), "unsupported internal argument")
    if op == "extend" and role in ("read", "contribute"):
        require("submit" not in args, "role controls contribution")
        return extend(host, submit=role == "contribute", **args)
    if op == "trace" and role in ("read", "contribute", "maintain"):
        require(not {"seeds", "audit"} & args.keys(), "unsupported search")
        return trace(host, **args)
    if op == "rule" and role == "maintain":
        return rule(host, **args)
    if op == "recover-rule" and role == "maintain":
        return recover(host, **args)
    if op == "standing" and role in ("read", "maintain", "use"):
        require(role != "use" or args["use"] == host.use_id, "wrong use")
        return standing(host, **args)
    if op == "agenda" and role == "maintain":
        return agenda(host, **args)
    if op == "return-use" and role == "use":
        return revisit(host, **args)
    if op == "log-return" and role == "use":
        return delivery(host, **args)
    raise ValueError("operation not permitted")


ORDER = ("contested", "reliance", "due", "blocked", "recurrence")
BLOCKERS = {"fork", "objection", "reply"}


def agenda(host, *, uses=None, subjects=None):
    """Rank explicit opportunities and dated owner reports. No inference from visits."""
    head = host.head()
    cfg = authorize(host, head["actor"])
    pin = head["pin"]
    permission = access(host)
    order = cfg.get("order", list(ORDER))
    u.strings(order)
    require(set(order) == set(ORDER), "expected a priority permutation")
    require(bool(uses) != bool(subjects), "give named uses or subjects")
    u.strings(uses or subjects)
    selected = set(uses or [])
    errors = []
    if subjects:
        require(len(subjects) <= 16, "split the agenda")
        candidates = trace(host, seeds={"term:upkeep:subject:" + s for s in subjects}, at=pin)
        errors.extend(c for c in candidates["causes"] if c["kind"] not in BLOCKERS)
        for row in candidates["records"]:
            v = row["value"]
            if v and v["kind"] == "opportunity" and set(v["subjects"]).intersection(subjects):
                if v["use"] in cfg["uses"]:
                    selected.add(v["use"])
                elif not any(c["kind"] == "ungranted" for c in errors):
                    errors.append(dict(kind="ungranted"))
    require(len(selected) <= 16, "split the agenda")
    entries = []
    for use in sorted(selected):
        try:
            assigned = assignment(host, pin, use, cfg)
            steps, reg, epoch, grant = assigned
            result = trace(host, at=pin, seeds=evidence_keys(reg, grant))
            problems = [c for c in result["causes"] if c["kind"] not in BLOCKERS]
            if problems:
                errors.append(dict(use=use, kind="coverage", causes=problems))
            current = steps[next(i for i, (r, _) in enumerate(steps) if r == epoch):]
            last = next(((r, v) for r, v in reversed(current) if v["kind"] == "decision"), None)
            reliance = last[1]["position"] if last else "unknown"
            signals = {}
            if last:
                signals["reliance"] = dict(position=reliance, receipt=last[0], date=last[1]["date"])
            notifications = [r for r, v in current if v["kind"] == "delivery"]
            if notifications:
                signals["last_delivery"] = notifications[-1]
            open_issues = [c for c in result["causes"] if c["kind"] in BLOCKERS]
            checked = []
            for m in grant.get("mandates", []):
                if any(c.get("anchor") == m["anchor"] for c in open_issues):
                    read = Current(host, head, use, assigned, result, permission)
                    status = _standing(host, at=pin, use=use, review=None, snapshot=read,
                                       **{k: m[k] for k in IDENTITY[1:]})
                    checked.append(dict({k: status[k] for k in ("claim", "review", "effective", "reasons")},
                                        **{k: m[k] for k in IDENTITY[1:]}))
            unresolved = []
            for issue in open_issues:
                related = [s for s in checked if s["anchor"] == issue.get("anchor")]
                if not related or not all(s["effective"] for s in related):
                    unresolved.append(issue)
            if unresolved:
                signals["contested"] = unresolved
            now = u.clock()
            if reg["return_at"] <= now:
                signals["due"] = dict(receipt=epoch, return_at=reg["return_at"], deadline=reg["deadline"])
            # Optional, host-supplied lists pair distinct keys with their evidence.
            for k in ("blocked", "recurrence"):
                if k in grant:
                    refs = grant[k]
                    require(isinstance(refs, dict) and all(text(n) and text(ref) for n, ref in refs.items()),
                            "give distinct entries and their source references")
                    signals[k] = refs
            rank = dict(reliance={"relied": 2, "provisional": 1}.get(reliance, 0),
                        contested=int(bool(unresolved)), due=int(reg["return_at"] <= now <= reg["deadline"]),
                        blocked=len(signals.get("blocked", {})), recurrence=len(signals.get("recurrence", {})))
            entries.append(dict(use=use, epoch=epoch, reasons=signals, rank=[rank[k] for k in order],
                                deadline=reg["deadline"], expired=now > reg["deadline"], standing=checked,
                                unknown=[k for k in ("reliance", "blocked", "recurrence") if k not in signals],
                                incomplete=bool(problems)))
        except INCOMPLETE:
            errors.append(dict(use=use, kind="unavailable, closed or competing assignment"))
    entries.sort(key=lambda e: (e["expired"], [-n for n in e["rank"]], e["deadline"], e["use"]))
    return dict(at=pin, order=order, items=entries, errors=errors, stale=host.head() != head,
                scope="Registered uses in the declared catalog. No proof of unrecorded work or owner effect.")


def consequence(host, use, pin, selection, name, snapshot, explain):
    if selection is None:
        if name is None:
            return None, None, None
        import application
        pair = application.checked(host, name=name, review=None, at=pin, evidence=True, snapshot=snapshot)
        return dict(question=name, applied=False, reasons=pair["reasons"]), pair, None
    fields(selection, "use obligation premise anchor review")
    require(selection["use"] == use and type(selection["review"]) is int, "wrong review or use")
    if name is not None:
        import application
        app = host.view["focus"]["applications"][text(name)]
        require(app["selector"] == selector(selection), "wrong obligation")
        require(selection["review"] > 0, "select a reviewed revision")
        pair = application.checked(host, name=name, review=selection["review"], at=pin,
                                   evidence=explain, snapshot=snapshot)
        require(pair["at"] == pin and pair["selector"] == selector(selection), "different application")
        return dict(selection=selection, review=pair["review"], applied=pair["applied"],
                    reasons=pair["reasons"]), pair, None
    status = _standing(host, at=pin, snapshot=snapshot, evidence=explain, **selection)
    return dict(selection=selection, review=status["review"], effective=status["effective"],
                reasons=status["reasons"]), None, status.get("catalog")


def revisit(host, *, use, current, selection=None, name=None, evidence=False, _log=None):
    require(text(use) == host.use_id, "wrong or missing decision grant")
    require(type(evidence) is bool, "expected evidence flag")
    permission = access(host)
    initial = host.head()
    cfg = authorize(host, initial["actor"])
    pin = initial["pin"]
    assigned = assignment(host, pin, use, cfg)
    steps, reg, epoch, grant = assigned
    require(current == u.binding(reg), "verify the current owner, route and artifact")
    previous = next((v["assessment"] for _, v in reversed(steps)
                     if v["kind"] == "delivery" and v["assessment"]["decoder"] == VERSION), None)
    since = previous["at"] if previous else reg["assessment"]["at"]
    require(0 <= position(pin, host.project)[1] - position(since, host.project)[1] <= MAX_INTERVAL,
            "incomplete interval, verify the outstanding handoff")
    keys = evidence_keys(reg, grant)
    boundaries = set()
    page = trace(host, seeds=keys, at=pin, before=since, _boundaries=boundaries)
    read = Current(host, initial, use, assigned, page, permission, boundaries)
    disposition, pair, catalog = consequence(host, use, pin, selection, name, read, evidence)
    if _log is not None:
        _log.append(read)
    inventory = accounts(page)
    binding = dict(source=current["source"], revision=current["revision"])
    versions = dict(meaning=digest([binding, reg["question"], reg["premises"], name,
                                    pair and pair["proof"]]),
                    access=digest([cfg["audience"], cfg["actor"], cfg["generation"], grant["audience"]]),
                    recipient=digest([epoch, current, reg["deadline"]]),
                    disposition=digest(disposition), coverage=digest(sorted(keys)))
    material = None
    if pair is not None:
        material = {k: pair.get(k) for k in ("original", "under", "gaps", "remaining", "selected", "premise")}
        if "accounts" in pair and (selection is None or "accounts" in host.view["queries"][pair["question"]]["scope"]):
            # The full pin stays in the answer. A log or response alone
            # cannot be the reason to deliver an otherwise identical result.
            versions["meaning"] = digest([binding, reg["question"], reg["premises"], name])
            versions.update({"account." + k: v for k, v in pair["accounts"]["versions"].items() if k != "pin"})
        elif "accounts" in pair:
            # Opting into an explanation of a v1 question must not create
            # another delivery. Keep the existing v1 terminal fingerprints.
            for phase in ("original", "under"):
                if material.get(phase):
                    material[phase] = owner_evidence.legacy(material[phase])
    incomplete = [c for c in page["causes"] if c["kind"] not in BLOCKERS]
    summary = dict(at=pin, decoder=VERSION, coverage="Declared catalog and explicit review",
                   versions=versions, evidence=digest(inventory), matches=len(inventory),
                   support=digest(material), reading=None, gaps=[digest(incomplete)] if incomplete else [])
    u.check_assessment(summary)
    changed = [k for k in versions if not previous or previous["versions"].get(k) != versions[k]]
    changed += [k for k in ("evidence", "support", "gaps") if not previous or previous[k] != summary[k]]
    draft = digest([use, {k: v for k, v in summary.items() if k != "at"}])
    last = next((v for _, v in reversed(steps)
                 if v["kind"] == "delivery" and v["assessment"]["decoder"] == VERSION), None)
    repeat = last is not None and last["draft"] == draft
    result = dict(at=pin, use=use, registration=epoch, current=current, previous=steps[-1][0],
                  deadline=reg["deadline"], evidence=inventory, changed=changed, disposition=disposition,
                  causes=page["causes"], assessment=summary, checked=pair, draft=draft, repeat=repeat,
                  scope="Draft only. Inspect the exact accounts before acting. Catalog leads confer no support.")
    if evidence or pair and "accounts" in pair:
        if pair is None:
            result["catalog"] = catalog or dict(current=owner_evidence.catalog(cfg, page, keys))
        result["changes"] = owner_evidence.reasons(previous, summary, changed)
        require(len(encode(result)) <= 8_000_000, "incomplete return, narrow the scope")
    final = host.head()
    require(final["actor"] == initial["actor"], "account changed while preparing return")
    read.check(host, use, pin)
    stale = final != initial
    expired = u.clock() > reg["deadline"]
    result.update(stale=stale, expired=expired, hold=bool(stale or expired or repeat or incomplete))
    return result


def delivery(host, *, use, current, previous, draft, message, report, selection=None, name=None, evidence=False):
    """Record an actual delivery. A draft, refusal or failed attempt cannot serve as a receipt."""
    fields(message, "survives uncertainty check")
    fields(report, "source revision passage date authority")
    actor, policy = text(host.stewardship["actor"]), digest(host.stewardship)
    log = []
    state = revisit(host, use=use, current=current, selection=selection, name=name, evidence=evidence, _log=log)
    require(previous == state["previous"] and draft == state["draft"] and not state["repeat"] and
            not state["stale"] and not state["assessment"]["gaps"], "refresh the handoff")
    read, = log
    steps, reg, _, _ = read.check(host, use, state["at"])
    require(steps[-1][1]["date"] <= report["date"] and report["authority"] == current["authority"],
            "check action date and current authority")
    value = dict(message, **report, kind="delivery", use=use, subjects=reg["subjects"],
                 conditions=reg["conditions"], previous=previous, draft=draft, assessment=state["assessment"])
    note = u.finding(value)
    head = host.head()
    require(head["pin"] == state["at"] and head["actor"] == actor and digest(host.stewardship) == policy,
            "fresh evidence or authority changed, recheck before recording")
    read.check(host, use, state["at"])
    result = host.dispatch(note, actor=actor)
    result.update(missed=report["date"] > reg["deadline"],
                  recheck=result["delivery"] != "received" or not u.next_pin(host, state["at"], result["event"]))
    return result
