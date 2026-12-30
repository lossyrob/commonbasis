"""Apply a current, independently authorized premise to one citation at a fixed pin.

The proof definition and translation of each correction into an assumption
come from the host. No text or computation from a reviewed account is executed.
"""
from contextlib import closing
import json
import sqlite3

from compare import fields, require, text
from focus_brief import select
from investigate import digest, encode
import projection
from relations import Relations, combine
import stewardship
import support
import upkeep


def definition(scope, selector, treatments):
    """Include the meaning of the selection in the review, even for a zero-hit query."""
    return digest(dict(format=1, evaluator=support.EVALUATOR, scope=scope,
                       selector=selector, treatments=treatments))


def family(db, terms, scope, reviewable):
    """Reconcile the authorized catalog family with the separate proof reader."""
    accounts = terms["accounts"]
    anchor = terms["anchor"]
    root = accounts[anchor]["event"]
    ids = {("fork", root)}
    require(ids <= reviewable.keys(), "approved fork not reached")
    branches = terms["branches"]
    reached = {r for r, in db.execute(
        "SELECT receipt FROM successors JOIN events USING(event) WHERE prior=? LIMIT ?",
        (root, len(branches) + 1))}
    require(len(reached) >= 2 and reached == branches.keys() and
            reached <= accounts.keys(), "unreviewed or missing branch")
    accepted, = [key for key in branches if branches[key] == "accept"]
    require(all(v in ("accept", "reject") for v in branches.values()), "unresolved branch")

    # Remove only the classification problems for this account and its
    # directly reviewed inputs. A separate fork at the very same premise,
    # other reports in the closure and any native challenge remain blockers.
    records = {}
    for key, entry in accounts.items():
        row = db.execute("SELECT raw FROM events WHERE receipt=? AND event=?",
                         (key, entry["event"])).fetchone()
        require(row, "missing reviewed account")
        event = json.loads(row[0])
        require(digest(event["finding"]) == entry["digest"], "reviewed account changed")
        records[key] = upkeep.decode(event)
    require(records[anchor]["kind"] == "interpretation", "expected competing interpretations")
    inputs = set(records[anchor]["refs"])
    require(inputs and inputs <= records.keys() and all(records[k]["kind"] == "observation"
            for k in inputs), "unverified original observations")
    for key in inputs | {anchor} | reached:
        item = records[key]
        require(item["execution"] and item["execution"] == scope["executions"][terms["obligation"]],
                "different or absent execution")
        if key in reached:
            require(item["kind"] == "refinement" and item["previous"] == anchor
                    and set(item["refs"]) <= inputs | {anchor}, "different input family")
        ids.add(("account", accounts[key]["event"]))
    return accepted, {reviewable[k] for k in ids if k in reviewable}


def applicable(scope, premise, cite, target):
    """An atom name alone cannot transfer another observation's qualification."""
    claims = scope["evidence"]["records"][cite]["claims"]
    relevant = False
    for mapping in scope["conditions"][premise]:
        fields(mapping, "atom", ["source", "observation", "unknown"])
        atom = text(mapping["atom"])
        if target is not None and atom != target:
            continue
        if set(mapping) == {"atom", "observation"}:
            relevant |= (mapping["observation"] == cite and any(atom in xs for xs in claims.values()))
        elif set(mapping) == {"atom", "source"}:
            relevant |= atom in claims.get(mapping["source"], ())
        else:
            return False
    return relevant


def paired(db, scope, at, selector, treatments, standing):
    """Keep the baseline immutable. Only the selected citation has a new premise."""
    typed = {}
    original = support.check(db, scope, at, reviewable=typed)
    use, cite = selector["use"], selector["obligation"]
    baseline = select(original, list(original["uses"]))
    result = dict(format=1, at=at, selector=selector, applied=False,
                  original=baseline, gaps=original["gaps"], coverage=original["coverage"],
                  proof=original["definition"], evaluator=original["evaluator"],
                  review=standing["review"], reasons=standing["reasons"],
                  challenges=original["challenges"], excluded=original.get("outside", {}),
                  work=dict(candidates=original["candidates"], additional=0))
    if not standing["effective"]:
        return result
    terms = standing["terms"]
    require(standing["at"] == at and all(terms[k] == v for k, v in selector.items())
            and terms["action"] == "settle", "different ruling")
    use_decl = scope["population"][use]
    require(all(use_decl[k] == terms["binding"][k] for k in ("source", "revision"))
            and cite in use_decl["cites"], "different use or citation")
    require(terms["definition"] == definition(scope, selector, treatments), "changed premise definition")
    require(treatments.keys() == terms["branches"].keys(), "incomplete premise mapping")
    accepted, resolved = family(db, terms, scope, typed)
    remaining = sorted(set(original["gaps"]) - resolved)
    result.update(remaining=remaining, resolved=sorted(resolved), selected=accepted)
    if remaining:
        result["reasons"] = ["Additional gaps still block application."]
        return result
    # Each eligible branch can retain the existing declaration or withhold
    # a particular literal on the named observation. Never add a witness.
    target = treatments[accepted]
    if not applicable(scope, selector["premise"], cite, target):
        result.update(reasons=["Unverified premise target for this citation."],
                      resolved=[], remaining=result["gaps"])
        return result
    issues = list(original["challenges"])
    if target is not None:
        atom = text(target)
        issues.append(dict(atom=atom, observation=cite, reason="Reviewed assumption " + accepted))
    check = scope["checks"][use]["citations"][cite]
    model = dict(format=1, target=scope["target"], checks=scope["checks"], challenges=issues)
    engine = Relations(scope["evidence"], model, scope["libraries"])
    before = original["uses"][use]["citations"][cite]
    require(cite in engine.domain, "citation outside scope")
    after = engine.rule(text(check), cite)
    result["work"]["additional"] = 1 + sum("binding" in node for node in support.walk(after))
    citation = support.compare(before["stated"], after, engine.closed, [])
    adjusted = dict(original["uses"])
    item = adjusted[use]
    adjusted[use] = dict(item, citations={**item["citations"], cite: citation})
    # Recombine only routes whose inputs changed. Keep the old uncertainty
    # on every other operand. A single lost required citation defeats a
    # previously supported conjunction even if other branches are open.
    seen = set()

    def propagate(name):
        if name in seen:
            return
        node = adjusted[name]
        for dep in node["requires"]:
            propagate(dep)
        seen.add(name)
        if name != use and all(adjusted[k] is original["uses"][k] for k in node["requires"]):
            return
        parts = [node["goal"], *node["citations"].values(),
                 *(adjusted[k]["route"] for k in node["requires"])]
        route = node["route"]
        tree = combine("all", [p["withheld"] for p in parts], engine.spend)
        possible = all(p["possible"] for p in parts)
        impact = "unknown"
        if all(p["impact"] == "survives" for p in parts):
            impact = "survives"
        elif route["stated"]["state"] == "supported" and any(p["impact"] == "lost_last" for p in parts):
            impact = "lost_last"
        adjusted[name] = dict(node, route=dict(route, possible=possible, impact=impact, withheld=tree))

    for name in adjusted:
        propagate(name)
    result.update(applied=True, under=select(dict(uses=adjusted), list(adjusted)),
                  premise=dict(withhold=target, observation=cite), reasons=[],
                  effect="Conditional comparison only. No new observation or reliance.")
    return result


def apply(host, *, name, review, at=None):
    """Both grants are host-provided. Never accept terms or a claimed result from a delegate."""
    require(type(review) is int and review > 0, "select a reviewed revision")
    view, policy = host.view, host.stewardship
    access = digest([view, policy])
    app = view["focus"]["applications"][text(name)]
    fields(app, "question selector treatments")
    scope = view["queries"][text(app["question"])]["scope"]
    selector = app["selector"]
    fields(selector, "use obligation premise anchor")
    require(selector["use"] == host.use_id and
            all(policy[k] == view[k] for k in ("audience", "actor", "generation", "project", "destination")),
            "different audience, actor, store, generation or use")
    release = {}
    costs = dict(continuity=0, continuity_bytes=0, validation_steps=0)
    try:
        with projection.measured(costs), projection.locked(host, release=release) as context:
            pin = context[2] if at is None else text(at)
            status = stewardship.standing(host, **selector, review=review, at=pin)
            path, chain, decoder, refresh = projection.refresh(host, *context, pin, verify=costs)
            with closing(projection.store(path)) as db:
                db.execute("PRAGMA query_only=ON")
                db.execute("PRAGMA trusted_schema=OFF")
                result = paired(db, scope, pin, selector, app["treatments"], status)
            result.update(chain=chain, decoder=decoder, audience=view["audience"], question=app["question"])
            # The catalog and proof both read the exact immutable pin. Recheck
            # the account, policy and wall-clock validity on release without
            # rebuilding the approved family a second time.
        require(access == digest([host.view, host.stewardship]), "changed authorization")
        if status["effective"]:
            require(upkeep.clock() <= status["terms"]["until"], "expired while applying review")
        require(at is not None or release["head"] == pin, "new arrivals, refresh before using")
        result.update(historical=release["head"] != pin, head=release["head"])
        host.application_cost = dict(costs, refresh=refresh, **result.pop("work"))
        require(len(encode(result)) <= 8_000_000, "incomplete, narrow the declared population")
        return result
    except (OSError, sqlite3.Error) as exc:
        raise ValueError("cannot verify the approved prefix") from exc
