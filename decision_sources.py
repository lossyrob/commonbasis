"""Pinned source routes for a participant's explicit investigation."""
from collections import Counter, defaultdict
from random import SystemRandom

from compare import fields, require, text
import consultation
import design_scan
from investigate import digest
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
    if not seeds:
        return []
    result = host.read(at, seeds)
    require(all(r["project"] == host.project for r in result["reports"]), "wrong project")
    return result["reports"]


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
        v = original(row)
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


def inspect(guard, host, at, spec, trace):
    fields(spec, "route", ["value", "offset", "limit", "known"])
    route = spec["route"]
    known = spec.get("known", [])
    u.strings(known)
    for rid in known:
        u.receipt_id(rid)
    start, size = spec.get("offset", 0), spec.get("limit", 12)
    require(type(start) is int and start >= 0 and type(size) is int and 1 <= size <= 64, "invalid page")
    gaps, probe = [], dict(status="untested")
    entry = guard.profile.get("entry", {})
    if route in ("all", "sample"):
        require(isinstance(host, design_scan.Prefix), "requires a history investigation")
        rows = list(host.originals.values())
        if route == "sample":
            require(not start and size >= 6, "sample once")
            rows = sample(rows, trace, spec["value"])
    else:
        seeds = keys(selector(spec), entry)
        if not seeds:
            require(route == "amendments", "no route")
        try:
            rows = read(host, at, seeds)
        except stewardship.INCOMPLETE:
            rows = []
            gaps.append("Route incomplete. Try permitted originals or a narrower read.")
        if route == "purposes":
            rows = roots(rows)
        if known and seeds:
            try:
                direct = read(guard.host, at, seeds)
                missing = sorted(set(known) - {r["receipt"] for r in direct})
                probe = dict(status="miss" if missing else "found", missing=missing, total=len(direct))
            except stewardship.INCOMPLETE:
                probe = dict(status="failed")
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
        shown.append(card)
    next_page = dict(spec, offset=start+size) if start+size < len(rows) else None
    result = dict(items=shown, total=len(rows), origins=len(counts), gaps=gaps, next=next_page, probe=probe,
                  known_missing=sorted(set(known)-set(ids)))
    if route in ("purposes", "amendments"):
        result["pointers"] = entry.get("standing" if route == "purposes" else "amendments", [])
    if route == "amendments" and not result["pointers"]:
        result["notice"] = NO_AMENDMENTS
    record = dict(read=spec, total=len(rows), returned=[r["event"] for r in shown],
                  inventory=digest(sorted(ids)), gaps=gaps, probe=probe)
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
    seeds = keys(selector, entry)
    require(seeds, "route not configured")
    return sorted(r["receipt"] for r in read(host, at, seeds))
