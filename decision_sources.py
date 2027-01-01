"""Pinned source routes for a participant's explicit investigation."""
from collections import Counter, defaultdict
from random import SystemRandom

from compare import fields, require, text
import consultation
import design_scan
from investigate import digest, encode
import stewardship
import upkeep as u


def prefix(guard, at, history):
    require(guard.can("catalog") and type(history) is bool, "check catalog grant")
    if at != guard.initial:
        require(guard.host.head(at)["pin"] == at, "unavailable view")
    if not history:
        return guard.host, None
    require(guard.can("full-prefix"), "full-prefix retention required")
    progress, history = design_scan.advance(guard, at)
    if history is None:
        return None, progress
    # Every retained event was just checked against the seal. The prefix over that history
    # decodes an event only when a read reaches it. Build it in this frame, as before reuse:
    # what a read makes of a deeply nested declaration depends on how much stack it has left.
    return design_scan.Prefix(guard.host, at, history.lend()), progress


def work_reader(host):
    if isinstance(host, design_scan.Prefix):
        return design_scan._Work(host.host, host.pin)
    return host


def keys(selector, entry):
    fields(selector, "route", ["value"])
    route = selector["route"]
    if route in ("purposes", "amendments"):
        pointers = entry.get("standing" if route == "purposes" else "amendments", [])
        found = {key for r in pointers for key in ("source:" + r["source"], "term:upkeep:source:" + r["source"])}
        if route == "purposes":
            found.update({"term:upkeep:subject:design/1", "word:design", "term:upkeep:word:design"})
        return found
    value = text(selector["value"])
    if route == "outer":
        return {"source:" + value}
    if route == "reverse":
        return {"reply:" + u.receipt_id(value), "term:upkeep:ref:" + value}
    require(route in ("source", "subject", "clue", "receipt"), "choose a source route")
    return u.lookup_keys(*(value if k == route else None for k in
                           ("clue", "receipt", "subject", "condition", "execution", "source", "use")))


def read(host, at, seeds):
    """One atomic lookup, even when an authorized guide spans native key batches."""
    if not seeds:
        return []
    if len(seeds) <= u.LIMIT or isinstance(host, design_scan.Prefix):
        rows = host.read(at, seeds)["reports"]
        require(all(r["project"] == host.project for r in rows), "wrong project")
        return rows
    ordered = sorted(seeds)
    require(len(ordered) <= 32 * u.LIMIT, "narrow the search")
    events, receipts = {}, {}
    size = 0
    for start in range(0, len(ordered), u.LIMIT):
        # No prefix of these results escapes on interruption. A retry replays
        # every batch at the same pin, including empty and overlapping ones.
        reports = host.read(at, ordered[start:start+u.LIMIT])["reports"]
        size += len(encode(reports))
        require(size <= 32 * 1024 * 1024, "catalog lookup too large")
        for row in reports:
            n, rid = row["event"], row["receipt"]
            require(row["project"] == host.project and receipts.setdefault(rid, n) == n
                    and events.setdefault(n, row) == row, "inconsistent catalog batches")
    return [events[n] for n in sorted(events)]


def original(row):
    f = row["finding"]
    v = u.decode(row)
    if v:
        return v
    return dict(kind="note", source=f["source"], revision=f["source_revision"], passage=f["note"],
                part=f.get("part"))


def origin(row):
    v = original(row)
    return v.get("execution") or [v["source"] or row["receipt"]]


def paths(v, row):
    return u.links(v) if "refs" in v else set((row["finding"].get("relation") or {}).values())


def roots(rows):
    """One representative per idea or locator, then the rest. Keep old, thin ideas in view."""
    def group(row):
        try:
            v = original(row)
        except stewardship.INCOMPLETE:
            # Retain the candidate and let the page flag its unknown meaning.
            return row["receipt"]
        return next((s for s in v.get("subjects", []) if s.startswith("idea:")),
                    v["source"] or row["receipt"])

    counts = Counter(map(group, rows))
    first, rest, seen = [], [], set()
    for row in sorted(rows, key=lambda r: (counts[group(r)], r["event"])):
        idea = group(row)
        (first if idea not in seen else rest).append(row)
        seen.add(idea)
    return first + rest


def seen(trace):
    opened, assessed = {}, {}
    for step in trace:
        for rid, item in step.get("openings", {}).items():
            opened[rid] = item
            assessed.pop(rid, None)
        assessed.update(step.get("assess", {}))
    return opened, assessed


def sample(rows, trace, stratum):
    """Draw by distinct reported origin. A reported origin need not be independent."""
    returned = {e for t in trace for e in t.get("returned", [])}
    screened = {e for t in trace for e in t.get("screened", [])}
    opened, assessed = seen(trace)
    exclusions = {k for k, a in assessed.items() if a["state"] == "exclude"}
    groups = defaultdict(list)
    require(stratum in ("untouched", "screened", "excluded"), "choose a sample")
    touched = {digest(origin(r)) for r in rows if r["event"] in returned or r["receipt"] in opened}
    for r in rows:
        key = digest(origin(r))
        if ((stratum == "untouched" and key not in touched) or
                (stratum == "screened" and r["event"] in screened and r["receipt"] not in opened) or
                (stratum == "excluded" and r["receipt"] in exclusions)):
            groups[key].append(r)
    random = SystemRandom()
    return [random.choice(items) for items in random.sample(list(groups.values()), min(6, len(groups)))]


NO_AMENDMENTS = "No amendment route configured. Check permitted alternatives independently."


def selector(spec):
    if spec["route"] in ("purposes", "amendments", "all"):
        return dict(route=spec["route"])
    return dict(route=spec["route"], value=spec["value"])


class InvalidLead(ValueError):
    """Refuse an unusable selector without logging an impossible retry."""


class NoOrigin(InvalidLead):
    """A completed lookup found no lead or no origin key."""


class LeadUnavailable(ValueError):
    """The initial receipt lookup failed before a lead could be confirmed."""


def unresolved_lead(trace, rid):
    # Never discard an incomplete search for a previously confirmed lead.
    pending = False
    for step in trace:
        if rid in step.get("confirmed_origins", []):
            return False
        request = step.get("read", {})
        if request.get("route") == "origin" and request.get("value") == rid:
            if not (step.get("lead_unavailable") or step.get("retired_origin")):
                return False
            pending = True
    return pending


def related(host, at, receipt, *, listing=False):
    """Candidates by reported execution OR exact source. Verify the inner declaration."""
    try:
        rid = u.receipt_id(receipt)
    except stewardship.INCOMPLETE as exc:
        raise InvalidLead("give the receipt of a lead") from exc
    try:
        leads = read(host, at, {"receipt:" + rid})
    except stewardship.INCOMPLETE as exc:
        raise LeadUnavailable("incomplete receipt lookup") from exc
    if not leads:
        raise NoOrigin("No lead available at this cutoff.")
    lead, = leads
    require(lead["receipt"] == rid, "wrong lead")
    try:
        initial = original(lead)
    except stewardship.INCOMPLETE as exc:
        raise InvalidLead("choose a readable lead") from exc
    execution, source = initial.get("execution"), initial["source"]
    if not execution and not source:
        raise NoOrigin("The lead has no source or execution.")
    keys = u.lookup_keys(None, None, None, None, execution, source, None)
    items, relationships = [], {}
    for row in read(host, at, keys):
        try:
            v = original(row)
        except stewardship.INCOMPLETE:
            if not listing:
                raise  # A watch cannot confirm membership from an unreadable record.
            items.append(row)
            relationships[row["receipt"]] = dict(same_execution=None, same_locator=None)
            continue
        run = bool(execution and v.get("execution") == execution)
        place = bool(source and v["source"] == source)
        if place or run:
            items.append(row)
            relationships[row["receipt"]] = dict(same_execution=run, same_locator=place)
    require(rid in relationships, "lead missing from origin lookup")
    return items, relationships


def reason(trace, at, spec):
    """Keep only the explicitly selected assessment, apart from the caller's private context."""
    fields(spec, "route value question use exception reopen", ["subject"])
    rid = u.receipt_id(spec["value"])
    opened, assessed = seen(trace)
    require(spec["route"] == "reason" and rid in assessed and not opened[rid].get("reopen"),
            "open and assess the original before proposing a reason")
    item, report = opened[rid], assessed[rid]
    return dict(receipt=rid, event=item["event"], source=text(item["source"]), revision=text(item["revision"]),
                at=at, **{k: report[k] for k in ("by", "state", "because")},
                **{k: text(spec[k]) for k in ("question", "use", "exception", "reopen")})


def comparison(trace, at, value):
    """Private context for the selected purpose. Never convert a missing report into a verdict."""
    ideas = [s[5:] for s in value.get("subjects", []) if s.startswith("idea:")]
    step = next((s for s in reversed(trace) if "work" in s), None)
    if not step or step.get("at") != at:
        return dict(status="No comparison at this cutoff.", purposes=ideas)
    work = step["work"]
    reports = {}
    for idea in ideas:
        states = {r["state"] for r in work.get("reports", []) if r["idea"] == idea}
        reports[idea] = sorted(states)
    return dict(status="Reported states only. An empty list means no report in the last comparison. "
                       "Verify actual provision and competing accounts independently.",
                purposes=ideas, states=reports, gaps=step["gaps"])


def propose(host, at, trace, spec):
    chosen = reason(trace, at, spec)
    rid = chosen["receipt"]
    row, = read(host, at, {"receipt:" + rid})
    value = original(row)
    require((rid, chosen["event"], chosen["source"], chosen["revision"]) ==
            (row["receipt"], row["event"], value["source"], value["revision"])
            and value["kind"] in u.FINDINGS | {"note"} and not value["passage"].startswith("commonbasis:"),
            "check the original before drafting")
    labels = [k + ":" + chosen[k] for k in ("question", "because", "exception")]
    labels.extend("planning/" + k + ":" + chosen[k] for k in ("use", "reopen", "by", "state", "at"))
    # Mark any inherited conditions, including older questions, as quotations
    # rather than a second set of current labels. Preview reconstructs the links.
    changes = dict(subjects=[text(spec.get("subject", "planning"))],
                   conditions=labels + ["Original condition: " + x for x in value.get("conditions", [])],
                   proposition=chosen["because"], scope=chosen["use"], rivals=[chosen["exception"]],
                   check=chosen["reopen"])
    draft = dict(op="preview", at=at, mode="alternative", receipt=rid, changes=changes)
    return dict(reason=chosen, draft=draft, prior=dict(route="reverse", value=rid),
                comparison=comparison(trace, at, value),
                standing="Draft only. Check the original conditions, prior interpretations, corrections and "
                         "authority before a separate findings preview. A reviewer decides standing."), {}


def last_page(trace, spec):
    for step in reversed(trace):
        if "rechecks" in step:
            break
        if "inventory" in step and step["read"].get("route") == spec["route"] and (
                selector(spec) == selector(step["read"])):
            return step


def inspect(guard, host, at, spec, trace):
    if spec["route"] == "reason":
        return propose(host, at, trace, spec)
    fields(spec, "route", ["value", "offset", "limit", "known", "walk"])
    route = spec["route"]
    known = spec.get("known", [])
    u.strings(known)
    for rid in known:
        u.receipt_id(rid)
    start, size = spec.get("offset", 0), spec.get("limit", 12)
    require(type(start) is int and start >= 0 and type(size) is int and 1 <= size <= 64, "invalid page")
    gaps, probe = [], dict(status="untested")
    entry = guard.profile.get("entry", {})
    lead_unavailable = False
    walked = route in ("purposes", "amendments", "origin")
    first = len(trace)
    if "walk" in spec or (walked and start):
        previous = last_page(trace, spec) if walked else None
        require(start and previous and previous.get("at") == at and previous.get("continuation") == spec,
                "use the offered next page at this cutoff or restart the read")
        first = previous["first"]
    if route in ("all", "sample"):
        require(isinstance(host, design_scan.Prefix), "requires a history investigation")
        rows = list(host.originals.values())
        if route == "sample":
            require(not start and size >= 6, "sample once")
            rows = sample(rows, trace, spec["value"])
    elif route == "origin":
        require(not known, "check known receipts separately")
        opened, _ = seen(trace[:first])
        returned = {n for t in trace[:first] for n in t.get("returned", [])}
        screened = {n for t in trace[:first] for n in t.get("screened", [])}
        try:
            matches, relationships = related(host, at, spec["value"], listing=True)
        except NoOrigin as exc:
            if not unresolved_lead(trace, spec["value"]):
                raise
            retired = dict(at=at, value=spec["value"], because=str(exc))
            # No inventory was established. The selector is unusable at this
            # cutoff only. Retain it so a refresh can notice a later arrival.
            return (dict(items=[], total=None, next=None, gaps=[], retired_origin=retired),
                    dict(read=spec, inventory=None, gaps=[], retired_origin=retired))
        except InvalidLead:
            raise
        except stewardship.INCOMPLETE as exc:
            lead_unavailable = isinstance(exc, LeadUnavailable)
            matches = []
            gaps.append("Origin lookup incomplete. Check the source, a narrower route or permitted originals.")
        rows = [r for r in matches if r["receipt"] != spec["value"] and r["receipt"] not in opened]
    else:
        seeds = keys(selector(spec), entry)
        if not seeds:
            require(route == "amendments", "no route")
        try:
            rows = read(host, at, seeds)
            if route == "purposes":
                rows = roots(rows)
        except stewardship.INCOMPLETE:
            rows = []
            gaps.append("Route incomplete. Try permitted originals or a narrower read.")
        if known and seeds:
            try:
                direct = read(guard.host, at, seeds)
                missing = sorted(set(known) - {r["receipt"] for r in direct})
                probe = dict(status="miss" if missing else "found", missing=missing, total=len(direct))
            except stewardship.INCOMPLETE:
                probe = dict(status="failed")
    # A failed lookup has no inventory to page. A successful lookup
    # can still enumerate candidates whose contents remain unreadable.
    interrupted = bool(gaps)
    ids = [r["receipt"] for r in rows]
    unreadable = []
    counts = Counter()
    for r in rows:
        try:
            counts[digest(origin(r))] += 1
        except stewardship.INCOMPLETE:
            unreadable.append(r["event"])
    if unreadable:
        gaps.append("Unreadable events " + str(unreadable[:10]))
    shown = []
    for n, row in enumerate(rows[start:start+size], start+1):
        rid = row["receipt"]
        card = dict(event=row["event"], receipt=rid, position=n, read=dict(route="open", receipts=[rid]))
        if row["event"] not in unreadable:
            v = original(row)
            card.update(source=v["source"], revision=v["revision"], kind=v["kind"],
                        excerpt=(v.get("proposition") or v["passage"])[:240],
                        preview=consultation.preview(v), same_origin=counts[digest(origin(row))],
                        subjects=v.get("subjects", [])[:8], references=sorted(paths(v, row))[:4])
        else:
            card["incomplete"] = True
        if route == "origin":
            card.update(relationships[rid], previewed_before=row["event"] in returned,
                        screened_before=row["event"] in screened)
        elif row["event"] not in unreadable and (v["source"] or v.get("execution")):
            card["related"] = dict(route="origin", value=rid)
        shown.append(card)
    next_page = dict(spec, offset=start+size) if start+size < len(rows) else None
    inventory = digest(sorted(r["receipt"] for r in matches)) if route == "origin" else digest(sorted(ids))
    record = dict(read=spec, total=len(rows), returned=[r["event"] for r in shown],
                  inventory=inventory, gaps=gaps, probe=probe)
    result = dict(items=shown, total=len(rows), origins=len(counts), gaps=gaps, next=next_page, probe=probe,
                  known_missing=sorted(set(known)-set(ids)))
    if route in ("purposes", "amendments"):
        pointers = entry.get("standing" if route == "purposes" else "amendments", [])
        result.update(entry_version=digest(entry), pointer_count=len(pointers))
        if len(pointers) <= 64:
            result["pointers"] = pointers
        else:
            result["guide_read"] = consultation.guide_page(digest(entry), at)
        if not pointers and route == "amendments":
            result["notice"] = NO_AMENDMENTS
    if route == "origin":
        if lead_unavailable:
            record["lead_unavailable"] = True
        result.update(already_open=sum(r["receipt"] in opened for r in matches),
                      boundary="Unopened siblings at the start of this walk, excluding the lead. "
                               "A shared locator can include different runs. Verify independence at source.")
    if walked:
        walk = digest([at, first, digest(entry), selector(spec), ids])
        if interrupted or (start and walk != spec["walk"]):
            if not interrupted:
                gaps.append("Walk changed. Start again at the first page.")
            retry = {k: v for k, v in spec.items() if k not in ("offset", "walk")}
            result.update(next=None, retry=retry)
        elif next_page:
            next_page["walk"] = walk
            record.update(first=first, continuation=next_page)
            record["paging_gap"] = "More " + route + " matches. Follow next before relying on this route."
            gaps.append(record["paging_gap"])
    return result, record


def linked(host, at, rows):
    """Return immediate attachments, direct sources and changed inputs for reviewed claims."""
    ids = {r["receipt"] for r in rows}
    seeds = {s for rid in ids for s in ("reply:" + rid, "term:upkeep:ref:" + rid, "review:" + rid)}
    page = host.read(at, seeds)
    incoming, claims = defaultdict(list), defaultdict(list)
    for r in page["reports"]:
        v = original(r)
        for rid in paths(v, r) & ids:
            incoming[rid].append(r["receipt"])
    for r in page["history"]:
        for item in r["change"]["inputs"]:
            if item["receipt"] in ids:
                claims[item["receipt"]].append(r["change"]["claim"]["id"])
    by_claim = defaultdict(list)
    if claims:
        all_claims = {"claim:" + k for names in claims.values() for k in names}
        for pub in host.read(at, all_claims)["history"]:
            by_claim[pub["change"]["claim"]["id"]].append(pub)
    return incoming, {rid: {name: by_claim[name] for name in sorted(set(names))} for rid, names in claims.items()}


def open_records(host, at, receipts):
    u.strings(receipts)
    require(1 <= len(receipts) <= 16, "open one to sixteen records")
    ids = [u.receipt_id(rid) for rid in receipts]
    rows = read(host, at, {"receipt:" + rid for rid in ids})
    by_id = {r["receipt"]: r for r in rows}
    require(len(rows) == len(ids) and by_id.keys() == set(ids), "missing original")
    gaps = []
    try:
        incoming, claims = linked(host, at, rows)
    except stewardship.INCOMPLETE:
        gaps = ["Attachment history unavailable. Inspect the related sources independently."]
        incoming, claims = {}, {}
    evidence, opened = [], {}
    for rid in ids:
        row = by_id[rid]
        value = original(row)
        reviews = claims.get(rid, {})
        links = set(incoming.get(rid, [])) | paths(value, row)
        for history in reviews.values():
            for pub in history:
                links.update(i["receipt"] for i in pub["change"]["inputs"])
        links.discard(rid)
        conditions = list(value.get("conditions", []))
        if row["finding"].get("part"):
            conditions.append(row["finding"]["part"])
        for history in reviews.values():
            for pub in history:
                change = pub["change"]
                for item in change["inputs"]:
                    if item["receipt"] == rid:
                        if item.get("part"):
                            conditions.append(item["part"])
                        conditions.extend([change["claim"]["scope"], change["unknown"], change["next"]])
        for _, limits in consultation.qualifications(value):
            conditions.extend(limits)
        opened[rid] = dict(event=row["event"], source=value["source"], revision=value["revision"],
                           origin=digest(origin(row)), conditions=conditions, links=sorted(links),
                           version=digest([row["finding"], row["event"], row["actor"], row["run"],
                                           sorted(links), reviews]))
        evidence.append(dict(receipt=rid, event=row["event"], actor=row["actor"], reporter=row["run"],
                             value=value, finding=row["finding"], relation=row["finding"].get("relation"),
                             reviews=reviews, links=sorted(links), conditions=conditions))
    return dict(originals=evidence, gaps=gaps), dict(openings=opened, gaps=gaps)


def watch(host, at, entry, selector):
    """Replay declared matching even where no receipt originally matched."""
    if selector["route"] == "origin":
        fields(selector, "route value")
        rows, _ = related(host, at, selector["value"])
        return sorted(r["receipt"] for r in rows)
    seeds = keys(selector, entry)
    require(seeds, "route not configured")
    return sorted(r["receipt"] for r in read(host, at, seeds))
