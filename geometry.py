"""Connect a model to a specific proposal. All results are retrospective advice."""

from compare import fields, index, require, text
from investigate import digest
from relations import Relations, combine, identifiers, leaf, sequence


def walk(node):
    yield node
    for child in node.get("because", []):
        yield from walk(child)


def possible(node):
    """Ignore a disputed predicate when another condition excludes the row."""
    if node["state"] != "excluded":
        yield node
        for child in node.get("because", []):
            yield from possible(child)


def dependencies(node, engine, model):
    evidence = engine.data
    sources, rules, attribution = set(), {}, {}
    used = {key for proof in node["proofs"] for key in proof}
    for part in walk(node):
        if "rule" in part:
            rules[part["rule"]] = part["version"]
        sources.update(part.get("supporting", []) + part.get("opposing", []))
        if "literal" in part:
            key = part["observation"] + " " + part["literal"]
            if key in used:
                attribution[key] = {
                    s: digest([evidence["sources"][s], evidence.get("arrivals", {}).get(s),
                               model.get("origins", {}).get(s)]) for s in part["supporting"]
                }
        if "observation" in part:
            sources.add(part["observation"])
        sources.update(part.get("observations", []))
    return dict(inputs=sorted(sources), rules=rules, attribution=attribution,
                coverage=engine.coverage,
                origins={s: digest(evidence["sources"][s]) for s in sorted(sources & evidence["sources"].keys())})


def reports(status, entries, scopes):
    current = [entries[n] for n in status["reports"]]
    if not current:
        return "unreported"
    states = {r["entry"]["action"]["state"] for r in current}
    if len(current) == 1:
        return states.pop()
    labels = {scopes.get(r["receipt"]) for r in current}
    if None in labels:
        return "scope_unknown"
    if len(labels) > 1:
        return "different_scope"
    if len(states) == 1:
        return "agree"
    return "contradict" if {"contradicted", "observed"} <= states else "mixed"


def premise_changes(old, new):
    def routes(result):
        return {tuple(proof) for proof in result["proofs"]}

    a, b = routes(old), routes(new)
    return dict(lost=sorted(a-b), retained=sorted(a&b), gained=sorted(b-a),
                before=old["state"], after=new["state"])


SIGNALS = {
    "native", "dispute", "requires", "borrowed", "claim", "multiple_reports",
    "agree", "contradict", "mixed", "different_scope", "scope_unknown",
    "unreported", "observed", "contradicted", "unknown", "deferred",
    "doubt", "goal_due", "citation_due", "prerequisite_due", "applicability",
    "moved", "citation_changed", "requirement_changed", "support_changed",
    "verdict_changed", "origins_changed", "mapping_changed", "disputed_exclusion", "identity_unknown"
}


def prioritize(policy, signals):
    if policy is None:
        triggers = signals - {"observed"}
        return dict(policy="conservative", attention="inspect" if triggers else "keep",
                    reasons=sorted(triggers))
    fields(policy, "id author why rules otherwise")
    for key in ("id", "author", "why", "otherwise"):
        text(policy[key])
    chosen = None
    for row in sequence(policy["rules"]):
        fields(row, "any attention reason", ["unless"])
        text(row["attention"])
        text(row["reason"])
        yes = set(identifiers(row["any"]))
        unless = set(identifiers(row.get("unless", [])))
        require(yes and yes | unless <= SIGNALS, "unknown or empty policy signal")
        if not chosen and signals & yes and not signals & unless:
            chosen = dict(attention=row["attention"], reasons=[row["reason"]])
    return dict(policy=policy["id"], **(chosen or dict(attention=policy["otherwise"], reasons=[])))


def link_origins(model, page, entries, evidence):
    """Turn changed reviewed or reported premises into scoped challenges."""
    challenges = list(model.get("challenges", []))
    for source, link in index(model.get("origins", {}), True).items():
        require(link["atom"] in {lit.removeprefix("!") for r in evidence["records"].values()
                                 for lit in r["claims"].get(source, [])}, "unmapped source assertion")
        require(source in evidence["sources"], "missing mapped evidence")
        fields(link, "atom", ["receipt", "claim", "review"])
        require(set(link) in ({"atom", "receipt"}, {"atom", "claim", "review"}), "invalid origin")
        if "receipt" in link:
            report, = [r for r in entries.values() if r["receipt"] == link["receipt"]]
            action = report["entry"]["action"]
            require(action["kind"] == "assess", "expected an assessment receipt")
            status = page["checks"][str(action["proposal"])][action["check"]]
            ok = (status["reports"] == [report["event"]] and status["reported"] == "observed"
                  and not status["reconsider"])
        else:
            record = page["records"][link["claim"]]
            ok = record["last_reviewed"] == link["review"] and not record.get("challenges")
        if not ok:
            challenges.append(dict(source=source, atom=link["atom"], reason="Verify changed project origin"))
    return dict(model, challenges=challenges)


def project(page, proposal, model, evidence, libraries, policy=None, previous=None, *, exclude=()):
    entries = {row["event"]: row for row in page["entries"]}
    selected = entries[proposal]
    action = selected["entry"]["action"]
    require(action["kind"] == "proposal" and proposal in page["matched"], "expected exact proposal")
    statuses = page["checks"][str(proposal)]
    scopes = model.get("report_scopes", {})
    for receipt, label in index(scopes, True).items():
        require(receipt in {row["receipt"] for row in entries.values()}, "unknown scope receipt")
        text(label)
    bindings = index(model["checks"])
    require(bindings.keys() <= statuses.keys(), "unknown bound check")
    effective = link_origins(model, page, entries, evidence)
    engine = Relations(evidence, effective, libraries, exclude=exclude)
    results, outcomes, uses, checks = [], [], [], {}
    previous = previous or {}
    for check in action["checks"]:
        key = check["id"]
        status = statuses[key]
        account = reports(status, entries, scopes)
        signals = {account}
        if account == "agree":
            signals.add(entries[status["reports"][0]]["entry"]["action"]["state"])
        for cause in status["reconsider"]:
            signals.add("native")
            if isinstance(cause, str):
                signals.add(cause)
            else:
                kind, = cause
                signals.add("dispute" if kind == "disputed" else kind)
        use = bindings.get(key)
        if key in bindings:
            fields(use, "source revision goal next", ["cite", "citation"])
            for field in ("source", "revision", "goal", "next"):
                text(use[field])
            require(("cite" in use) == ("citation" in use), "incomplete citation")
            goal = engine.rule(use["goal"])
        else:
            # An unchanged v1 prerequisite still needs a current, uncontested report.
            ok = status["reported"] == "observed" and not status["reconsider"]
            goal = leaf("supported" if ok else "unknown", f"report {status['reports']}", native=status)
        if goal["state"] != "supported":
            signals.add("goal_due")
        citation = None
        if use and "cite" in use:
            witness = text(use["cite"])
            if witness in engine.domain:
                citation = engine.rule(text(use["citation"]), witness)
            else:
                citation = leaf("unknown", "", observation=witness, gap="citation outside target")
            if citation["state"] != "supported":
                signals.add("citation_due")
        direct = combine("all", [goal] + ([citation] if citation else []), engine.spend)
        refs = dependencies(direct, engine, model)
        if any(n.get("challenges") or n["state"] == "conflict" for n in walk(direct)):
            signals.add("doubt")
        for node in possible(direct):
            if node["state"] == "applicability":
                signals.add("applicability")
            if node.get("opposing") and (node.get("challenges") or node["state"] == "conflict"):
                signals.add("disputed_exclusion")
            if ((node.get("join") in ("same", "before") and None in node["values"])
                    or node.get("gap") == "citation outside target"):
                signals.add("identity_unknown")
        required = check.get("requires", [])
        inherited = [dict(check=k, **checks[k]["route"]) for k in required]
        if any(r["state"] != "supported" for r in inherited):
            signals.add("prerequisite_due")
        # Keep the check DAG shared. Refer to prerequisites by ID, don't expand their trees.
        route = combine("all", [direct, *inherited], engine.spend)
        projected = dict(state=route["state"], proofs=route["proofs"])
        change = None
        if key in previous:
            prior = previous[key]
            earlier = prior["use"] or {}
            now = use or {}
            if any(earlier.get(k) != now.get(k) for k in ("source", "revision")):
                signals.add("moved")
            if earlier.get("cite") != now.get("cite"):
                signals.add("citation_changed")
            if (any(earlier.get(k) != now.get(k) for k in ("goal", "citation"))
                    or prior["rules"] != refs["rules"] or prior["target"] != engine.target
                    or prior["coverage"] != engine.coverage):
                signals.add("requirement_changed")
            # Compare the actual sources of retained premises. A replacement
            # can preserve both the proof and the set of source names.
            reattributed = sorted(k for k, value in refs["attribution"].items()
                                  if k in prior["attribution"] and prior["attribution"][k] != value)
            if reattributed:
                signals.add("origins_changed")
            if bool(earlier) != bool(now):
                signals.add("mapping_changed")
            change = dict(reattributed=reattributed, goal=premise_changes(prior["goal"], goal),
                          route=premise_changes(prior["route"], projected), previous_use=prior["use"])
            if prior["route"]["proofs"] != projected["proofs"]:
                signals.add("support_changed")
            if prior["route"]["state"] != projected["state"]:
                signals.add("verdict_changed")
        advice = prioritize(policy, signals)
        next_step = use["next"] if use else check["verify"]
        draft = dict(kind="assess", proposal=proposal, check=key, state="unknown", next=next_step)
        checks[key] = dict(use=dict(use) if use else None, target=engine.target, goal=goal, citation=citation, requires=required,
                           route=projected, changes=change, reports=account, signals=sorted(signals),
                           priority=advice, draft=draft, **refs)
        outcomes.append(dict(id=key, change=check["outcome"], check=check["verify"],
                             requires=required, claims=check.get("claims", [])))
        uses.append(dict(consumer=key, needs=[key]))
        results.append(dict(outcome=key, by="CommonBasis conditional projection",
                            state="observed" if direct["state"] == "supported" else "unknown",
                            source=use["source"] if use else selected["source"], replaces=None,
                            revision=digest([page["pin"], use, goal, citation, projected, refs]),
                            reason=f"Direct support {direct['state']}. Check assumptions and owner reports separately."))
    plan = dict(basis=selected["basis"], source=selected["source"], intent=action["intent"],
                outcomes=outcomes, uses=uses, proposals=[dict(id=str(proposal), offers=list(checks))],
                results=results)
    return checks, plan
