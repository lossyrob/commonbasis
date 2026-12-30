"""Opt-in, bounded specialist requests. The host selects grants, storage and definitions."""
from contextlib import closing
import json
import re
import sqlite3
import time

from compare import fields, require, text, unique
from investigate import digest, encode
from relations import identifiers
import focus_brief as brief
import inquiry
import projection
import support
import upkeep


FULL = 8_000_000
LIMIT = 4_000_000
UNAVAILABLE = "Reading unavailable. Check access or supply authorized pinned inputs to reconstruct."


def policy(host):
    require(isinstance(host.view, dict), "configure a focused view")
    config = host.view.get("focus")
    fields(config, "", ("descriptions", "variants", "history", "ttl", "budget", "applications"))
    if "ttl" in config or "budget" in config:
        ttl, budget = config.get("ttl"), config.get("budget")
        require(type(ttl) is int and type(budget) is int and 0 < ttl <= 86400 and 0 < budget <= LIMIT,
                "expected a retention lifetime and byte limit")
    if "history" in config:
        require(isinstance(config["history"], list) and
                all(re.fullmatch("[0-9a-f]{64}", text(k)) for k in config["history"]),
                "expected historical question digests")
    return config


def allowed(host, spec, config):
    """Require current rights to the exact question, even on historical inspection."""
    try:
        name = spec["name"]
        if name is not None:
            current = inquiry.recipe(host.view, name=name)
        else:
            current = inquiry.recipe(host.view, **{k: spec[k] for k in
                                                   ("sql", "params", "definitions", "key", "proof")})
        require(not spec["scope"] or current["scope"], UNAVAILABLE)
        require(digest(current) == digest(spec) or digest(spec) in config.get("history", []),
                UNAVAILABLE)
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError(UNAVAILABLE) from exc


class Scratch:
    """Private, explicitly enabled, time- and byte-bounded results. No access via SQL."""

    def __init__(self, context, config, cost, access):
        root, self.grant, _ = context
        self.path = root / "focus.sqlite"
        self.config = config
        self.cost = cost
        self.access = access
        self.expires = []

    def key(self, ticket):
        require(re.fullmatch("[a-zA-Z0-9_.-]{1,80}", text(ticket)), "invalid request ID")
        return digest([self.grant, ticket])

    def load(self, key):
        require("budget" in self.config and re.fullmatch("[0-9a-f]{64}", text(key)), UNAVAILABLE)
        if not self.path.exists():
            return None
        with closing(projection.store(self.path)) as db:
            row = db.execute("SELECT created,expires,body,checksum FROM readings WHERE id=?", (key,)).fetchone()
        if not row:
            return None
        created, expires, raw, checksum = row
        self.cost["retrieved"] += len(raw)
        deadline = min(expires, created + self.config["ttl"])
        require(created <= time.time() < deadline and len(raw) <= self.config["budget"], UNAVAILABLE)
        value = json.loads(raw, object_pairs_hook=unique)
        require(digest([key, created, expires, value]) == checksum and
                value["grant"] == self.grant, UNAVAILABLE)
        self.expires.append(deadline)
        return value

    def put(self, key, command, pair, result):
        now = time.time()
        # A comparison can include material from its predecessor. Repeated
        # refreshes must not silently extend the lifetime of that disclosure.
        expires = min([now + self.config["ttl"], *self.expires])
        require(now < expires, UNAVAILABLE)
        item = dict(command=digest(command), grant=self.grant, access=self.access, query=pair[0],
                    response_format=2,
                    answer=pair[1], response=result)
        raw = encode(item)
        budget = self.config["budget"]
        if len(raw) > budget:
            return False
        with closing(projection.store(self.path)) as db:
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS readings(id TEXT PRIMARY KEY,created,expires,body,checksum)")
            db.execute("DELETE FROM readings WHERE expires<=? OR created<=?", (now, now-self.config["ttl"]))
            left = budget-len(raw)
            for i, (saved, size) in enumerate(db.execute(
                    "SELECT id,length(body) FROM readings ORDER BY created DESC,id").fetchall()):
                if i >= 63 or size > left:
                    db.execute("DELETE FROM readings WHERE id=?", (saved,))
                else:
                    left -= size
            db.execute("INSERT INTO readings VALUES (?,?,?,?,?)",
                       (key, now, expires, raw, digest([key, now, expires, item])))
            db.commit()
        self.cost["retained"] += len(raw)
        self.expires.append(expires)
        return True


def orient(db, view, clue, cost):
    key = upkeep.execution_id(clue) if isinstance(clue, dict) else text(clue)
    require(len(key.encode()) <= 512, "narrow the clue")
    probes = ("events.receipt", "events.source", "subjects.subject", "knowledge.execution_id",
              "knowledge.source", "conditions.condition", "mentions.identity", "reviews.claim", "names.label")
    found, excess = {}, []
    for name in probes:
        table, column = name.split(".")
        rows = db.execute(f"SELECT event FROM {table} WHERE {column}=? LIMIT 9", (key,)).fetchall()
        cost["planning"] += 1 + len(rows)
        if len(rows) > 8:
            excess.append(name)
        if rows:
            found[name] = sorted({n for n, in rows[:8]})
    config = view["focus"]
    catalog = view.get("queries", {})
    require(len(catalog) <= 256, "narrow the catalog")
    linked = set()
    for event in set().union(*found.values()):
        cost["planning"] += 1
        receipt, = db.execute("SELECT receipt FROM events WHERE event=?", (event,)).fetchone()
        if receipt:
            linked.add(receipt)
    questions = []
    for name, item in catalog.items():
        cost["planning"] += 1
        description = config.get("descriptions", {}).get(name, "")
        matches = [reason for reason, value in (("name", name), ("description", description))
                   if key.casefold() in value.casefold()]
        scope = item.get("scope") or {}
        origins = scope.get("origins", {})
        executions = scope.get("executions", {})
        cost["planning"] += len(origins) + len(executions)
        if any(v.get("receipt") in linked or v.get("claim") == key for v in origins.values()):
            matches.append("bound source")
        if any(v and upkeep.execution_id(v) == key for v in executions.values()):
            matches.append("execution")
        if matches:
            questions.append(dict(name=name, checked=bool(item.get("scope")), matched=matches,
                                  description=description, variants=sorted(config.get("variants", {}).get(name, {}))))
    questions.sort(key=lambda x: ("name" not in x["matched"], x["name"]))
    if len(questions) > 8:
        excess.append("questions")
    result = dict(clue=key, event_ids=found, questions=questions[:8], overflow=excess, probes=list(probes),
                  bounds="Indexed exact matches, up to 8 events per key. Names and descriptions by substring.",
                  expense="Point probes over the verified prefix. Cold import reads the complete interval.",
                  joins=["event joins events.event (integer)", "refs.target joins events.receipt (UUID)",
                         "inputs.target joins events.event. Only inputs.part marks a selected excerpt.",
                         "knowledge.execution_id is a digest, not a run name."],
                  skipped="No body scan, semantic expansion or support check. Pending text is a lead only.")
    require(len(encode(result)) <= 16384, "narrow the descriptions")
    return result


def opened(db, event, cost, part=None):
    row = db.execute("SELECT kind,receipt,source,source_revision,body FROM events WHERE event=?",
                     (event,)).fetchone()
    require(row, "source absent at cutoff")
    kind, receipt, source, revision, note = row
    a, b = support.span(note, part)
    cost["original_bytes"] += len(note[a:b].encode())
    require(cost["original_bytes"] <= FULL, "split the selected originals")
    if kind == "publication":
        source, revision = db.execute("SELECT claim,revision FROM reviews WHERE event=?", (event,)).fetchone()
    return dict(status="opened", kind=kind, event=event, receipt=receipt, source=source,
                revision=revision, note=note[a:b], part=part)


def original(db, spec, proof, key, cost):
    scope = spec["scope"]
    require(scope and key in scope["evidence"]["sources"], "unknown source")
    evidence = scope["evidence"]
    declaration = dict(description=evidence["sources"][key],
                       claims={k: record["claims"][key] for k, record in evidence["records"].items()
                               if key in record["claims"]})
    link = scope.get("origins", {}).get(key)
    if not link:
        return dict(status="supplied", declaration=declaration)
    if "receipt" in link:
        event = next((r["event"] for r in proof["leads"] if r["receipt"] == link["receipt"]), None)
        if event is not None:
            return dict(opened(db, event, cost, link.get("part")), declaration=declaration)
    else:
        review = db.execute("SELECT event FROM reviews WHERE claim=? AND revision=?",
                            (link["claim"], link["review"])).fetchone()
        if review:
            selected = [dict(opened(db, r["target"], cost, r["part"]), review=r["revision"],
                             disposition=r["disposition"])
                        for r in proof["selections"] if r["claim"] == link["claim"]
                        and r["revision"] <= link["review"]]
            return dict(opened(db, review[0], cost), declaration=declaration, selections=selected)
    return dict(status="unavailable", binding=link, declaration=declaration)


def alternatives(config, spec, name):
    """Only opt-in host hypotheses. No new population, exclusions or objections."""
    source = spec["proof"] or spec["name"]
    options = config.get("variants", {}).get(source, {})
    require(spec["scope"] and text(name) in options, "variation unavailable")
    variant = options[name]

    def fixed(scope):
        # Keep identifiers, raw origins and all existing disputes. Vary only
        # declared assertion lists and host rules, never the project records.
        evidence = scope["evidence"]
        records = {k: dict(v, claims=None) for k, v in evidence["records"].items()}
        return dict(scope, libraries=None, evidence=dict(evidence, records=records))

    require(fixed(variant) == fixed(spec["scope"]), "hypothetical changed fixed inputs")
    return variant


class Session:
    """One grant lock and one physical refresh per distinct cutoff in the batch."""

    def __init__(self, host, context, config, cost, access):
        self.host = host
        self.context = context
        self.config = config
        self.cost = cost
        self.scratch = Scratch(context, config, cost, access)
        self.pin = self.prefix = self.expected = None

    def open(self, pin):
        if pin != self.pin:
            prefix = projection.refresh(self.host, *self.context, pin, verify=self.cost, expected=self.expected)
            self.pin, self.prefix = pin, prefix[:3]
            self.cost["passes"].append(prefix[3])
        return self.prefix

    def evaluate(self, spec, pin):
        self.cost["planning"] += 1
        prefix = self.open(pin)
        costs = self.cost["passes"][-1]
        extra = {"decoded": 0}
        value = inquiry.evaluate(self.host, spec, pin, *prefix, extra)
        for k, n in extra.items():
            costs[k] = costs.get(k, 0) + n
        require(len(encode(value)) <= FULL, "narrow the query or support population")
        return spec, value

    def identity(self, answer):
        return digest([self.context[1], answer])

    def prior(self, ref, query, *, fallback=None):
        fields(ref, "at digest", ["key"])
        pin = text(ref["at"])
        cached = self.scratch.load(ref["key"]) if "key" in ref else None
        if cached:
            spec, answer = cached["query"], cached["answer"]
            allowed(self.host, spec, self.config)
            if query is not None:
                require(digest(inquiry.recipe(self.host.view, **query)) == digest(spec), UNAVAILABLE)
            require(answer["at"] == pin and self.identity(answer) == ref["digest"], UNAVAILABLE)
            self.expected = (projection.position(pin, self.host.project)[1], answer["chain"])
            return spec, answer
        if query is None:
            query = fallback
        require(query is not None, UNAVAILABLE)
        spec, answer = self.evaluate(inquiry.recipe(self.host.view, **query), pin)
        require(self.identity(answer) == ref["digest"], UNAVAILABLE)
        return spec, answer

    def expand(self, before, *, query=None, uses=None, sources=None, events=None, vary=None,
               traces=None, offset=0, limit=0, reference=None):
        spec, answer = self.prior(before, query)
        proof, at = answer["support"], answer["at"]
        path, chain, _ = self.open(at)
        require(answer["chain"] == chain, UNAVAILABLE)
        names, keys = (identifiers(value) if value is not None else [] for value in (uses, sources))
        ids = events if events is not None else []
        require(isinstance(ids, list) and all(type(n) is int and n > 0 for n in ids), "expected event IDs")
        require(len(names)+len(keys)+len(ids) <= 64, "split the batch")
        require(type(offset) is type(limit) is int and 0 <= limit <= 100 and offset >= 0, "invalid page")
        result = dict(at=at, selected=brief.select(proof, names), gaps=answer["gaps"],
                      inspected="Opened records and declarations. Verify original sources independently.",
                      rows=answer["matches"][offset:offset+limit], total=len(answer["matches"]))
        if proof and "accounts" in proof:
            result["accounts"] = proof["accounts"]
        if traces is not None:
            require(proof and isinstance(traces, list) and 0 < len(traces) <= 8, "narrow the traces")
            tree = dict(brief.branches(proof))
            result["traces"] = [dict(id=t, result=tree[tuple(t)]) for t in traces]
        with closing(projection.store(path)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("PRAGMA trusted_schema=OFF")
            result["originals"] = {key: original(db, spec, proof, key, self.cost) for key in keys}
            result["events"] = [opened(db, n, self.cost) for n in ids]
            result["opposing"] = []
            if proof:
                result["challenges"] = proof["challenges"]
                rivals = [lead for lead in proof["leads"]
                          if lead.get("withhold") or lead.get("open_for") or lead["kind"] == "objection"]
                result["opposing"] = [opened(db, lead["event"], self.cost) for lead in rivals[:16]]
                result["unopened"] = [lead["event"] for lead in rivals[16:]]
            if vary is not None:
                scope = alternatives(self.config, spec, vary)
                other = support.check(db, scope, at, context=self.host.view)
                cost = self.cost["passes"][-1]
                for k in ("candidates", "decoded"):
                    cost[k] = cost.get(k, 0) + other[k]
                result["variation"] = dict(hypothetical=vary, definition=other["definition"],
                                           selected=brief.select(other, names), gaps=other["gaps"],
                                           obligations=brief.grouped(other),
                                           changed_records=[k for k, v in scope["evidence"]["records"].items()
                                                            if v != spec["scope"]["evidence"]["records"][k]],
                                           rules_changed=scope["libraries"] != spec["scope"]["libraries"],
                                           changes=brief.effects(proof, other, self.cost))
            if reference is not None:
                import reference as evidence
                result["reference"] = evidence.issue(db, reference, spec, answer, result)
        return result

    def investigate(self, op, *, query=None, before=None, prior_query=None, at=None,
                    save=False, request_id=None, retry=False):
        require(type(save) is bool and (request_id is not None) == save, "save requires a request ID")
        require(type(retry) is bool and (save or not retry), "redelivery requires a saved request")
        require((op == "refresh-focus") == (before is not None), "expected a prior reference for refresh")
        require(before is not None or prior_query is None, "unexpected prior query")
        command = dict(op=op, query=query, before=before, prior_query=prior_query, at=at,
                       save=save, request_id=request_id)
        key = self.scratch.key(request_id) if save else None
        if save:
            prior = self.scratch.load(key)
            if prior:
                # Comparison replies also carry earlier material. Any change
                # to the host policy requires a newly authorized computation.
                require(prior.get("response_format") == 2 and prior["access"] == self.scratch.access
                        and digest(command) == prior["command"],
                        UNAVAILABLE)
                allowed(self.host, prior["query"], self.config)
                answer = prior["answer"]
                _, chain, decoder = self.open(answer["at"])
                require(chain == answer["chain"] and answer["versions"]["decoder"] == decoder
                        and answer["versions"]["evaluator"] == support.evaluator(prior["query"]["scope"])
                        and answer["versions"]["engine"] == inquiry.ENGINE, UNAVAILABLE)
                return prior["response"]
            require(not retry, UNAVAILABLE)

        pin = self.context[2] if at is None else text(at)
        if before is not None:
            old = self.prior(before, prior_query, fallback=query)
            require(projection.position(old[1]["at"], self.host.project)[1] <=
                    projection.position(pin, self.host.project)[1], "backwards comparison")
            if query is None:
                query = (dict(name=old[0]["name"]) if old[0]["name"] else
                         {k: old[0][k] for k in ("sql", "params", "key", "proof", "definitions")})
        require(isinstance(query, dict), "supply a question")
        spec = inquiry.recipe(self.host.view, **query)
        current = self.evaluate(spec, pin)
        if before is not None and old[1]["at"] == pin:
            require(old[1]["chain"] == current[1]["chain"], UNAVAILABLE)
        ref = dict(at=pin, digest=self.identity(current[1]))
        if save:
            ref["key"] = key
        if hasattr(self.host, "inspect_focus"):
            self.host.inspect_focus(*current)
        result = brief.card(*current, ref)
        if before is not None:
            fixed, matrix = inquiry.crossed(old, current, self.evaluate)
            result["changes"] = brief.comparison(old, fixed, current, self.cost)
            if matrix:
                result["changes"]["matrix"] = matrix
        require(len(encode(result)) <= FULL, "narrow the comparison")
        require(digest(self.host.view) == self.scratch.access, UNAVAILABLE)
        if save and not self.scratch.put(key, command, current, result):
            ref.pop("key")
            result["retention"] = "over budget, supply the exact query to reconstruct"
        return result

    def run(self, op, request):
        if op == "orient":
            fields(request, "clue", ["at"])
            pin = text(request.get("at", self.context[2]))
            with closing(projection.store(self.open(pin)[0])) as db:
                db.execute("PRAGMA query_only=ON")
                return dict(at=pin, **orient(db, self.host.view, request["clue"], self.cost))
        if op == "expand":
            return self.expand(**request)
        require(op in ("focus", "refresh-focus"), "unknown specialist operation")
        return self.investigate(op, **request)


def handle(host, op, request):
    initial = host.cost.copy()
    cost = host.focus_cost = dict(passes=[], authorization=0, planning=0, validation_steps=0, original_bytes=0,
                                  continuity=0, continuity_bytes=0, comparison=0, retrieved=0, retained=0)
    try:
        release = {}
        config = policy(host)
        grant = digest(host.view)
        with projection.measured(cost), projection.locked(host, release=release) as context:
            cost["authorization"] += 1
            require(grant == digest(host.view), UNAVAILABLE)
            session = Session(host, context, config, cost, grant)
            result = session.run(op, request)
        cost["authorization"] += 1
        require(grant == digest(host.view) and all(time.time() < expiry for expiry in session.scratch.expires),
                UNAVAILABLE)
        head = release["head"]
        if result["at"] != head:
            require(projection.position(head, host.project)[1] >
                    projection.position(result["at"], host.project)[1], UNAVAILABLE)
            result["later"] = head
            if "brief" in result:
                result["brief"]["later"] = head
        require(len(encode(result)) <= FULL, "split the selected branches")
        return result
    except (OSError, sqlite3.Error) as exc:
        raise ValueError("private read failed, freshness unknown, verify grant and rebuild") from exc
    finally:
        for k in ("calls", "bytes"):
            cost[k] = host.cost[k] - initial[k]
        for k in ("pages", "candidates", "decoded", "writes", "refresh_steps", "query_steps"):
            cost[k] = sum(part.get(k, 0) for part in cost["passes"])
