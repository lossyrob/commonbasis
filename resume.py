"""Reproduce an earlier use, compare against a fresh reading and check the displayed advice."""
from contextlib import closing
import json
import re
import sqlite3

from compare import fields, require, text, unique
import focus
import focus_brief
import inquiry
from investigate import digest, encode
import projection
import upkeep as u


LIMIT = 6000
CELLS = ("old/old", "old/new", "new/old", "new/new")


def fingerprint(value):
    require(re.fullmatch("[0-9a-f]{64}", text(value)), "expected a digest")
    return value


def validate(inputs):
    """Host-owned declaration. No caller-supplied paths, overrides or executable rules."""
    fields(inputs, "format objective scope why rule artifact sources", ["design"])
    require(type(inputs["format"]) is int and inputs["format"] == 1 and
            type(inputs.get("design", False)) is bool, "unsupported return definition")
    for k in ("objective", "scope", "why", "rule", "artifact"):
        text(inputs[k])
    sources = inputs["sources"]
    require(isinstance(sources, list) and 0 < len(sources) <= 64, "declare the external sources")
    for item in sources:
        fields(item, "source revision digest", ["receipt", "finding"])
        text(item["source"])
        text(item["revision"])
        fingerprint(item["digest"])
        require(("receipt" in item) == ("finding" in item), "incomplete source binding")
        if "receipt" in item:
            u.receipt_id(item["receipt"])
            fingerprint(item["finding"])


def subject(query):
    if "receipt" in query:
        fields(query, "receipt consumer through")
        require(type(query["through"]) is int and 0 <= query["through"] < 2**63, "exact result count required")
        return u.receipt_id(query["receipt"]), text(query["consumer"])
    fields(query, "name use")
    return text(query["name"]), text(query["use"])


def history(host, name, version):
    current = inquiry.recipe(host.view, name)
    require(current["scope"], "specify a checked question")
    if version is None or version == digest(current):
        return current
    # The operator must still grant the old definition under a catalog alias,
    # and explicitly allow its digest as a historical version of this question.
    if version in focus.policy(host).get("history", []):
        for alias in host.view["queries"]:
            candidate = dict(inquiry.recipe(host.view, alias), name=name)
            if candidate["scope"] and digest(candidate) == version:
                focus.allowed(host, candidate, focus.policy(host))
                return candidate
    return None


def source_page(db, pin, offset, limit):
    """Challenge even the choice of question, starting from unranked originals."""
    require(type(offset) is type(limit) is int and offset >= 0 and 0 < limit <= 100, "invalid page")
    total, = db.execute("SELECT count(*) FROM events").fetchone()
    require(0 <= offset <= total, "outside this prefix")
    rows = db.execute("SELECT raw FROM events WHERE event>? ORDER BY event LIMIT ?", (offset, limit))
    events = [json.loads(raw, object_pairs_hook=unique) for raw, in rows]
    return dict(at=pin, events=events, total=total,
                next=offset + len(events) if offset + len(events) < total else None)


def additional(db, sources, known):
    """Unlinked arrivals on the same source and replies outside a selected excerpt."""
    candidates = set()
    for name in sources - {None, u.SOURCE}:
        for sql in ("SELECT event FROM events WHERE source=?", "SELECT event FROM knowledge WHERE source=?"):
            for event, in db.execute(sql, (name,)):
                candidates.add(event)
                require(len(candidates) <= 10000, "split the source comparison")
    for event in known:
        for n, in db.execute("SELECT event FROM replies WHERE target=?", (event,)):
            candidates.add(n)
            require(len(candidates) <= 10000, "split the reply comparison")
    return sorted(candidates - known)


def plan(session, query, pin):
    host = session.host
    path, chain, _ = session.open(pin)
    result = host.native("reconcile", "--receipt", query["receipt"], "--at", pin,
                         "--results-through", str(query["through"]))
    require((result["receipt"], result["pin"], result["results_through"]) ==
            (query["receipt"], pin, query["through"]), "different retained reading")
    spec = result["plan"]
    use = result["consumers"][query["consumer"]]
    thread = {item["event"] for item in result["thread"]}
    with closing(projection.store(path)) as db:
        raw, = db.execute("SELECT raw FROM events WHERE receipt=?", (query["receipt"],)).fetchone()
        finding = json.loads(raw)["finding"]
        require(finding["source"] == spec["source"] and finding["evidence"]["retained"],
                "unbound plan source")
        review = additional(db, {spec["source"], *(x["source"] for x in spec["results"])}, thread)
        gaps = list(db.execute("SELECT event,reason FROM gaps ORDER BY event LIMIT 33"))
        if len(gaps) > 32:
            gaps[-1] = "More gaps. Inspect project sources."
    results = spec["results"]
    outcomes = {r["id"]: r for r in spec["outcomes"]}
    work = {}
    for key in use["needs"]:
        n = use["latest"].get(key)
        item = results[n - 1] if n else None
        work[key] = dict(state=item["state"] if item else "unverified")
        if item:
            work[key].update(by=[n, item["by"], item["source"], item["revision"]])
        if key in use["unproven"]:
            work[key]["check"] = outcomes[key]["check"]
    claims = {k: v["last_reviewed"] for k, v in result["records"].items()}
    rivals = {k: v["challenges"] for k, v in result["records"].items() if v.get("challenges")}
    summary = dict(artifact=[spec["source"], finding.get("source_revision")], question=spec["intent"],
                   use=query["consumer"], through=query["through"], prefix=result["prefix_sha256"],
                   work=work, missing_from=use["missing_from"], claims=claims, reconsider=use["reconsider"],
                   prerequisites={k: result["suggested_checks"][k]["question"]
                                  for k in use["unmapped_dependencies"]},
                   replies=result["thread"][1:], other=result["other_source_claims"], rivals=rivals,
                   review=review, gaps=gaps,
                   scope="Attributed results, declared needs, direct dependencies and exact sources. "
                         "Check replies, unmapped work and pending reports independently.")
    versions = dict(results=result["prefix_sha256"], claims=digest(result["records"]),
                    rule=digest(dict(spec, results=[])), replies=digest(result["thread"]),
                    coverage=digest([review, gaps, result["other_source_claims"]]))
    return dict(at=pin, chain=chain, query=query, answer=summary, versions=versions, full=result,
                blocked=bool(gaps or review or len(thread) > 1 or rivals or use["reconsider"]))


def obligation(item):
    state = item["withheld"]
    result = dict(state=state, impact=item["impact"], by=item["witnesses"],
                  work=item.get("work", "verify" if state != "supported" else "none_under_premises"))
    if item["stated"] != state or item["original"] != item["witnesses"]:
        result.update(stated=item["stated"], original=item["original"])
    if "trials" in item:
        result["trials"] = [
            dict(trial, attempts=[{k: v for k, v in attempt.items() if k in
                                   ("accounts", "failed", "unresolved", "withheld", "gap", "state")}
                                  for attempt in trial["attempts"]])
            for trial in item["trials"]["withheld"]]
    if "joins" in item:
        result["joins"] = item["joins"]
    return result


def engineering(session, query, pin, spec):
    _, raw = session.evaluate(spec, pin)
    proof = raw["support"]
    scope = spec["scope"]
    name, use = subject(query)
    checked = focus_brief.select(proof, [use])[use]
    artifact = checked["use"]
    brief = focus_brief.summary(spec, raw, focus_brief.grouped(proof))
    work = {key: obligation(checked[key]) for key in ("goal", "route")}
    for key, prefix in (("citations", "cite:"), ("requires", "requires:")):
        work.update({prefix + k: obligation(v) for k, v in checked[key].items()})
    known = {r["event"] for r in proof["leads"]}
    sources = {r.get("locator") or r.get("source") for r in proof["leads"]}
    sources.add(artifact["source"])
    with closing(projection.store(session.open(pin)[0])) as db:
        review = additional(db, sources, known)
    summary = dict(question=name, use=use, artifact=[artifact["source"], artifact["revision"]],
                   work=work, next=artifact["next"], coverage=proof["coverage"],
                   rows=len(raw["matches"]), exclusions=brief["exclusions"], other=brief["other_targets"],
                   contrary=brief["contrary"], gaps=brief["gaps"], review=review,
                   scope="Declared population and rules. Inspect exact-source leads and originals. "
                         "Filtered rows alone establish no support.")
    description = session.config.get("descriptions", {}).get(name)
    if description:
        summary["description"] = text(description)
    versions = dict(description=digest(description), rule=digest([scope["checks"], scope["libraries"]]),
                    population=digest(scope["population"]), evidence=digest(scope["evidence"]),
                    search=digest([spec["sql"], spec["params"], spec["key"], spec["definitions"],
                                   raw["columns"], raw["matches"]]),
                    coverage=digest([proof["coverage"], proof.get("outside"), review, brief["gaps"]]),
                    reasons=digest(inquiry.stable(proof)), definition=digest(spec),
                    reader=digest([raw["versions"][k] for k in ("engine", "decoder", "sqlite", "evaluator")]))
    if "accounts" in proof:
        versions.update({k: v for k, v in proof["accounts"]["versions"].items() if k != "pin"})
    blocked = bool(brief["gaps"] or review or not proof["coverage"]["complete"])
    return dict(at=pin, chain=raw["chain"], query=query, spec=spec, answer=summary, versions=versions,
                full=raw, blocked=blocked)


def external(guard, pin, current):
    """Verify store receipts. The operator independently attests external versions."""
    declared = guard.decision.get("returning")
    if not declared:
        return
    receipts = {s["receipt"] for s in declared["sources"] if "receipt" in s}
    for source in declared["sources"]:
        if "receipt" in source:
            key = source["receipt"]
            row, = guard.host.read(pin, ["receipt:" + key])["reports"]
            require(row["receipt"] == key and digest(row["finding"]) == source["finding"],
                    "changed original")
            original = u.decode(row)
            locator = ((original["source"], original["revision"]) if original else
                       (row["finding"].get("source"), row["finding"].get("source_revision")))
            require(locator == (source["source"], source["revision"]), "wrong original revision")
    if receipts:
        # An unchanged original does not establish its current standing. Include
        # later publications under the same claim even if every input changed.
        from consultation import linked
        versions, trail = linked(guard.host, pin, receipts)
        current["versions"]["standing"] = digest(versions)
        disputed = []
        for row in trail["records"]:
            v = row["value"]
            if v:
                affected = (v["previous"] in receipts or
                            (v["kind"] == "objection" and receipts.intersection(v["refs"])))
            else:
                relation = row["finding"].get("relation") or {}
                affected = "corroborates" not in relation and receipts.intersection(relation.values())
            if affected:
                disputed.append(row["receipt"])
        if disputed or trail["gaps"]:
            current["blocked"] = True
            current["answer"]["source_review"] = dict(replies=disputed, gaps=trail["gaps"])
    current["answer"]["objective"] = declared["objective"]
    current["answer"]["applies"] = declared["scope"]
    current["answer"]["why"] = declared["why"]
    current["answer"]["external"] = [declared["artifact"], declared["rule"]]
    current["versions"].update(objective=digest([declared[k] for k in ("objective", "scope", "why")]),
                               artifact=digest(declared["artifact"]), policy=digest(declared["rule"]),
                               sources=digest(declared["sources"]))
    if declared.get("design"):
        import design
        sources = {entry["source"]: entry["revision"] for entry in declared["sources"]}
        page = design.handle(guard, dict(op="design", at=pin, sources=sources))
        require(page["at"] == pin, "different design cutoff")
        current["versions"]["design"] = fingerprint(page["inventory"])
        current["answer"]["design"] = dict(inventory=page["inventory"], count=page["total"], gaps=page["gaps"])
        current["answer"]["design"].update(forks=page["forks"], coverage=page["coverage"])
        if page["gaps"] or page["forks"]:
            current["blocked"] = True


def reference(host, item):
    # Bind the complete underlying reading and compact decision facts, excluding
    # authority-specific annotations added only in the protected decision path.
    ref = dict(at=item["at"], query=item["query"], digest=digest([
        "return/1", host.view["audience"], item["query"], item["full"], item["chain"], item["answer"]]))
    if "spec" in item:
        ref["definition"] = digest(item["spec"])
        if "description" in item["answer"]:
            ref["description"] = item["answer"]["description"]
    return ref


def earlier(session, before, query, pin, guard):
    fields(before, "at query digest", ["definition", "description", "inputs", "seal", "incomplete"])
    require(("inputs" in before) == ("seal" in before), "unbound external context")
    if guard and "inputs" in before:
        signed = dict(before)
        seal = signed.pop("seal")
        guard.authenticate("return-inputs", signed, seal)
    name, _ = subject(query)
    prior, at = before["query"], text(before["at"])
    require(subject(prior) == subject(query) and prior.keys() == query.keys(), "different use")
    require(projection.position(at, session.host.project)[1] <= projection.position(pin, session.host.project)[1],
            "return precedes its baseline")
    if "receipt" in query:
        require("definition" not in before and "description" not in before and prior["through"] <= query["through"], "changed plan or earlier result")
        old = plan(session, prior, at)
    else:
        spec = history(session.host, name, fingerprint(before["definition"]))
        if spec is None:
            return None
        old = engineering(session, prior, at, spec)
        # Display context lives outside the query definition. Reconstruct the
        # authenticated old answer before comparing it with today's description.
        old["answer"].pop("description", None)
        if "description" in before:
            old["answer"]["description"] = text(before["description"])
        old["versions"]["description"] = digest(before.get("description"))
    if reference(session.host, old)["digest"] != fingerprint(before["digest"]):
        return None
    if "inputs" in before and guard:
        fields(before["inputs"], "objective artifact policy sources", ["design", "standing"])
        old["versions"].update({k: fingerprint(v) for k, v in before["inputs"].items()})
    return old


def expand(session, old, now, cell):
    require(cell in CELLS and (old or cell == "new/new"), "unavailable cell")
    facts = old if cell.startswith("old") else now
    rules = old if cell.endswith("old") else now
    if "spec" not in facts:
        require(facts["versions"]["rule"] == rules["versions"]["rule"], "different retained plan")
        return dict(at=facts["at"], cell=cell, reconciliation=facts["full"], versions=facts["versions"])
    spec, law = facts["spec"], rules["spec"]
    require(spec["scope"]["target"] == law["scope"]["target"], "incomparable targets")
    # Swap rules and filter only. Evidence, bindings and their population stay together.
    scope = dict(spec["scope"], **{k: law["scope"][k] for k in ("libraries", "checks")})
    mixed = dict(law, scope=scope)
    item = facts if mixed == spec else engineering(session, facts["query"], facts["at"], mixed)
    require(facts["chain"] == item["chain"], "changed evidence prefix")
    proof = item["full"]["support"]
    with closing(projection.store(session.open(item["at"])[0])) as db:
        originals = {key: focus.original(db, mixed, proof, key, session.cost)
                     for key in scope["evidence"]["sources"]}
    for row in proof.get("accounts", {}).get("reached", {}).values():
        for private in ("destination", "generation"):
            row["identity"].pop(private, None)
    return dict(at=item["at"], cell=cell, versions=item["versions"], premises=scope,
                selected=focus_brief.select(proof, [item["query"]["use"]]),
                originals=originals, reading=item["full"],
                scope="Crossed cells vary the checked rules and query only. Check applicability separately.")


def compare(old, now, before, assessed):
    answer = now["answer"]
    answer["assessment"] = assessed
    if old:
        left, right = old["versions"], now["versions"]
        changed = sorted(k for k in left.keys() | right.keys() if left.get(k) != right.get(k))
        prior, work = old["answer"]["work"], answer["work"]
        answer["changed"] = changed
        answer["since"] = old["at"]
        answer["previous"] = {k: prior.get(k) for k in sorted(prior.keys() | work.keys())
                              if prior.get(k) != work.get(k)}
        answer["repeat"] = ("Recheck changed premises and affected work." if changed else
                            "Same grounds. Reuse only within these premises.")
        if "spec" in now:
            answer["previous_rows"] = old["answer"]["rows"]
        if old["answer"]["artifact"] != answer["artifact"]:
            answer["previous_artifact"] = old["answer"]["artifact"]
    else:
        answer["changed"] = None
        answer["repeat"] = ("Earlier reading unavailable. Reconstruct from originals." if before else
                            "Fresh reading. No comparison.")
        if before:
            now["blocked"] = True
    if now["blocked"]:
        if before and not old:
            answer["baseline_gap"] = "Earlier reading unavailable. This is a fresh reading."
        for work in answer["work"].values():
            if "work" in work:
                work["work"] = "verify_coverage"
        answer["repeat"] = "Reconstruct or check unresolved coverage and contrary sources before relying."
        answer["incomplete"] = True
    if len(encode(answer)) > LIMIT:
        now["blocked"] = True
        now["answer"] = dict(incomplete=True, repeat="Essential details exceed budget. Expand the exact reading.")


def probe(ref):
    """A small request for an attempted reconstruction under today's definition."""
    return dict(at=ref["at"], query=ref["query"], version=digest(ref))


def run(session, op, args, guard, assessed):
    pin = session.context[2]
    if op == "expand-return" and args.get("cell") == "sources":
        fields(args, "cell", ["query", "at", "offset", "limit"])
        at = text(args.get("at", pin))
        with closing(projection.store(session.open(at)[0])) as db:
            return source_page(db, at, args.get("offset", 0), args.get("limit", 16)), None
    short = op == "resume" and args.keys() == {"probe"}
    compact = op == "resume" and args.keys() == {"before"}
    if short:
        require(guard is None, "use a full assessment for decisions")
        candidate = args["probe"]
        fields(candidate, "query at version")
        args = dict(query=candidate["query"])
    if compact:
        args = dict(args, query=args["before"]["query"])
    query = args["query"]
    name, _ = subject(query)
    before = args.get("before")
    if op == "expand-return":
        fields(args, "query cell", ["before"])
    else:
        fields(args, "query", ["before"])
    if short:
        at = text(candidate["at"])
        project = session.host.project
        require("name" in query and projection.position(at, project)[1] <= projection.position(pin, project)[1],
                "expected an earlier named reading")
        old = engineering(session, query, at, history(session.host, name, None))
        before = reference(session.host, old)
        if old["blocked"] or probe(before) != candidate:
            return dict(at=pin, incomplete=True, retry="Compare with the full earlier reference."), None
        compact = True
    else:
        old = earlier(session, before, query, pin, guard) if before is not None else None
    if "receipt" in query:
        now = plan(session, query, pin)
    else:
        now = engineering(session, query, pin, history(session.host, name, None))
    ref = reference(session.host, now)
    if guard:
        external(guard, pin, now)
    if op == "expand-return":
        return expand(session, old, now, args["cell"]), None
    if old:
        now["baseline"] = (old["at"], old["chain"])
    if before and "inputs" in before and not guard:
        now["answer"]["baseline_gap"] = "Use prepare-return to check external context."
        now["blocked"] = True
    if (compact and "incomplete" not in before and "inputs" not in before and old and not old["blocked"] and not now["blocked"] and
            old["versions"] == now["versions"] and digest(old["answer"]) == digest(now["answer"]) and
            len(encode(now["answer"])) + 512 < LIMIT):
        return dict(at=pin, unchanged=True), None
    compare(old, now, before, assessed)
    if now["blocked"]:
        ref["incomplete"] = True
    if "objective" in now["versions"]:
        ref["inputs"] = {k: now["versions"][k] for k in ("objective", "artifact", "policy", "sources", "design", "standing")
                         if k in now["versions"]}
        ref["seal"] = guard.seal("return-inputs", ref)
    result = dict(at=pin, ref=ref, answer=now["answer"])
    if "spec" in now and guard is None and not now["blocked"]:
        result["probe"] = probe(ref)
    return result, now


def calculate(host, op, args, guard=None, assessed=None):
    initial, access = host.cost.copy(), digest(host.view)
    cost = host.focus_cost = dict(passes=[], authorization=0, planning=0, validation_steps=0, original_bytes=0,
                                  continuity=0, continuity_bytes=0, comparison=0, retrieved=0, retained=0)
    try:
        release = {}
        with projection.measured(cost), projection.locked(host, release=release) as context:
            cost["authorization"] += 1
            session = focus.Session(host, context, focus.policy(host), cost, access)
            result, item = run(session, op, args, guard, assessed)
        cost["authorization"] += 1
        require(access == digest(host.view) and context[2] == release["head"], "refresh at the new cutoff")
        require(len(encode(result)) <= focus.FULL, "split the reading")
        return result, item
    except (OSError, sqlite3.Error) as exc:
        raise ValueError("private reading interrupted") from exc
    finally:
        for k in ("calls", "bytes"):
            cost[k] = host.cost[k] - initial[k]
        for k in ("pages", "candidates", "decoded", "writes", "refresh_steps", "query_steps"):
            cost[k] = sum(part.get(k, 0) for part in cost["passes"])


def read(host, op, args):
    return calculate(host, op, args)[0]


def reports(guard, db):
    """Only a dated owner report advances the local assessment. Reads never do."""
    d = guard.decision
    trail = u.journey(guard.host, d["use"], guard.initial)
    if "registration" in d or trail:
        reg = u.opportunity(trail)
        epoch = next(r for r, v in reversed(trail) if v["kind"] == "opportunity")
        require(epoch == d.get("registration") and d["until"] <= reg["deadline"] and
                reg["question"] == d["question"] and all(d[k] == v for k, v in u.binding(reg).items()),
                "registration moved")
    result = {}
    if trail:
        result["last_seen"] = trail[-1][1]["assessment"]["at"]
        for key, value in reversed(trail):
            if value["kind"] == "opportunity":
                break
            if value["kind"] == "decision":
                result["reported"] = dict(receipt=key, at=value["assessment"]["at"],
                                          date=value["date"], position=value["position"], grounds=value["grounds"])
                break
    if db is None:
        return result or None, None
    for key, raw in db.execute("SELECT id,body FROM choices WHERE profile=? ORDER BY rowid DESC", (guard.identity,)):
        row = json.loads(raw, object_pairs_hook=unique)
        require(digest(row) == key, "invalid private report")
        if any(row["decision"].get(k) != d.get(k) for k in
               ("question", "use", "owner", "registration", "authority")):
            continue
        result.update(at=row["prepared"]["at"], choice=row["choice"], recorded=key)
        return result, row.get("ref")
    return result or None, None


def verified_prefix(host, item, previous):
    """Check the native pages too, including the earlier cut on an intervening arrival."""
    expected = [(item["at"], item["chain"])]
    if previous:
        expected.append((previous["at"], previous["chain"]))
    if "baseline" in item:
        expected.append(item["baseline"])
    chain, old = digest(host.project), None
    for pin, wanted in sorted(set(expected), key=lambda pair: projection.position(pair[0], host.project)[1]):
        for page in projection.pages(host, old, pin):
            for event in page:
                chain = digest([chain, event])
        require(chain == wanted, "different history, verify generation and rebuild")
        old = pin


def protected(guard, db, op, args):
    d, pin = guard.decision, guard.initial
    require(d and guard.can("decision"), "decision grant required")
    if u.clock() >= d["until"]:
        return dict(hold=True, reasons=["expired"], at=pin)
    previous = None
    if op == "prepare-return":
        fields(args, "query", ["before"])
        request = dict(args)
    else:
        fields(args, "prepared answer" + (" choice" if op == "record-return" else ""))
        previous = dict(args["prepared"])
        seal = previous.pop("seal")
        guard.authenticate("resume", previous, seal)
        require(previous["issued"] <= u.clock() and projection.position(previous["at"], guard.host.project)[1] <=
                projection.position(pin, guard.host.project)[1], "history or clock moved back")
        if previous["shown"] != digest(args["answer"]):
            return dict(hold=True, reasons=["display"], at=pin)
        if previous["mandate"] != digest(d) or previous["until"] != guard.grant["until"]:
            return dict(hold=True, reasons=["mandate"], at=pin)
        request = previous["request"]
    require(subject(request["query"]) == (d["question"], d["use"]) and
            request["query"].get("through") == d.get("results_through"), "wrong use or result prefix")
    assessed, baseline = reports(guard, db)
    if baseline:
        request = dict(request, before=baseline)
    result, item = calculate(guard.host, "resume", request, guard, assessed)
    require(result["at"] == pin, "changed cutoff")
    verified_prefix(guard.host, item, previous)
    if item["blocked"]:
        response = dict(hold=True, at=pin, reasons=["incomplete"])
        if previous is None:
            response.update(result)
        return response
    answer = result["answer"]
    require(answer["artifact"] == [d["source"], d["revision"]], "artifact moved")
    versions = digest(item["versions"])
    # The display carries the versions even when two mandates lead to identical
    # prose. Keep the original display cutoff on a harmless later recheck.
    answer["display"] = dict(at=previous["at"] if previous else pin, owner=d["owner"],
                             recipient=d["recipient"], audience=guard.profile["audience"],
                             until=min(d["until"], guard.grant["until"]),
                             binding=digest([guard.identity, d, versions]))
    if len(encode(answer)) > LIMIT:
        return dict(at=pin, hold=True, reasons=["display too large"], incomplete=True)
    if previous is None:
        token = dict(at=pin, request=request, shown=digest(answer), mandate=digest(d), until=guard.grant["until"],
                     versions=versions, issued=u.clock(), chain=item["chain"], reading=result["ref"]["digest"])
        token["seal"] = guard.seal("resume", token)
        return dict(result, hold=False, prepared=token)
    if previous["versions"] != versions or previous["shown"] != digest(answer):
        return dict(hold=True, reasons=["inputs or assessment"], at=pin)
    if op == "check-return":
        return dict(hold=False, at=pin, reasons=[], scope="Checked display under stated premises. Owner decides.")
    choice = args["choice"]
    fields(choice, "date position grounds source revision passage")
    u.instant(choice["date"])
    require(previous["issued"] <= choice["date"] <= u.clock() and
            choice["position"] in ("relied", "provisional", "rejected") and
            all(text(v) for v in choice.values()), "invalid choice")
    # Record exactly the reading shown. The current pin records the distinct recheck.
    record = dict(prepared=args["prepared"], decision=d, choice=choice, actor=guard.actor, at=pin,
                  ref=dict(result["ref"], at=previous["at"], digest=previous["reading"]))
    if "inputs" in record["ref"]:
        original = record["ref"]
        original.pop("seal")
        original["seal"] = guard.seal("return-inputs", original)
    key = digest(record)
    guard.verify(pin)
    require(u.clock() < d["until"], "expired")
    db.execute("INSERT OR IGNORE INTO choices VALUES(?,?,?)", (key, guard.identity, encode(record)))
    return dict(at=pin, recorded=key, scope="Owner report only. Verify delivery and effect separately.")


def handle(guard, op, args):
    require(guard.can("full-prefix"), "full-prefix grant required")
    if op in ("resume", "expand-return"):
        return read(guard.host, op, args)
    require(op in ("prepare-return", "check-return", "record-return"), "unknown return operation")
    if guard.can("record"):
        with guard.journal() as db:
            return protected(guard, db, op, args)
    require(op != "record-return", "recording grant required")
    return protected(guard, None, op, args)
