"""Single-request adapter for a host-registered CommonBasis tool."""
import argparse
import sqlite3
import sys
from time import monotonic
import uuid

import basis
import consultation
from compare import fields, require, text
from investigate import digest, encode
import projection
import stewardship
import upkeep as u
from participate_guard import Guard, BuildMismatch


PAGE = 6
LIMIT = "Only catalog matches and linked history. Verify originals, scope and later challenges independently."
NARROW = "Try an exact source, subject or distinctive term. A miss does not settle the question."


def source(row):
    if row["value"]:
        return row["value"]
    f = row["finding"]
    return dict(source=f["source"], revision=f["source_revision"], passage=f["note"], kind="note")


def open_read(pin, receipt):
    return dict(op="open", at=pin, receipt=receipt)


def catalog(guard, op, args):
    host = guard.host
    if op == "open":
        fields(args, "receipt at")
        pin = text(args["at"])
        target = u.receipt_id(args["receipt"])
        page = stewardship.trace(host, at=pin, receipt=target, _batch_keys=True)
        item, = [row for row in page["records"] if row["receipt"] == target]
        value = source(item)
        related = {r["receipt"]: r["event"] for r in page["records"] if r["receipt"] != target}
        return dict(at=pin, account=item, forks=page["forks"], causes=page["causes"], gaps=page["gaps"],
                    opportunity="unknown unless established independently",
                    links=sorted(u.links(value)) if item["value"] else [],
                    reads=[open_read(pin, ref) for ref in related], scope=LIMIT)
    fields(args, "question clue", ["at", "offset"])
    text(args["question"])
    clue = text(args["clue"])
    require(len(clue.encode()) <= 512 and u.words(clue), "narrow clue")
    offset = args.get("offset", 0)
    require(type(offset) is int and offset >= 0, "invalid page")
    at = text(args.get("at", guard.initial))
    if at != guard.initial:
        require(host.head(at)["pin"] == at, "check cutoff")
    page = stewardship.trace(host, at=at, clue=clue, source=clue, subject=clue, _batch_keys=True)
    records = page["records"]
    # Rank for navigation only. Keep the complete fork and gap warnings on every page.
    terms = u.words(clue)
    question = u.words(args["question"])

    def rank(row):
        value = source(row)
        words = u.words(" ".join([value["passage"], value.get("proposition", ""),
                                 value["source"] or "", *value.get("subjects", [])]))
        direct = value["source"] == clue or clue in value.get("subjects", [])
        return direct, len(terms & words), len(question & words), row["event"]

    records.sort(key=rank, reverse=True)
    items, reads, previews = [], [], []
    notices = {}
    for row in records:
        v = row["value"]
        if v:
            refs = u.links(v)
            reason = v["kind"]
        else:
            relation = row["finding"].get("relation") or {}
            refs, reason = relation.values(), next(iter(relation), None)
        for rid in refs:
            notice = dict(receipt=row["receipt"], kind=reason)
            if (row.get("finding") or {}).get("part"):
                notice["partial"] = True
            notices.setdefault(rid, []).append(notice)
    for r in records[offset:offset + PAGE]:
        v = source(r)
        item = dict(receipt=r["receipt"], kind=v["kind"], source=v["source"], revision=v["revision"],
                    matched=r["matched"], excerpt=(v.get("proposition") or v["passage"])[:240],
                    review="whole" if r["whole_reviewed"] else "partial" if r["reviews"] else "none")
        for key in ("rivals", "check", "previous"):
            if v.get(key):
                item[key] = v[key]
        items.append(item)
        detail = dict(v, part=(r.get("finding") or {}).get("part"))
        previews.append(consultation.preview(detail, item["review"], notices.get(r["receipt"], ())))
        reads.append(open_read(at, r["receipt"]))
    gaps = list(page["gaps"])
    try:
        found = host.find(clue, at)
        questions = found.get("questions", [])
        if found.get("incomplete"):
            gaps.append("Narrow the clue for saved questions.")
        reads.extend(q["read"] for q in questions if "read" in q)
    except stewardship.INCOMPLETE:
        questions = []
        gaps.append("Saved question lookup incomplete.")
    if offset + PAGE < len(records):
        reads.append(dict(args, op="look", offset=offset + PAGE, at=at))
    if guard.can("full-prefix"):
        reads.append(dict(op="orient", at=at, clue=clue))
    result = dict(at=at, matches=items, total=len(records), saved=questions, reads=reads,
                forks=page["forks"], causes=page["causes"], gaps=gaps, scope=LIMIT, next=NARROW)

    return consultation.add_previews(result, previews)


def forecast(page, refs, predecessor):
    direct, reviews, uses, successors = [], set(), set(), []
    for row in page["records"]:
        v = row["value"]
        if v and v["previous"] and v["previous"] == predecessor:
            successors.append(row["receipt"])
        if v and u.links(v) & refs:
            direct.append(row["receipt"])
        if v and "use" in v:
            uses.add(v["use"])
        reviews.update(r["event"] for r in row["reviews"])
    return dict(direct=direct, reviews=sorted(reviews), possible_uses=sorted(uses),
                successors=successors, creates_fork=bool(predecessor and successors),
                gaps=page["gaps"], causes=page["causes"],
                limits="Reach outside these links unknown. No reliance inferred or notification sent.")


def draft(guard, args):
    host, pin = guard.host, guard.initial
    if "words" in args:
        fields(args, "words", ["source", "revision", "kind"])
        sentence = dict(args)
        if "kind" in sentence:
            kind = sentence.pop("kind")
            require(kind in ("observation", "proposal", "interpretation"), "choose a sentence kind")
            sentence["words"] = "[" + kind + "] " + text(sentence["words"])
        note = basis.plain(**sentence)
        # Source-less notes are discoverable by distinctive words.
        key = "source:" + args["source"] if args.get("source") else "text:" + note["note"]
        rows = host.read(pin, [key])["reports"]
        return note, dict(at=pin, note=note, mode="sentence", repeats=[
            r["receipt"] for r in rows if r["finding"] == note])
    fields(args, "changes", ["at", "mode", "receipt", "original", "aliases"])
    require(isinstance(args["changes"], dict), "give changed fields")
    changes = dict(args["changes"])
    ref = args.get("receipt")
    mode = args.get("mode", "observe")
    require(args.get("at", pin) == pin, "refresh at the current cutoff")
    if ref is None:
        require(mode == "observe" and "original" in args and "aliases" not in args and
                changes.get("kind", "observation") == "observation", "record the observation first")
        original = args["original"]
        if not changes:
            changes = dict(kind="observation")
        preview = stewardship.extend(host, at=pin, original=original, changes=changes)
        old = original
    else:
        require("at" in args and "original" not in args, "give a pinned predecessor")
        old_row, = host.read(pin, ["receipt:" + u.receipt_id(ref)])["reports"]
        old = u.decode(old_row) or source(dict(value=None, finding=old_row["finding"]))
        if mode == "correct":
            kind = "refinement" if old["kind"] in ("interpretation", "refinement") else old["kind"]
        elif mode == "alternative":
            kind = "interpretation"
        else:
            require(mode == "cite", "choose a relationship")
            kind = changes.get("kind", "observation")
            require(kind in ("observation", "objection"), "choose an observation or objection")
        require(changes.get("kind", kind) == kind, "wrong record kind for relationship")
        preview = stewardship.extend(host, at=pin, receipt=ref, changes=dict(changes, kind=kind),
                                     aliases=args.get("aliases"))
    value = preview["record"]
    if mode == "correct":
        value["previous"] = ref
    note = u.finding(value)
    u.references(host, pin, value)
    refs = u.links(value)
    seeds = {"term:" + key for key in u.terms(value)} | {"receipt:" + key for key in refs}
    seeds.add("source:" + value["source"])
    if value["execution"]:
        identity = u.execution_id(value["execution"])
        seeds.update({"word:" + identity, "mention:" + identity})
    page = stewardship.trace(host, at=pin, seeds=seeds, _batch_keys=True)
    require(not any(c["kind"] == "coverage" for c in page["causes"]), "incomplete forecast")
    repeats = [row["receipt"] for row in page["records"] if row["value"] == value]
    inherited = {k: value[k] for k in preview["inherited"] if old.get(k) == value[k]}
    changed = {k: dict(before=old.get(k), after=v) for k, v in value.items() if old.get(k) != v}
    return note, dict(at=pin, record=value, mode=mode, inherited=inherited, changed=changed,
                      changed_bindings=preview["changed_bindings"], repeats=repeats,
                      reach=forecast(page, refs, value["previous"]), status=preview["status"])


def contribution(guard, op, args):
    if op == "recover":
        fields(args, "request")
        with guard.journal() as db:
            return guard.reconcile(db, args["request"])
    if op == "decline":
        fields(args, "")
        return dict(delivery="declined")
    if op == "submit":
        fields(args, "draft request confirm")
        data = args["draft"]
        request = u.receipt_id(args["request"])
    else:
        data = args
        request = str(uuid.uuid4())
    permission = "sentence" if "words" in data else "findings"
    require(guard.can(permission), "no contribution grant")
    note, result = draft(guard, data)
    body = [data, request, result, note, guard.actor]
    if op == "submit":
        require(not result["repeats"], "existing receipt")
        guard.authenticate("submit", body, args["confirm"])
        return guard.dispatch(note, result["at"], request, permission)
    # Add preview guidance after sealing so older confirmations retain their exact binding.
    seal = guard.seal("submit", body)
    result["kind"] = result.get("record", {}).get("kind", data.get("kind", "sentence"))
    result["review"] = "Inspect shared review via open. Private delivery status is separate."
    pending = guard.pending_for(note)
    if pending:
        result.update(pending=pending, recover=dict(op="recover", request=pending["request"]))
    elif not result["repeats"]:
        result["submit"] = dict(op="submit", draft=data, request=request, confirm=seal)
    result["decline"] = dict(op="decline")
    result["reuse"] = [open_read(result["at"], receipt) for receipt in result["repeats"]]
    return result


def focused(guard, op, args):
    """Offer selectors from the complete current proof, independent of card truncation."""
    require(guard.can("full-prefix"), "projection requires a grant")
    host = guard.host
    if op == "orient":
        result = basis.handle(host, "read", dict(args, op=op))
        result["reads"] = [dict(op="focus", at=result["at"], query=dict(name=q["name"]))
                           for q in result["questions"]]
        return result, None
    fields(args["query"], "name")
    if op == "expand":
        fields(args, "query before", ["uses", "sources", "events", "traces", "limit", "offset", "vary"])
    elif op == "refresh-focus":
        fields(args, "query before", ["at"])
    else:
        fields(args, "query", ["at"])
    if "before" in args:
        before = args["before"]
        fields(before, "at digest")
    current = []
    host.inspect_focus = lambda spec, answer: current.append((spec, answer))
    result = basis.handle(host, "read", dict(args, op=op))
    if op == "expand":
        for row in result.get("accounts", {}).get("reached", {}).values():
            for key in ("destination", "generation"):
                row["identity"].pop(key, None)
        return result, None
    (spec, answer), = current
    proof = answer["support"]
    query, ref = args["query"], result["ref"]
    groups = []
    if proof:
        groups.extend(("uses", k) for k in proof["uses"])
        groups.extend(("sources", k) for k in spec["scope"]["evidence"]["sources"])
        groups.extend(("events", k["event"]) for k in proof["leads"])
    reads = []
    for n in range(0, max(1, len(groups)), 48):
        read = dict(op="expand", query=query, before=ref)
        for kind, key in groups[n:n+48]:
            read.setdefault(kind, []).append(key)
        if n == 0 and result["rows"]:
            read.update(limit=min(result["rows"], 16))
        reads.append(read)
    reads.append(dict(op="refresh-focus", before=ref, query=query))
    result.update(reads=reads, unopened=len(groups),
                  inspect="Expand for exact uses, citation rules, originals and opposing passages.")
    return result, (spec, answer)


def current_answer(guard, query):
    """Recompute from today's authorized definitions and history, even at an unchanged cutoff."""
    import focus_brief
    from inquiry import stable
    d = guard.decision
    require(d and query == dict(name=d["question"]), "no current mandate")
    at = guard.initial
    steps = u.journey(guard.host, d["use"], at)
    if "registration" in d or steps:
        reg = u.opportunity(steps)
        epoch = next(r for r, v in reversed(steps) if v["kind"] == "opportunity")
        require(epoch == d.get("registration") and d["until"] <= reg["deadline"] and
                reg["question"] == d["question"] and
                all(d[k] == v for k, v in u.binding(reg).items()), "registration moved")
    card, (spec, answer) = focused(guard, "focus", dict(query=query, at=at))
    proof = answer["support"]
    require(proof and not answer["gaps"] and not proof["gaps"], "unavailable evidence")
    use = d["use"]
    target = proof["uses"][use]["use"]
    require(all(d[k] == target[k] for k in ("source", "revision")), "artifact changed")
    selected = focus_brief.select(proof, [use])[use]
    scope = spec["scope"]
    # Pin and physical prefix identify the reading. Compare only the reached
    # evidence and actual coverage to avoid reopening a use on unrelated arrivals.
    static = stable(proof)
    accounts = static.pop("accounts", None)
    versions = dict(evidence=digest([scope["evidence"], proof["leads"], proof["selections"]]),
                    binding=digest([scope.get("origins"), scope["executions"]]),
                    rule=digest([scope["checks"], scope["libraries"]]),
                    coverage=digest(proof["coverage"]))
    if accounts:
        require(proof["accounts"]["versions"]["pin"] == at, "stale reader")
        versions.update({k: v for k, v in accounts["versions"].items() if k != "pin"})
    versions.update(definition=digest(spec), readers=digest(answer["versions"]),
                    search=digest([answer["columns"], answer["matches"], answer["coverage"]]),
                    support=digest(static), mandate=digest(d))
    card["selected"] = selected
    prepared = dict(at=at, query=query, use=use, recipient=d["recipient"], until=d["until"],
                    versions=versions, shown=digest(card), chain=answer["chain"], issued=u.clock())
    if guard.can("record"):
        prepared["selected"] = selected
    prepared["seal"] = guard.seal("prepared", prepared)
    return card, prepared


def decision(guard, op, args):
    d = guard.decision
    require(d, "decision unavailable")
    query = dict(name=d["question"])
    again = dict(op="prepare", query=query)
    pin = guard.initial
    if u.clock() >= d["until"]:
        return dict(hold=True, reasons=["expired"], at=pin)
    if op == "prepare":
        fields(args, "query")
        card, prepared = current_answer(guard, args["query"])
        return dict(at=pin, answer=card, prepared=prepared,
                    scope="Conditional draft. Check again immediately before choosing.")
    if op == "record":
        fields(args, "prepared choice")
        require(guard.can("record"), "owner or authorized recorder only")
    else:
        fields(args, "prepared")
    previous = dict(args["prepared"])
    seal = previous.pop("seal")
    guard.authenticate("prepared", previous, seal)
    previous_end = projection.position(previous["at"], guard.host.project)[1]
    require(previous_end <= projection.position(pin, guard.host.project)[1] and
            previous["issued"] <= u.clock(), "history or clock moved back")
    if previous["query"] != query or previous["versions"]["mandate"] != digest(d):
        return dict(hold=True, reasons=["mandate"], at=pin, refresh=again)
    card, current = current_answer(guard, query)
    prior, now = previous["versions"], current["versions"]
    reasons = [k for k in sorted(prior.keys() | now.keys()) if prior.get(k) != now.get(k)]
    if previous["at"] == pin and previous["chain"] != current["chain"]:
        reasons.append("history")
    if reasons:
        return dict(hold=True, reasons=reasons, at=pin, refresh=again)
    if op == "record":
        choice = args["choice"]
        fields(choice, "date position grounds source revision passage")
        u.instant(choice["date"])
        require(previous["issued"] <= choice["date"] <= u.clock() and choice["position"] in ("relied", "provisional", "rejected")
                and all(text(v) for v in choice.values()), "invalid choice")
        item = dict(prepared=args["prepared"], decision=d, choice=choice, actor=guard.actor, at=pin)
        key = digest(item)
        with guard.journal() as db:
            guard.verify(pin)
            require(u.clock() < d["until"], "expired")
            db.execute("INSERT OR IGNORE INTO choices VALUES(?,?,?)", (key, guard.identity, encode(item)))
        return dict(at=pin, recorded=key, scope="Reported choice only. Verify delivery and effect separately.")
    return dict(hold=False, reasons=[], at=pin, current=current, answer=card,
                scope="Current conditional guidance. The owner decides whether to rely.")


def handle(guard, command):
    require(isinstance(command, dict), "one object required")
    args = dict(command)
    op = text(args.pop("op"))
    if op in ("account", "revisit-account"):
        import decision_account
        # Subsequent journal reads already authenticate the entire profile.
        if op == "account" and "entry_version" in args:
            require("journal" not in args and args.pop("entry_version") == digest(guard.profile.get("entry", {})),
                    "changed entry, consult again")
        result = decision_account.handle(guard, op, args)
        if "entry_version" in command:
            for name in ("retry", "next"):
                if (result.get(name) or {}).get("op") == "account":
                    result[name]["entry_version"] = command["entry_version"]
    elif op == "design":
        import design
        result = design.handle(guard, command)
    elif op in consultation.OPS:
        result = consultation.handle(guard, command)
    elif op in ("open", "look"):
        result = catalog(guard, op, args)
    elif op in ("ask", "why"):
        result = basis.handle(guard.host, "read", command)
    elif op in ("orient", "focus", "refresh-focus", "expand"):
        result, _ = focused(guard, op, args)
    elif op in ("resume", "expand-return", "prepare-return", "check-return", "record-return"):
        import resume
        result = resume.handle(guard, op, args)
    elif op in ("prepare", "check", "record"):
        require(not {"returning", "results_through"}.intersection(guard.decision or {}),
                "use the current return mandate")
        result = decision(guard, op, args)
    else:
        require(op in ("preview", "submit", "recover", "decline"), "unsupported operation")
        result = contribution(guard, op, args)
    protected = op in ("prepare", "check", "record", "prepare-return", "check-return", "record-return")
    head = guard.verify(guard.initial if protected or op == "preview" else None)
    if protected and u.clock() >= guard.decision["until"]:
        return dict(hold=True, reasons=["expired"], at=head)
    if result.get("at", head) != head:
        if op == "account" and "offer" in args and result.get("later") != head:
            return decision_account.moved(guard, args, head)
        result["later"] = head
        if op == "revisit-account":
            return dict(hold=True, at=result["at"], later=head, gaps=["Recheck the current cutoff before use."])
    return result


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--profile", required=True)
    options = parser.add_mutually_exclusive_group()
    for flag in ("validate", "register", "pending", "measure", "exercise", "exercise-history", "register-stdio"):
        options.add_argument("--" + flag, action="store_true")
    options.add_argument("--close-unattempted", metavar="REQUEST")
    options.add_argument("--stdio", metavar="PROFILE_DIGEST")
    args = parser.parse_args(argv)
    exercising = args.exercise or args.exercise_history
    code, op, guard = 0, None, None
    started = monotonic()
    try:
        if args.stdio is not None:
            import participant_stdio
            return participant_stdio.serve(args.profile, args.stdio)
        if not (args.validate or args.register or args.register_stdio or exercising or
                args.pending or args.close_unattempted):
            request = sys.stdin.buffer.read(basis.CAP + 1)
            command = basis.strict(request)
            require(isinstance(command, dict), "one object required")
            op = command.get("op")
        guard = Guard(args.profile)
        if args.register_stdio:
            import participant_stdio
            result = dict(mcpServers=dict(commonbasis=participant_stdio.registration(guard)))
        elif args.close_unattempted:
            result = guard.close_unattempted(args.close_unattempted)
            guard.verify()
        elif args.pending:
            result = guard.pending()
            guard.verify()
        elif args.validate or args.register or exercising:
            result = dict(valid=True, at=guard.verify(), permissions=sorted(guard.permissions))
            if args.register or exercising:
                result.update(argv=[sys.executable, "-I", sys.argv[0], "participate", "--profile", args.profile],
                              env=dict(COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off",
                                       SIMPLEX_HOME=guard.profile["home"]),
                              input="one JSON object on stdin", output="one JSON object on stdout")
            if exercising:
                from participant_setup import exercise
                result = exercise(guard, result, history=args.exercise_history)
        else:
            result = handle(guard, command)
        raw = encode(result)
        require(len(raw) <= basis.CAP, "split this request")
        if args.measure:
            work = dict(native=guard.host.cost, focus=getattr(guard.host, "focus_cost", None),
                        private_reads=guard.reads, request_bytes=len(request), response_bytes=len(raw),
                        elapsed_ms=round(1000 * (monotonic() - started)))
            # A history read reports its local work here, beside the result. The report must
            # never cost an answer its transport. Omit it, rather than report zero, unless
            # the whole measured line still fits with it.
            local = getattr(guard.host, "history_cost", None)
            raw = encode(dict(result=result, work=work if local is None else dict(work, history=local)))
            if local is not None and len(raw) >= basis.CAP:
                raw = encode(dict(result=result, work=work))
    except BuildMismatch:
        code = 1
        outcome = dict(delivery="unknown") if guard and guard.possible else dict(attempt="not_dispatched")
        raw = encode(dict(hold=True, **outcome, reasons=["unapproved build"]))
    except stewardship.INCOMPLETE + (sqlite3.Error,):
        code = 1
        result = dict(hold=True, reasons=["Unavailable or changed. Verify grant, inputs and cutoff."])
        if op in ("submit", "recover", "record", "record-return"):
            result.update(delivery="unknown", next="Reconcile the original request with the host.")
        raw = encode(result)
    sys.stdout.buffer.write(raw + b"\n")
    if code:
        raise SystemExit(code)
