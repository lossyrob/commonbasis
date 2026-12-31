"""Read design contributions and compare declared coverage. Catalog only."""
from collections import defaultdict
import re

import basis
from compare import fields, require, text
from investigate import digest, encode
from projection import position
import stewardship
import upkeep as u


VERSION = "design/1"
PAGE = 6
ROLES = {"purpose", "interpretation", "qualification", "relationship", "question",
         "evidence", "proposal", "decision", "objection"}
COMMITMENTS = {"stated", "endorsed", "preference", "open", "proposal", "deferred",
               "disputed", "withdrawn", "outside", "unexamined"}
LABELS = {"role", "by", "commitment", "because", "refers", "counterexample", "exception",
          "revisit", "authority", "coverage", "decision", "question"}
SCOPE = ("Design-tagged findings, design word leads and reached catalog links at this pin. "
         "Attributions and mappings are reports. Check original versions, later qualifications, "
         "other channels and the owner's authority. No finding, review or missing link assigns work.")


def slug(value):
    require(re.fullmatch("[a-z][a-z0-9-]{0,63}", text(value)), "invalid idea")
    return value


def labels(value):
    """Interpret only the optional convention. Unknown tags remain inspectable."""
    if not value:
        return {}
    tags = [s for s in value["subjects"] if s.startswith("design/")]
    if not tags:
        return {}
    require(tags == [VERSION] and value["kind"] in u.FINDINGS, "unsupported design convention")
    idea, = [slug(s[5:]) for s in value["subjects"] if s.startswith("idea:")]
    data = dict(idea=idea)
    for condition in value["conditions"]:
        name, sep, body = condition.partition(":")
        if sep and name in LABELS:
            require(name not in data, "ambiguous design label")
            data[name] = text(body)
    if "role" in data:
        require(data["role"] in ROLES, "unknown design role")
    if "commitment" in data:
        require(data["commitment"] in COMMITMENTS and "by" in data, "check attribution")
    if data.get("commitment") == "deferred":
        require("revisit" in data and "because" in data, "explain the deferral")
    if "coverage" in data:
        require(data["coverage"] in ("used", "disputed", "deferred", "outside", "unexamined")
                and "because" in data, "check source disposition")
    return data


def claim_trace(host, pin, seeds):
    # Replacing every input of a claim can disconnect a later challenge
    # from the original receipt. Include the new inputs and their replies.
    for _ in range(3):
        page = stewardship.trace(host, at=pin, seeds=seeds, _batch_keys=True)
        require(page["at"] == pin, "different cutoff")
        rows = {r["receipt"]: r for r in page["records"]}
        histories = defaultdict(list)
        claims = {review["claim"]["id"] for row in rows.values() for review in row["reviews"]}
        if not claims:
            break
        inputs = set()
        for p in host.read(pin, ["claim:" + k for k in claims])["history"]:
            histories[p["change"]["claim"]["id"]].append(p)
            inputs.update(i["receipt"] for i in p["change"]["inputs"])
        require(claims == histories.keys(), "incomplete claim history")
        if inputs <= rows.keys():
            break
        seeds.update("receipt:" + k for k in inputs - rows.keys())
    else:
        page["gaps"].append("unexamined claim inputs")
    return page, rows, histories


def snapshot(host, pin):
    seeds = {"term:upkeep:subject:" + VERSION, "term:upkeep:word:design", "word:design"}
    page, rows, histories = claim_trace(host, pin, seeds)
    problems = list(page["gaps"])
    tags, related = {}, defaultdict(list)
    for key, row in rows.items():
        v = row["value"]
        try:
            tags[key] = labels(v)
        except ValueError:
            tags[key] = dict(unsupported=True)
            problems.append("unsupported design reading " + key)
        if v:
            for ref in sorted(u.links(v)):
                kind = "successor" if ref == v["previous"] else v["kind"]
                related[ref].append(dict(receipt=key, kind=kind))
        elif row["finding"].get("relation"):
            (kind, ref), = row["finding"]["relation"].items()
            related[ref].append(dict(receipt=key, kind=kind, partial=bool(row["finding"].get("part"))))
    history_versions = {}
    for k, history in histories.items():
        inputs = {i["receipt"] for p in history for i in p["change"]["inputs"]}
        history_versions[k] = digest([history, {i: related[i] for i in inputs}])
    cards = {}
    for key, row in rows.items():
        v = row["value"]
        f = row["finding"]
        meta = tags[key]
        idea = meta.get("idea")
        previous = v and v["previous"]
        if previous and tags.get(previous, {}).get("idea") != idea:
            problems.append("successor changes idea " + key)
        notices = related[key]
        successors = [r["receipt"] for r in notices if r["kind"] == "successor"]
        standing = "reported" if idea else "lead"
        if meta.get("unsupported"):
            standing = "unsupported"
        elif key in page["forks"] or previous in page["forks"]:
            standing = "fork"
        elif any(r["kind"] == "withdraws" for r in notices):
            standing = "check withdrawal"
        elif any(r["kind"] in ("challenges", "corrects", "objection") for r in notices):
            standing = "check reply"
        elif successors:
            standing = "successor reported"
        reviews = sorted({r["claim"]["id"] for r in row["reviews"]})
        versions = {k: history_versions[k] for k in reviews}
        cards[key] = dict(
            receipt=key, event=row["event"], actor=row["actor"], reporter=row["reporter"],
            idea=idea, standing=standing, labels=meta, kind=v["kind"] if v else "note",
            subjects=v["subjects"] if v else [],
            source=v["source"] if v else f["source"], revision=v["revision"] if v else f["source_revision"],
            passage=v["passage"] if v else f["note"], scope=v.get("scope") if v else None,
            proposition=v.get("proposition") if v else None, rivals=v.get("rivals", []) if v else [],
            check=v.get("check") if v else None, previous=previous,
            refs=v["refs"] if v else [], replies=notices,
            relation=None if v else f.get("relation"), claims=reviews,
            review="whole" if row["whole_reviewed"] else "partial" if row["reviews"] else "none",
            finding=row["digest"], version=digest([row, notices, versions]))
    versions = {k: v["version"] for k, v in cards.items()}
    return dict(cards=cards, histories=histories, forks=page["forks"], gaps=sorted(set(problems)),
                inventory=digest([VERSION, versions, sorted(set(problems)), page["forks"]]))


def proposal(host, pin, work):
    """Compare only a recorded workstream. No client path or caller-written plan."""
    event = work["proposal"]
    require(type(event) is int and event > 0, "expected proposal event")
    page = host.read(pin, proposal=event)
    require(page["pin"] == pin and event in page["matched"] and not page["invalid"],
            "check workstream coverage")
    action = basis.exact(page, event, u.receipt_id(work["receipt"]))
    entries = {r["event"]: r for r in page["entries"]}
    selected = entries[event]
    status = page["checks"][str(event)]
    require(len(status) <= 64, "split the comparison")
    outcomes, uses, reports = [], [], []
    for c in action["checks"]:
        k = c["id"]
        outcomes.append(dict(id=k, change=c["outcome"], check=c["verify"],
                             requires=c.get("requires", []), claims=c.get("claims", [])))
        uses.append(dict(consumer=k, needs=[k]))
        s = status[k]
        # Only an uncontested single report can remove a direct gap.
        if len(s["reports"]) == 1:
            report = entries[s["reports"][0]]
            reports.append(dict(outcome=k, by=report["entry"]["by"], source=report["source"],
                                revision=report["revision"], reason=report["entry"]["reason"],
                                state="unknown" if s["reconsider"] else s["reported"], replaces=None))
    plan = dict(basis=selected["basis"], source=selected["source"], intent=action["intent"],
                outcomes=outcomes, uses=uses, proposals=[dict(id=str(event), offers=list(status))],
                results=reports)
    compared = host.read(pin, proposal=event, projection=plan)
    require(compared["pin"] == pin and compared["plan"] == plan, "wrong projection")
    for keys in work["links"].values():
        u.strings(keys)
        require(keys and set(keys) <= status.keys(), "unknown check")
    return dict(proposal=event, receipt=selected["receipt"], source=selected["source"],
                revision=selected["revision"], basis=selected["basis"], intent=action["intent"],
                checks=action["checks"], reports=status, results=reports, links=work["links"],
                consumers=compared["consumers"], suggested=compared["suggested_checks"],
                other_claims=compared["other_source_claims"], version=digest([page, compared]),
                scope=compared["scope"])


def compare_work(host, pin, work, ideas):
    fields(work, "", ["reports", "proposal", "receipt", "links"])
    result = {}
    mapped = set()
    if work.keys() & {"proposal", "receipt", "links"}:
        fields(work, "proposal receipt links", ["reports"])
        require(isinstance(work["links"], dict), "map ideas to checks")
        mapped.update(slug(k) for k in work["links"])
        result["stream"] = proposal(host, pin, work)
    reports = work.get("reports", [])
    require(isinstance(reports, list) and len(reports) <= 64, "split reports")
    for r in reports:
        fields(r, "idea state by reason source revision", ["revisit"])
        for v in r.values():
            text(v)
        require(r["state"] in ("planned", "served", "deferred", "missed", "misread", "unknown", "challenged"),
                "unknown report")
        require(r["state"] != "deferred" or "revisit" in r, "explain when to reconsider")
        mapped.add(slug(r["idea"]))
    result.update(reports=reports, unmapped=sorted(ideas - mapped), outside=sorted(mapped - ideas),
                  limits="Check reports and their applicability separately. Inspect unmapped ideas before planning.")
    require(len(encode(result)) <= 262144, "narrow work")
    return result


def source_check(sources, locator, revision):
    if not locator or locator not in sources:
        return "unchecked"
    if sources[locator] is None:
        return "unavailable"
    return "same label" if sources[locator] == revision else "changed"


def rank(cards, question):
    # Offer one representative per idea first. Never prune on word overlap.
    words = u.words(question)

    def score(c):
        terms = u.words(encode([list(c["labels"].values()), c["subjects"], c["proposition"], c["scope"], c["check"],
                                c["passage"], c["source"], c["rivals"]]).decode())
        return (len(words & terms), c["labels"].get("role") == "purpose",
                c["labels"].get("commitment") == "endorsed", bool(c["check"]), -c["event"])

    ordered = sorted(cards, key=score, reverse=True)
    first, rest, seen = [], [], set()
    for card in ordered:
        idea = card["idea"]
        (first if idea not in seen else rest).append(card)
        seen.add(idea)
    return first + rest


def changes(guard, now, ref, before):
    fields(before, "at inventory sources work reader seal")
    prior = dict(before)
    guard.authenticate("design", {k: v for k, v in prior.items() if k != "seal"}, prior["seal"])
    require(prior["reader"] == VERSION and position(prior["at"], guard.host.project)[1]
            <= position(ref["at"], guard.host.project)[1], "invalid reference")
    old = snapshot(guard.host, prior["at"])
    require(old["inventory"] == prior["inventory"], "old history changed or unavailable")
    a, b = old["cards"], now["cards"]
    return dict(added=sorted(b.keys() - a.keys()), absent=sorted(a.keys() - b.keys()),
                revised=sorted(k for k in a.keys() & b.keys() if a[k]["version"] != b[k]["version"]),
                earlier_gaps=old["gaps"], changed=[k for k in ("inventory", "sources", "work")
                                                 if prior[k] != ref[k]])


def handle(guard, command):
    fields(command, "op", ["at", "idea", "question", "sources", "work", "offset", "before", "claim"])
    require(guard.can("catalog") and command["op"] == "design", "catalog grant required")
    require(len(encode(command)) <= 131072, "narrow request")
    at = text(command.get("at", guard.initial))
    if at != guard.initial:
        require(guard.host.head(at)["pin"] == at, "unavailable view")
    offset = command.get("offset", 0)
    require(type(offset) is int and offset >= 0, "bad page")
    idea = slug(command["idea"]) if "idea" in command else None
    question = text(command["question"]) if "question" in command else ""
    sources = command.get("sources", {})
    require(isinstance(sources, dict) and len(sources) <= 512, "split inventory")
    for name, revision in sources.items():
        text(name)
        if revision is not None:
            text(revision)
    now = snapshot(guard.host, at)
    cards = list(now["cards"].values())
    ideas = {c["idea"] for c in cards if c["idea"]}
    work = compare_work(guard.host, at, command["work"], ideas) if "work" in command else None
    ref = dict(at=at, reader=VERSION, inventory=now["inventory"], sources=digest(sources), work=digest(work))
    ref["seal"] = guard.seal("design", ref)
    result = dict(at=at, version=VERSION, inventory=now["inventory"], ref=ref, work=work, scope=SCOPE,
                  gaps=now["gaps"], forks=now["forks"], reads=[], next=None)
    if "before" in command:
        result["changes"] = changes(guard, now, ref, command["before"])
    recorded = {c["source"] for c in cards if c["source"]}
    for c in cards:
        c["original"] = source_check(sources, c["source"], c["revision"])
    result["coverage"] = dict(reached=len(cards), ideas=len(ideas), leads=sum(not c["idea"] for c in cards),
                              without_whole_review=sum(c["review"] != "whole" for c in cards),
                              unchecked=sum(c["original"] == "unchecked" for c in cards),
                              unseen=sorted(sources.keys() - recorded),
                              unavailable=sorted(k for k, rev in sources.items() if rev is None),
                              changed=sorted(c["receipt"] for c in cards if c["original"] == "changed"))
    if result["coverage"]["unavailable"]:
        result["gaps"].append("unavailable originals")
    if not cards:
        result["gaps"].append("no design leads reached")
        if idea:
            result["reads"].append(dict(op="locate", idea=idea, at=at))
    if "claim" in command:
        require(not idea and not question, "choose one selection")
        key = text(command["claim"])
        require(key in now["histories"], "unreached claim")
        selected = now["histories"][key]
    else:
        selected = [c for c in cards if not idea or c["idea"] == idea]
        if not idea or question:
            selected = rank(selected, question)
    result["total"] = len(selected)
    require(not offset or offset < len(selected), "page outside result")
    result["items"] = selected[offset:offset + PAGE]
    if "claim" not in command:
        claims, groups = set(), set()
        for c in result["items"]:
            result["reads"].append(dict(op="open", receipt=c["receipt"], at=at))
            claims.update(c["claims"])
            if c["idea"] and not idea:
                groups.add(c["idea"])
        result["reads"].extend(dict(op="design", at=at, idea=k) for k in sorted(groups))
        result["reads"].extend(dict(op="design", at=at, claim=k) for k in sorted(claims))
    if offset + PAGE < len(selected):
        result["next"] = dict(command, at=at, offset=offset + PAGE)
        result["reads"].append(result["next"])
    return result
