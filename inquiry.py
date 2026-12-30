"""Bounded specialist reads. The host grants queries, the investigator chooses a question."""
from contextlib import closing
import json
import os
import re
import sqlite3

from compare import fields, require, text, unique
from investigate import digest, encode
import projection
import query_worker
import support
import evidence
import focus_brief


ENGINE = "inquiry/2"


def recipe(config, name=None, *, sql=None, params=None, definitions=None, key=None, proof=None):
    """Only host-selected scopes can produce a checked answer."""
    catalog = config.get("queries", {})
    if name is not None:
        require(all(arg is None for arg in (sql, params, definitions, key, proof)), "no overrides")
        require(text(name) in catalog, "unknown question")
        item = catalog[name]
    else:
        require(config.get("author") is True, "authored SQL requires a separate grant")
        item = dict(sql=text(sql), params={} if params is None else params,
                    definitions={} if definitions is None else definitions, key=[] if key is None else key)
        if proof is not None:
            require(text(proof) in catalog and catalog[proof].get("scope"), "unknown check")
            item["scope"] = catalog[proof]["scope"]
    fields(item, "sql", ("params", "definitions", "key", "scope"))
    keys = item.get("key", [])
    require(isinstance(keys, list) and all(text(k) for k in keys) and len(keys) == len(set(keys)),
            "expected unique result keys")
    return dict(name=name, proof=proof, sql=text(item["sql"]), params=item.get("params", {}),
                definitions=item.get("definitions", {}), key=keys, scope=item.get("scope"))


def stable(proof):
    if proof is not None:
        result = {k: v for k, v in proof.items()
                  if k not in ("through", "candidates", "decoded", "projection_rows", "evaluated")}
        if "accounts" in proof:
            result["accounts"] = evidence.stable(proof["accounts"])
            if "leads" in proof:
                result["leads"] = [r for r in proof["leads"] if not r["receipt"] or
                                   r["receipt"] in result["accounts"]["reached"]]
        return result


def keyed(keys, matches):
    require(keys, "supply stable result keys to compare")
    rows = {}
    for match in matches:
        require(all(match.get(k) is not None for k in keys), "missing key")
        identity = tuple(match[k] for k in keys)
        require(identity not in rows, "ambiguous result key")
        rows[identity] = match
    return rows


def delta(keys, before, after):
    left, right = keyed(keys, before["matches"]), keyed(keys, after["matches"])
    return dict(added=[k for k in right if k not in left],
                lost=[k for k in left if k not in right],
                changed=[k for k in right if k in left and left[k] != right[k]],
                support_changed=stable(before["support"]) != stable(after["support"]),
                gaps_changed=before["gaps"] != after["gaps"])


def read(host, context, request, at, costs):
    root, binding, head = context
    path, chain, decoder, cost = projection.refresh(host, root, binding, head, at)
    costs.append(cost)
    return evaluate(host, request, at, path, chain, decoder, cost)


def evaluate(host, request, at, path, chain, decoder, cost):
    """Evaluate on a locked, already verified physical prefix."""
    answer = query_worker.run(path, list(projection.TABLE), request["sql"],
                              request["params"], request["definitions"])
    cost["query_steps"] = answer["steps"]
    columns = answer["columns"]
    require(all(columns) and len(set(columns)) == len(columns), "name each column uniquely")
    matches = [dict(zip(columns, row)) for row in answer["rows"]]
    if request["key"]:
        require(set(request["key"]) <= set(columns), "missing key column")
        keyed(request["key"], matches)
    # No data from the exploratory SQL controls the supported uses or objections.
    with closing(projection.store(path)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        proof = None
        if request["scope"] is not None:
            proof = support.check(db, request["scope"], at, context=host.view)
            gaps = proof["gaps"]
        else:
            gaps = [f"event {event}: {reason}" for event, reason in
                    db.execute("SELECT event,reason FROM gaps ORDER BY event LIMIT 33")]
            if len(gaps) > 32:
                gaps[-1] = "further gaps, inspect the gaps relation"
    cost["candidates"] = proof["candidates"] if proof else 0
    cost["decoded"] += proof["decoded"] if proof else 0
    versions = dict(decoder=decoder, query=digest(request), engine=ENGINE, sqlite=sqlite3.sqlite_version,
                    evaluator=support.evaluator(request["scope"]), definitions=digest(request["definitions"]))
    if proof:
        versions["scope"] = proof["definition"]
        if "accounts" in proof:
            versions["accounts"] = digest(evidence.stable(proof["accounts"])["versions"])
    return dict(at=at, coverage=host.view["audience"], chain=chain, versions=versions,
                columns=columns, matches=matches, gaps=sorted(set(gaps)), support=proof,
                limits="Exploratory rows cover this filter only. A checked result is conditional "
                       "on the supplied population, premises and sources. Inspect material gaps.")


def retain(context, request, answer):
    root, binding, _ = context
    body = dict(grant=binding, request=request, answer=answer)
    data = encode(body)
    require(len(data) <= 4_000_000, "recipe too large")
    key = digest(body)
    path = root / (key + ".json")
    if path.exists():
        require(not path.is_symlink() and path.read_bytes() == data, "inconsistent saved reading")
    else:
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
    return key


def saved(host, context, key, expected=None):
    root, binding, _ = context
    require(re.fullmatch("[0-9a-f]{64}", text(key)), "invalid reading")
    path = root / (key + ".json")
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 4_000_000,
            "saved reading unavailable")
    body = json.loads(path.read_bytes(), object_pairs_hook=unique)
    require(digest(body) == key and body["grant"] == binding, "different grant or reading")
    request = body["request"]
    if expected is not None:
        require(request["name"] == expected, "wrong question")
    if request["name"] is None:
        require(host.view.get("author") is True, "no author grant")
        if request["proof"] is not None:
            require(host.view.get("queries", {}).get(request["proof"], {}).get("scope"),
                    "check grant removed")
    else:
        current = host.view.get("queries", {}).get(request["name"])
        require(current and (not request["scope"] or current.get("scope")), "question grant removed")
    if "accounts" in (request["scope"] or {}):
        import focus
        focus.allowed(host, request, focus.policy(host) if "focus" in host.view else {})
    return request, body["answer"]


def replay(host, context, key, costs):
    request, original = saved(host, context, key)
    actual = read(host, context, request, original["at"], costs)
    require(digest(original) == digest(actual), "replay differs, inspect versions and original evidence")
    return request, actual


def crossed(old, current, evaluate):
    """Exchange only rule definitions. Keep the applicable evidence and bindings together."""
    prior, a = old
    request, b = current
    if not any("accounts" in (spec["scope"] or {}) for spec in (prior, request)):
        fixed = current if prior == request else evaluate(prior, b["at"])
        return fixed, None
    require(all("accounts" in (spec["scope"] or {}) for spec in (prior, request)) and
            prior["scope"]["target"] == request["scope"]["target"] and
            a["coverage"] == b["coverage"] and all(a["versions"][k] == b["versions"][k] for k in
            ("engine", "evaluator", "decoder", "sqlite")), "incomparable account readings")

    def cell(facts, rules):
        spec, answer = facts
        scope = dict(spec["scope"], **{k: rules["scope"][k] for k in ("libraries", "checks")})
        mixed = dict(rules, scope=scope)
        if mixed == spec:
            return facts
        pair = evaluate(mixed, answer["at"])
        require(pair[1]["chain"] == answer["chain"], "different evidence at the same pin")
        return pair

    fixed = cell(current, prior)
    retrospective = cell(old, request)
    matrix = {}
    for name, (_, value), status in (
            ("original", old, "saved"), ("evidence", fixed, "hypothetical"),
            ("rule", retrospective, "retrospective"), ("current", current, "requested")):
        proof = value["support"]
        matrix[name] = dict(status=status, versions=proof["accounts"]["versions"],
                            uses=focus_brief.select(proof, list(proof["uses"])), gaps=proof["gaps"])
    return fixed, matrix


def compare(host, context, before, request, current, costs):
    prior, old = saved(host, context, before, request["name"])
    require(projection.position(old["at"], host.project)[1] <=
            projection.position(current["at"], host.project)[1], "earlier reading is later than cutoff")
    keys = request["key"]
    require(keys == prior["key"], "provide comparable identity keys")
    # First change only the evidence, then only the definitions at the new
    # cutoff. A changed query is itself a change of meaning.
    def evaluate(spec, at):
        return spec, read(host, context, spec, at, costs)

    (_, same), matrix = crossed((prior, old), (request, current), evaluate)
    result = dict(before=before, earlier=old["at"], prior_versions=old["versions"],
                decoder_changed=old["versions"]["decoder"] != current["versions"]["decoder"],
                evidence=delta(keys, old, same), meaning=delta(keys, same, current),
                previous_support=stable(old["support"]), fixed_support=stable(same["support"]))
    if matrix:
        result.update(matrix=matrix, accounts=evidence.changes(old["support"]["accounts"],
                                                               current["support"]["accounts"]))
    return result


def inspect(host, context, at, event, costs):
    require(type(event) is int and event > 0, "expected an event")
    path, chain, _, cost = projection.refresh(host, *context, at)
    costs.append(cost)
    with closing(projection.store(path)) as db:
        row = db.execute("SELECT raw FROM events WHERE event=?", (event,)).fetchone()
        require(row, "unavailable event at this cutoff")
        return dict(at=at, chain=chain, event=json.loads(row[0]))


def handle(host, op, request):
    """Called only through the read grant; no path argument comes from the caller."""
    initial = host.cost.copy()
    costs = []
    permission = digest(host.view)
    try:
        release = {}
        with projection.locked(host, release=release) as context:
            head = context[2]
            args = dict(request)
            if op == "replay":
                fields(args, "reading")
                _, result = replay(host, context, args["reading"], costs)
            elif op == "inspect-event":
                fields(args, "at event")
                result = inspect(host, context, args["at"], args["event"], costs)
            else:
                at = args.pop("at", None)
                at = head if at is None else text(at)
                save, before = args.pop("save", False), args.pop("before", None)
                require(type(save) is bool, "invalid save")
                query = recipe(host.view, **args)
                result = read(host, context, query, at, costs)
                changes = compare(host, context, before, query, result, costs) if before is not None else None
                if save:
                    result["reading"] = retain(context, query, result)
                if changes is not None:
                    result["changes"] = changes
        head = release["head"]
        require(result["at"] == head or projection.position(head, host.project)[1] >
                projection.position(result["at"], host.project)[1], "history changed during read")
        result.update(head=head, historical=result["at"] != head)
        require(permission == digest(host.view), "changed query grant")
        result["cost"] = dict(calls=host.cost["calls"] - initial["calls"],
                              bytes=host.cost["bytes"] - initial["bytes"], passes=costs)
        require(len(encode(result)) <= 8_000_000, "narrow the query or support population")
        return result
    except (sqlite3.Error, OSError) as exc:
        raise ValueError("private read failed, freshness unknown, verify grant and rebuild") from exc


def fresh(host, request, at, *, before=None, save=False):
    result = handle(host, "query", dict(name=text(request), at=text(at), before=before, save=save))
    answer = {k: result[k] for k in ("at", "coverage", "versions", "matches", "gaps",
                                     "changes", "reading") if k in result}
    answer["support"] = stable(result["support"])
    return answer
