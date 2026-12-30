"""Explain only independently reached catalog accounts, never infer support from a lookup."""

from compare import require
import evidence
from investigate import digest
import upkeep


def catalog(context, page, seeds):
    reached = {}
    for row in page["records"]:
        if row["value"] and row["value"]["kind"] not in upkeep.FINDINGS:
            continue
        account = evidence.normalize(context, page["at"], row)
        reached[row["receipt"]] = dict(account, reasons=row["matched"])
    incomplete = [c for c in page["causes"] if c["kind"] not in ("fork", "objection", "reply")]
    if page["gaps"] and not page["causes"]:
        incomplete.append(dict(kind="coverage"))
    bounds = dict(seeds=sorted(seeds), rounds=page["rounds"], max_rounds=8,
                  max_keys_per_round=upkeep.LIMIT, max_receipts=upkeep.LIMIT)
    return dict(format=1, at=page["at"], reached=reached, bounds=bounds, causes=page["causes"],
                gaps=page["gaps"], complete=not incomplete, scope=page["coverage"],
                versions=dict(pin=page["at"], reader=evidence.READER,
                              evidence=digest([v["identity"] for _, v in sorted(reached.items())]),
                              coverage=digest([sorted(seeds), incomplete])),
                limits="Catalog membership only. Check support and the current decision separately.")


def comparison(context, earlier, page, seeds, end):
    """Membership precedes any interpretation of a new account as contrary evidence."""
    approved = catalog(context, earlier, seeds)
    current = catalog(context, page, seeds)
    delta = evidence.changes(approved, current)
    rows = current["reached"]
    arrivals = [dict(kind="membership", event=rows[k]["identity"]["event"], receipt=k,
                     matched=rows[k]["reasons"]) for k in delta["added"]]
    for cause in current["causes"]:
        if cause in approved["causes"] or cause["kind"] != "fork":
            continue
        # The second incoming branch establishes a fork. A further branch
        # expands the reviewed choice without re-dating the first disagreement.
        events = sorted(rows[r]["identity"]["event"] for r in cause["branches"] if r in rows)
        prior = next((c for c in approved["causes"] if c.get("anchor") == cause["anchor"]), None)
        if prior:
            for key in sorted(set(cause["branches"]) - set(prior["branches"])):
                arrivals.append(dict(kind="branch", anchor=cause["anchor"], receipt=key,
                                     event=rows[key]["identity"]["event"]))
        elif len(events) >= 2:
            arrivals.append(dict(cause, event=events[1]))
    arrivals.sort(key=lambda r: r["event"])
    through = int(page["at"].split(":")[-1])
    found = {v["identity"]["event"] for v in rows.values()}
    # From the verified interval alone we know which event numbers were
    # outside this inventory, not why they were absent or whom they affect.
    outside = sorted(set(range(end + 2, through + 1)) - found) if current["complete"] else None
    return dict(approved=approved, current=current, changes=delta, arrivals=arrivals,
                interval=dict(after=earlier["at"], at=page["at"], checked=through - end,
                              publication=end + 1, outside_inventory=outside),
                unsettled=bool(arrivals or delta["removed"] or delta["changed"] or not current["complete"]))


def reconcile(catalog_read, proof, scope, required):
    """Expect overlap on common explicit keys. Each search retains its own wider domain."""
    left, right = catalog_read["reached"], proof["reached"]
    require(catalog_read["at"] == proof["versions"]["pin"], "different account cutoffs")
    require(catalog_read["complete"], "incomplete catalog, verify before comparison")
    shared = left.keys() & right.keys()
    expected = set(required)
    common = set(catalog_read["bounds"]["seeds"])
    conditions = {c for c in scope.get("conditions", {}) if "term:upkeep:condition:" + c in common}
    executions = {upkeep.execution_id(v) for k, v in scope["executions"].items()
                  if v and scope["evidence"]["inventory"][k] == scope["target"]}
    executions = {x for x in executions if "term:upkeep:execution:" + x in common}
    for origin in scope.get("origins", {}).values():
        if "receipt" in origin and "receipt:" + origin["receipt"] in common:
            expected.add(origin["receipt"])
    for key, account in {**left, **right}.items():
        if account["kind"] == "receipt":
            body = account["passage"]
            if not body.startswith("commonbasis:") and executions.intersection(
                    {account["source"], account["revision"], *body.split()}):
                expected.add(key)
        if account["kind"] not in upkeep.FINDINGS:
            continue
        if (conditions.intersection(account["conditions"]) or
                (account["execution"] and upkeep.execution_id(account["execution"]) in executions)):
            expected.add(key)
    require(expected <= left.keys(), "required account absent from catalog")
    require(expected <= right.keys(), "required account absent from proof")
    require(all(left[k]["identity"] == right[k]["identity"] for k in shared),
            "different identities for the same account")
    return dict(common=sorted(shared), required=sorted(expected),
                catalog_only=sorted(left.keys() - shared), proof_only=sorted(right.keys() - shared))


def legacy(uses):
    """Keep the v1 delivery fingerprint when the same answer is requested with more detail."""
    def terminal(item):
        value = {k: v for k, v in item.items() if k != "work"}
        if "joins" in value:
            def edge(join):
                return [join["left"], join["operation"], join["right"], digest(join["values"] + join["field"])]
            value["joins"] = {k: [[edge(j) for j in joins] for joins in rows]
                              for k, rows in value["joins"].items()}
        return value

    return {name: dict(node, goal=terminal(node["goal"]), route=terminal(node["route"]),
                       citations={k: terminal(v) for k, v in node["citations"].items()},
                       requires={k: terminal(v) for k, v in node["requires"].items()})
            for name, node in uses.items()}


def reasons(previous, summary, changed):
    kinds = dict(evidence="membership", support="obligations", gaps="coverage", disposition="review",
                 meaning="definition", access="authority", recipient="recipient", coverage="coverage")
    kinds.update({"account.evidence": "facts", "account.rule": "policy", "account.binding": "attribution"})
    return dict(after=previous and previous["at"], at=summary["at"],
                initial=previous is None,
                inputs=[dict(kind=kinds.get(k, k.removeprefix("account.")), field=k) for k in changed])
