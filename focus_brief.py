"""Derive small answers from complete, independent support calculations."""

from compare import require
from investigate import encode
from geometry import walk
import evidence


def branches(proof):
    """A prerequisite is an obligation to preserve the *whole* required route."""
    if proof:
        for key, use in proof["uses"].items():
            yield (key, "goal"), use["goal"]
            for name, item in use["citations"].items():
                yield (key, "citation", name), item
            for name in use["requires"]:
                yield (key, "prerequisite", name), proof["uses"][name]["route"]
            yield (key, "route"), use["route"]


def grouped(proof):
    groups = {state: {} for state in ("lost_last", "unknown", "survives")}
    for (use, kind, *rest), item in branches(proof):
        groups[item["impact"]].setdefault(kind, []).append([use, *rest] if rest else use)
    return groups


def witnesses(tree, details, key):
    """One member list per alternative. Keep directed edges in that same order."""
    groups, edges = [], []
    for proof in tree["proofs"]:
        members, joins = set(), []
        # Relations.fact and Relations.evaluate encode validated, space-free
        # observation IDs. Route proofs also use these keys without leaf nodes.
        for premise in proof:
            if "premises" in tree:
                operand = tree["premises"][premise]
                if "observation" in operand:
                    members.add(operand["observation"])
                else:
                    left, right = operand["observations"]
                    members.update((left, right))
                    joins.append(dict(left=left, right=right, operation=operand["join"],
                                      field=operand["field"], values=operand["values"]))
                continue
            parts = premise.split(" ")
            require(len(parts) == 2 or (len(parts) == 4 and parts[1] in ("same", "before", "distinct")),
                    "unknown proof key")
            members.add(parts[0])
            if len(parts) == 4:
                members.add(parts[2])
                joins.append(parts)
        groups.append(sorted(members))
        edges.append(joins)
    if any(edges):
        details[key] = edges
    return groups


def terminal(item):
    joins = {}
    result = dict(impact=item["impact"], possible=item["possible"],
                  stated=item["stated"]["state"], withheld=item["withheld"]["state"],
                  witnesses=witnesses(item["withheld"], joins, "withheld"),
                  original=witnesses(item["stated"], joins, "stated"))
    if joins:
        result["joins"] = joins
    if "premises" in item["stated"]:
        trials = {phase: [dict(observation=part["observation"], literal=part["literal"],
                              requirement=part["requirement"], state=part["state"],
                              attempts=part["because"])
                          for part in walk(item[phase]) if "requirement" in part]
                  for phase in ("stated", "withheld")}
        if any(trials.values()):
            result["trials"] = trials
        result["work"] = item["work"]
    return result


def select(proof, names):
    if not names:
        return {}
    require(proof and set(names) <= proof["uses"].keys(), "unknown checked use")
    selected = {}
    for name in names:
        use = proof["uses"][name]
        selected[name] = dict(goal=terminal(use["goal"]), route=terminal(use["route"]),
                              citations={k: terminal(v) for k, v in use["citations"].items()},
                              requires={k: terminal(proof["uses"][k]["route"]) for k in use["requires"]},
                              use=use["use"])
    return selected


def effects(left, right, cost):
    """Compare named obligations even when their final verdict is unchanged."""
    before, after = dict(branches(left)), dict(branches(right))
    changes = []
    for key in sorted(before.keys() | after.keys()):
        cost["comparison"] += 1
        old, new = before.get(key), after.get(key)
        if old == new:
            continue
        diff = dict(id=list(key), before=old and old["impact"], after=new and new["impact"])
        if old and new:
            for phase in ("stated", "withheld"):
                a, b = old[phase], new[phase]
                if a["proofs"] != b["proofs"]:
                    diff[phase] = {}
                    diff[phase]["before"] = witnesses(a, diff[phase], "before_joins")
                    diff[phase]["after"] = witnesses(b, diff[phase], "after_joins")
                    if diff[phase]["before"] == diff[phase]["after"]:
                        diff[phase]["premises_changed"] = True
                if a["state"] != b["state"]:
                    diff[phase + "_states"] = [a["state"], b["state"]]
            if old.get("work") != new.get("work"):
                diff["work"] = [old.get("work"), new.get("work")]
            if diff.keys() == {"id", "before", "after"}:
                diff["grounds_changed"] = True
        changes.append(diff)
    return changes


def differences(before, after, cost):
    import inquiry
    keys = before[0]["key"]
    left, right = before[1], after[1]
    cost["comparison"] += len(left["matches"]) + len(right["matches"])
    if keys and keys == after[0]["key"]:
        rows = inquiry.delta(keys, left, right)
        rows = {k: [list(key) for key in rows[k]] for k in ("added", "lost", "changed")}
    else:
        rows = dict(comparable_keys=False, result_changed=left["matches"] != right["matches"])
    a, b = left["support"] or {}, right["support"] or {}
    left_uses, right_uses = a.get("uses", {}), b.get("uses", {})
    result = dict(rows=rows, obligations=effects(a, b, cost),
                declarations=[k for k in sorted(left_uses.keys() | right_uses.keys())
                              if left_uses.get(k, {}).get("use") != right_uses.get(k, {}).get("use")],
                changes=[k for k in ("definition", "selections", "leads", "challenges",
                                     "coverage", "outside") if a.get(k) != b.get(k)],
                gaps_changed=left["gaps"] != right["gaps"])
    if "accounts" in a and "accounts" in b:
        result["accounts"] = evidence.changes(a["accounts"], b["accounts"])
    return result


def comparison(old, fixed, current, cost):
    a, b = old[1], current[1]
    result = dict(earlier=a["at"], evidence=differences(old, fixed, cost),
                  audience_changed=a["coverage"] != b["coverage"],
                  definitions_changed=a["versions"]["query"] != b["versions"]["query"])
    if "accounts" in (a.get("support") or {}) and "accounts" in (b.get("support") or {}):
        result["accounts"] = evidence.changes(a["support"]["accounts"], b["support"]["accounts"])
    if result["definitions_changed"]:
        result["meaning"] = differences(fixed, current, cost)
        earlier = old[0]["scope"] or {}
        later = current[0]["scope"] or {}
        result["declarations_changed"] = [k for k in sorted(earlier.keys() | later.keys())
                                           if earlier.get(k) != later.get(k)]
    if any(a["versions"].get(k) != b["versions"].get(k)
           for k in ("decoder", "engine", "sqlite", "evaluator")):
        result["mixed"] = "Reader versions changed. Evidence effects cannot be isolated."
    return result


def sources(scope, proof):
    events = {r["receipt"]: r["event"] for r in proof["leads"] if r.get("receipt")}
    for key, description in scope["evidence"]["sources"].items():
        origin = scope.get("origins", {}).get(key, {})
        if "receipt" in origin:
            yield key, [description, events.get(origin["receipt"], "unavailable")]
        elif "claim" in origin:
            yield key, [description, origin["claim"], origin["review"]]
        else:
            yield key, [description, "supplied only"]


def witness_checks(proof):
    for name, item in branches(proof):
        for row in walk(item["withheld"]):
            if "requirement" not in row:
                continue
            yield dict(id=list(name), opportunity=row["observation"], assertion=row["literal"],
                       work=item["work"], state=row["state"],
                       alternatives=[{k: v for k, v in trial.items() if k in
                                      ("accounts", "failed", "unresolved", "withheld", "gap", "state")}
                                     for trial in row["because"]])


def summary(request, answer, groups):
    """Parent-safe for the same audience. No SQL, private handles or host grants."""
    scope, proof = request["scope"], answer["support"]
    result = dict(at=answer["at"], audience=answer["coverage"],
                  status="checked under supplied premises" if proof else "exploratory only",
                  question=request["name"] or request["proof"] or "authored",
                  search=answer["versions"]["query"], exploratory_rows=len(answer["matches"]),
                  gaps=answer["gaps"], omissions="Rows and proofs omitted. Expand to inspect originals.",
                  next="Check the filter and inspect originals before drawing conclusions.")
    if proof:
        evidence = scope["evidence"]
        contrary = list(proof["challenges"])
        gaps = list(answer["gaps"])
        for key in proof["coverage"]["members"]:
            if key not in evidence["records"]:
                gaps.append(dict(observation=key, reason=evidence.get("gaps", {}).get(key, "no record")))
        for key, entry in evidence["records"].items():
            if entry.get("objections"):
                contrary.append(dict(observation=key, objections=entry["objections"]))
            if entry.get("unknown"):
                gaps.append(dict(observation=key, unknown=entry["unknown"]))
            claims = {}
            for source, literals in entry["claims"].items():
                for literal in literals:
                    claims.setdefault(literal, []).append(source)
            for atom, sources_for in claims.items():
                if "!" + atom in claims:
                    contrary.append(dict(observation=key, atom=atom, supporting=sources_for,
                                         opposing=claims["!" + atom]))
        if "accounts" in proof:
            tests = list(witness_checks(proof))
            if tests:
                result["witness_checks"] = tests
                result["attributions"] = {k: v["state"] for k, v in proof["accounts"]["bindings"].items()}
        excluded = proof.get("outside", {})
        other_targets = sorted(k for k, target in evidence["inventory"].items() if target != scope["target"])
        # An unresolved rule or unsupported baseline need not produce a candidate gap.
        lost, unknown = groups["lost_last"], groups["unknown"]
        outstanding = [k for k, use in proof["uses"].items() if use["route"]["impact"] != "survives"]
        result.update(scope=evidence["scope"], through=evidence["through"], target=scope["target"],
                      closed=bool(proof["coverage"]["complete"]), survives=groups["survives"],
                      sources=dict(sources(scope, proof)), contrary=contrary,
                      gaps=gaps,
                      exclusions=excluded, other_targets=other_targets,
                      lost=lost, unknown=unknown, open_routes=outstanding,
                      next={k: proof["uses"][k]["use"]["next"] for k in outstanding}
                      or "Verify originals and coverage before relying on surviving routes.")
    return result


def card(request, answer, ref):
    proof = answer["support"]
    groups = grouped(proof)
    brief = summary(request, answer, groups)
    result = dict(at=answer["at"], ref=ref, rows=len(answer["matches"]), brief=brief,
                  incomplete=False, versions=answer["versions"], obligations=groups,
                  bounds="Exact filter over the authorized project prefix. Empty rows never confer support.")
    if proof:
        joins = {}
        result.update(inventory=proof["coverage"],
                      witnesses={key: witnesses(use["goal"]["withheld"], joins, key)
                                 for key, use in proof["uses"].items()},
                      leads=[r["event"] for r in proof["leads"]])
        if joins:
            result["joins"] = joins
    else:
        result.update(columns=answer["columns"])
    # Reserve space for a later project cutoff and over-budget fallback.
    if len(encode(brief)) > 1950 or len(encode(result)) > 3880:
        # Keep the reference for expansion but *no* favorable headline or subset verdict.
        brief = dict(at=answer["at"], status="incomplete", omissions="Essential scope or results exceed budget.",
                     next="Expand the named obligations or obtain the full authorized reading.")
        return dict(at=answer["at"], ref=ref, rows=len(answer["matches"]),
                    incomplete=True, brief=brief,
                    counts={state: sum(map(len, items.values())) for state, items in groups.items()})
    return result
