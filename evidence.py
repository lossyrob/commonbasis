"""Conditional evidence at one cutoff. No storage, discovery or authority here."""

from itertools import combinations
import re

from compare import fields, index, require, text
from investigate import digest, encode
from upkeep import execution_id, instant, strings


READER = "relations/accounts-1"
MAX_CHOICES = 1024


def normalize(context, at, record):
    """Catalog and proof adapters supply independently reached records."""
    marker, project, _, end = text(at).split(":")
    require(marker == "at" and project == context["project"] and 0 < record["event"] <= int(end),
            "account outside the reading")
    identity = {k: text(context[k]) for k in ("project", "destination", "generation")}
    identity.update({k: record[k] for k in ("event", "receipt", "actor", "digest")})
    v, finding = record["value"] or {}, record["finding"] or {}
    return dict(identity=identity, kind=v.get("kind", "receipt"),
                source=v.get("source", finding.get("source")),
                revision=v.get("revision", finding.get("source_revision")),
                passage=v.get("passage", finding.get("note")), execution=v.get("execution"),
                conditions=v.get("conditions", []), refs=v.get("refs", []), previous=v.get("previous"),
                rivals=v.get("rivals", []), reply=finding.get("relation"), part=finding.get("part"))


def ancestry(nodes):
    """Return transitive origin sets and the shared DAG, never enumerate all paths."""
    require(len(index(nodes, True)) <= 256, "split the lineage")
    resolved = {}
    left = 30000

    def visit(key, stack):
        nonlocal left
        require(key not in stack and key in nodes, "cyclic or missing lineage node")
        if key in resolved:
            return resolved[key]
        item = nodes[key]
        fields(item, "roots parents complete")
        strings(item["roots"])
        strings(item["parents"])
        roots, complete = set(item["roots"]), item["complete"]
        left -= len(roots)
        require(left >= 0 and all(len(v.encode()) <= 512 for v in roots), "split the lineage roots")
        require(type(complete) is bool, "state lineage completeness")
        for parent in item["parents"]:
            prior = visit(parent, stack | {key})
            left -= 1 + len(prior["roots"])
            require(left >= 0, "incomplete ancestry search")
            roots.update(prior["roots"])
            complete &= prior["complete"]
        require(roots or not complete, "empty complete origin")
        resolved[key] = dict(roots=sorted(roots), complete=complete)
        left -= len(encode(resolved[key])) // 128
        require(left >= 0, "incomplete ancestry search")
        return resolved[key]

    for name in nodes:
        visit(name, set())
    return resolved


def attribution(scope, reached, at):
    """Resolve the host's dated interpretations. A later premise cannot repair an old pin."""
    config = scope.get("accounts", dict(format=1, bindings={}, lineage={}))
    fields(config, "format bindings lineage")
    require(type(config["format"]) is int and config["format"] == 1, "unsupported accounts format")
    lineage = config["lineage"]
    graph = ancestry(lineage)
    bindings = index(config["bindings"], True)
    require(bindings.keys() <= scope["evidence"]["sources"].keys(), "unknown account source")
    cutoff = int(at.split(":")[-1])
    result = {}
    used = set()
    for source, history in sorted(bindings.items()):
        require(isinstance(history, list) and history, "empty attribution history")
        active = []
        for b in history:
            fields(b, "at finding status by date grounds limits scope origins", ["correction", "correction_finding"])
            for key in ("by", "grounds", "limits", "scope"):
                text(b[key])
            instant(b["date"])
            require(type(b["at"]) is int and b["at"] > 0, "expected a positive effective event")
            require(("correction" in b) == ("correction_finding" in b), "bind both correction and finding")
            if "correction" in b:
                text(b["correction"])
            for key in ("finding", "correction_finding"):
                if key in b:
                    require(re.fullmatch("[a-f0-9]{64}", text(b[key])), "expected a finding digest")
            require(b["status"] in ("supplied", "inspected", "disputed", "reviewed", "withdrawn"),
                    "unsupported attribution status")
            origins = index(b["origins"], True)
            require("execution" not in origins and all(text(v) in graph for v in origins.values()),
                    "execution is read from the account, other dimensions require a lineage node")
            if b["at"] <= cutoff:
                if not active or b["at"] > active[0]["at"]:
                    active = [b]
                elif b["at"] == active[0]["at"]:
                    active.append(b)
        link = scope.get("origins", {}).get(source, {})
        receipt = link.get("receipt")
        row = reached.get(receipt)
        item = result[source] = dict(receipt=receipt, active=active, state="missing")
        if not active or row is None:
            continue
        if len(active) > 1:
            item["state"] = "conflicting"
            continue
        b, identity = active[0], row["identity"]
        if (b["finding"] != identity["digest"] or identity["event"] > b["at"] or
                row["kind"] not in ("observation", "receipt", "interpretation", "refinement") or
                any(r["kind"] == "unsupported_account" for r in row["reasons"]) or
                not (row["source"] and row["revision"] and row["passage"])):
            item["state"] = "mismatch"
            continue
        if "correction" in b:
            fix = reached.get(b["correction"])
            if not (fix and identity["event"] < fix["identity"]["event"] <= b["at"] and
                    b["correction_finding"] == fix["identity"]["digest"] and
                    (receipt in fix["refs"] or fix["previous"] == receipt or
                     receipt in (fix["reply"] or {}).values())):
                item["state"] = "unverified_correction"
                continue
            # The correction's own execution need not be the execution of
            # the corrected report. Neither identity can silently win.
            if fix["execution"] != row["execution"]:
                item["execution_unresolved"] = b["correction"]
        item["state"] = b["status"]
        used.update(b["origins"].values())
    # Keep only the lineage reachable from effective declarations in the answer.
    queue = list(used)
    for key in queue:
        for parent in lineage[key]["parents"]:
            if parent not in used:
                used.add(parent)
                queue.append(parent)
    return dict(bindings=result, lineage={k: lineage[k] for k in sorted(used)},
                resolved={k: graph[k] for k in sorted(used)})


def material(row):
    # Retain all accounts in the reading. A passive return in a decision
    # thread alone should not change the evidence version on each repeat.
    return (row["kind"] not in ("delivery", "response", "effect") or
            row["reasons"] or row["open_for"] or row["reply"])


def accounts(scope, context, at, reached, gaps, selections, bounds):
    values = attribution(scope, reached, at)
    coverage = dict(gaps=gaps, complete=scope["evidence"].get("complete", {}), bounds=bounds,
                    target=scope["target"], scope=scope["evidence"]["scope"], through=scope["evidence"]["through"])
    versions = dict(
        reader=READER, pin=at,
        evidence=digest([scope["evidence"], scope["executions"], scope.get("parts"),
                         [r["identity"] for _, r in sorted(reached.items()) if material(r)], selections]),
        binding=digest([scope.get("origins"), values]),
        rule=digest([scope["target"], scope["checks"], scope["libraries"]]),
        population=digest(scope["population"]), coverage=digest(coverage),
        treatment=digest({k: scope.get(k) for k in
                          ("conditions", "objections", "challenges", "accounted", "outside")}),
        authority=digest([context[k] for k in ("project", "destination", "generation", "actor", "audience", "grant")]))
    opportunities = {k: dict(target=t, execution=scope["executions"].get(k),
                              part=scope.get("parts", {}).get(k), known=k in scope["executions"])
                     for k, t in scope["evidence"]["inventory"].items()}
    return dict(format=1, versions=versions, reached=reached, coverage=coverage,
                opportunities=opportunities, selections=selections, **values)


def requirement(spec):
    fields(spec, "format separate", ["named", "count"])
    require(type(spec["format"]) is int and spec["format"] == 1, "unsupported witness requirement")
    require(("named" in spec) != ("count" in spec), "choose named accounts or a count")
    strings(spec["separate"])
    require(1 <= len(spec["separate"]) <= 8, "specify up to eight dimensions")
    n = spec.get("count")
    if "named" in spec:
        strings(spec["named"])
        n = len(spec["named"])
    require(type(n) is int and 2 <= n <= 8, "select two to eight distinct accounts")


def origins(data, source, dim):
    item = data["bindings"].get(source, {})
    if item.get("state") in ("supplied", "inspected", "reviewed"):
        if dim == "execution":
            if item.get("execution_unresolved"):
                return dict(roots=[], complete=False, correction=item["execution_unresolved"])
            execution = data["reached"][item["receipt"]]["execution"]
            if execution:
                return dict(roots=[execution_id(execution)], complete=True)
        else:
            key = item["active"][0]["origins"].get(dim)
            if key:
                return dict(node=key, **data["resolved"][key])
    return dict(roots=[], complete=False)


def attempt(data, key, literal, spec, names, fact, spend):
    """Preserve known failures even if another required dimension remains open."""
    blocked, open_for, withheld, receipts = [], [], [], []
    if fact["opposing"] or fact["state"] == "applicability":
        open_for.append("opposed_or_ambiguous")
    for name in names:
        item = data["bindings"].get(name, {})
        state = item.get("state", "missing")
        if name not in fact["supporting"]:
            open_for.append("missing_assertion")
        if state == "withdrawn":
            blocked.append("withdrawn")
        elif state not in ("supplied", "inspected", "reviewed"):
            open_for.append(state)
        if item.get("receipt"):
            receipts.append(item["receipt"])
        if any(issue.get("source", name) == name for issue in fact["challenges"]):
            withheld.append(name)
    if len(receipts) > len(set(receipts)):
        blocked.append("same_account")
    dimensions = {}
    for dim in spec["separate"]:
        sets = {s: origins(data, s, dim) for s in names}
        spend(1 + sum(len(x["roots"]) for x in sets.values()))
        seen, overlap = set(), set()
        for origin in sets.values():
            overlap.update(seen.intersection(origin["roots"]))
            seen.update(origin["roots"])
        if overlap:
            state = "overlap"
            blocked.append(dim)
        elif all(x["complete"] and x["roots"] for x in sets.values()):
            state = "separate"
        else:
            state = "unknown"
            open_for.append(dim)
        dimensions[dim] = dict(state=state, origins=sets, overlap=sorted(overlap))
    state = ("excluded" if blocked else "unknown" if open_for else
             "conditional" if withheld else "supported")
    identity = dict(observation=key, literal=literal, accounts=list(names), receipts=receipts)
    proof = digest(["witnesses", identity, spec])
    return dict(**identity, state=state, dimensions=dimensions, failed=blocked,
                unresolved=sorted(set(open_for)), withheld=withheld,
                proofs=[[proof]] if state == "supported" else [])


def trials(data, key, literal, spec, fact, spend):
    named = spec.get("named")
    choices = [named] if named else combinations(fact["supporting"], spec["count"])
    attempted = []
    for i, names in enumerate(choices):
        require(i < MAX_CHOICES, "incomplete witness search, split the question")
        spend(1 + len(names))
        row = attempt(data, key, literal, spec, names, fact, spend)
        spend(len(encode(row)) // 128)
        attempted.append(row)
    if not attempted:
        attempted.append(dict(state="unknown", gap="insufficient supporting accounts", proofs=[]))
    return attempted


def changes(before, after):
    """Independent causes, including stable endpoints with changed premises."""
    left, right = before["reached"], after["reached"]
    versions = [k for k in sorted(before["versions"]) if k != "pin" and
                before["versions"][k] != after["versions"][k]]
    causes = dict(evidence="facts", binding="attribution", rule="policy")
    added, removed = sorted(right.keys() - left.keys()), sorted(left.keys() - right.keys())
    reasons = [dict(kind=causes.get(k, k), field=k) for k in versions]
    for change, records, keys in (("added", right, added), ("removed", left, removed)):
        for key in keys:
            row = records[key]
            reasons.append(dict(kind="membership", change=change, receipt=key,
                                event=row["identity"]["event"]))
    return dict(added=added, removed=removed, reasons=reasons, versions=versions,
                changed=sorted(k for k in left.keys() & right.keys() if left[k] != right[k]))


def stable(data):
    """Administrative arrivals have their own decision checks. Keep the full pin for disclosure only."""
    return dict(data, versions={k: v for k, v in data["versions"].items() if k != "pin"},
                reached={k: v for k, v in data["reached"].items() if material(v)})
