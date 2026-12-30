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
import owner_evidence
import stewardship
import support
import upkeep


def definition(scope, selector, treatments):
    """Include the meaning of the selection in the review, even for a zero-hit query."""
    return digest(dict(format=1, evaluator=support.evaluator(scope), scope=scope,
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


def paired(db, scope, at, selector, treatments, standing, *, context=None, explain=False):
    """Keep the baseline immutable. Only the selected citation has a new premise."""
    typed = {}
    original = support.check(db, scope, at, reviewable=typed, context=context, explain=explain)
    baseline = select(original, list(original["uses"]))
    result = dict(format=1, at=at, selector=selector, applied=False,
                  original=baseline, gaps=original["gaps"], coverage=original["coverage"],
                  proof=original["definition"], evaluator=original["evaluator"],
                  review=standing["review"], reasons=standing["reasons"],
                  challenges=original["challenges"], excluded=original.get("outside", {}),
                  work=dict(candidates=original["candidates"], additional=0))
    if "accounts" in original:
        result.update(accounts=original["accounts"], catalog=standing["catalog"],
                      selections=original["selections"])
        current = standing["catalog"].get("current")
        if current:
            required = set()
            if standing["effective"]:
                anchor = selector["anchor"]
                required.update([anchor, *standing["terms"]["branches"], *current["reached"][anchor]["refs"]])
            result["overlap"] = owner_evidence.reconcile(current, original["accounts"], scope, required)
    if not standing["effective"]:
        return result
    use, cite = selector["use"], selector["obligation"]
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
    engine = support.engine(scope, issues, original)
    before = original["uses"][use]["citations"][cite]
    require(cite in engine.domain, "citation outside scope")
    after = engine.rule(text(check), cite)
    result["work"]["additional"] = 1 + sum(("binding" in node) + ("accounts" in node) for node in support.walk(after))
    citation = support.compare(before["stated"], after, engine.closed, [])
    adjusted = support.recombine(original["uses"], use, cite, citation, engine)
    result.update(applied=True, under=select(dict(uses=adjusted), list(adjusted)),
                  premise=dict(withhold=target, observation=cite), reasons=[],
                  effect="Conditional comparison only. No new observation or reliance.")
    return result


def baseline_definition(scope, use):
    """A reading grant names the declaration and use. It authorizes no treatment."""
    return digest(dict(format=1, evaluator=support.evaluator(scope), scope=scope, use=text(use)))


def baseline(host, *, name, at=None):
    return checked(host, name=name, review=None, at=at, evidence=True)


def apply(host, *, name, review, at=None, evidence=False):
    """Both grants are host-provided. Never accept terms or a claimed result from a delegate."""
    require(type(review) is int and review > 0, "select a reviewed revision")
    return checked(host, name=name, review=review, at=at, evidence=evidence)


def unreviewed(host, pin, scope, question, snapshot):
    use = host.use_id
    policy = stewardship.authorize(host, host.view["actor"])
    assigned = snapshot.check(host, use, pin) if snapshot else stewardship.assignment(host, pin, use, policy)
    _, reg, _, grant = assigned
    require(grant.get("questions", {}).get(question) == baseline_definition(scope, use),
            "missing or changed checked question grant")
    require(all(scope["population"][use][k] == reg[k] for k in ("source", "revision")),
            "changed question artifact")
    require(upkeep.clock() <= reg["deadline"], "expired assignment")
    if snapshot:
        snapshot.until = reg["deadline"]
    seeds = stewardship.evidence_keys(reg, grant)
    page = snapshot.page if snapshot else stewardship.trace(host, at=pin, seeds=seeds)
    current = owner_evidence.catalog(policy, page, seeds)
    return dict(at=pin, review=None, effective=False, reasons=[], until=reg["deadline"],
                catalog=dict(format=1, current=current, current_authority=False, baseline=True))


def checked(host, *, name, review, at, evidence, snapshot=None):
    """Internal path for a fresh checked read or the caller's same-operation catalog."""
    require(type(evidence) is bool, "expected evidence flag")
    view, policy = host.view, host.stewardship
    access = stewardship.access(host)
    use = text(host.use_id)
    if review is None:
        question, selector, treatments = text(name), dict(use=use), {}
    else:
        app = view["focus"]["applications"][text(name)]
        fields(app, "question selector treatments")
        selector = app["selector"]
        fields(selector, "use obligation premise anchor")
        question, treatments = text(app["question"]), app["treatments"]
    scope = view["queries"][question]["scope"]
    explain = evidence or "accounts" in scope
    require(selector["use"] == use and
            all(policy[k] == view[k] for k in ("audience", "actor", "generation", "project", "destination")),
            "different audience, actor, store, generation or use")
    release = {}
    costs = dict(continuity=0, continuity_bytes=0, validation_steps=0)
    try:
        with projection.measured(costs), projection.locked(host, release=release) as context:
            pin = context[2] if at is None else text(at)
            if snapshot:
                snapshot.check(host, use, pin)
                require(context[2] == pin, "new arrivals before application")
            if review is None:
                status = unreviewed(host, pin, scope, question, snapshot)
            else:
                status = stewardship._standing(host, **selector, review=review, at=pin,
                                                evidence=explain, snapshot=snapshot)
            path, chain, decoder, refresh = projection.refresh(host, *context, pin, verify=costs)
            with closing(projection.store(path)) as db:
                db.execute("PRAGMA query_only=ON")
                db.execute("PRAGMA trusted_schema=OFF")
                result = paired(db, scope, pin, selector, treatments, status, context=view, explain=explain)
            result.update(chain=chain, decoder=decoder, audience=view["audience"], question=question)
        require(access == stewardship.access(host), "changed authorization")
        if status["effective"]:
            require(upkeep.clock() <= status["terms"]["until"], "expired while applying review")
        elif review is None:
            require(upkeep.clock() <= status["until"], "expired while checking assignment")
        require((at is not None and not snapshot) or release["head"] == pin, "new arrivals, refresh before using")
        result.update(historical=release["head"] != pin, head=release["head"])
        if explain and result["historical"]:
            result["catalog"]["current_authority"] = False
        host.application_cost = dict(costs, refresh=refresh, **result.pop("work"))
        require(len(encode(result)) <= 8_000_000, "incomplete, narrow the declared population")
        return result
    except (OSError, sqlite3.Error) as exc:
        raise ValueError("cannot verify the approved prefix") from exc
