"""Decision-first consultation and portable catalog evidence. Locators are always data."""

from compare import fields, require, text
from investigate import digest, encode
from projection import position
import stewardship
import upkeep as u
import work_context


OPS = {"consult", "work-context", "grounds", "claim", "locate", "search", "original", "reference", "recheck"}
PAGE = 6
ENTRY_BYTES = 128 * 1024
VERSION = "catalog-inputs/1"
LIMIT = "Up to 512 candidate events per catalog read and 512 uncovered events. Narrow or rebuild on a gap."
VERIFY = ("Verify original sources, later amendments and contrary evidence independently. "
          "A match cannot establish current scope or actual reliance.")


def validate_entry(entry):
    fields(entry, "", ["standing", "amendments", "claims", "terms", "work"])
    if "work" in entry:
        work_context.validate(entry["work"])
    for key in ("standing", "amendments"):
        rows = entry.get(key, [])
        require(isinstance(rows, list), "expected source list")
        for row in rows:
            fields(row, "source revision")
            text(row["source"])
            text(row["revision"])
    for key in ("claims", "terms"):
        u.strings(entry.get(key, []))
    require(all(u.words(term) and len(term.encode()) <= 4096 for term in entry.get("terms", []))
            and len(encode(entry)) <= ENTRY_BYTES, "entry exceeds supported size or terms")


def guide_page(version, at, offset=0):
    return dict(op="grounds", at=at, offset=offset, cursor=digest([version, at, offset]))


def grounds(guard, command, at, offset):
    """Show the declared project route independently of any task words."""
    entry = guard.profile.get("entry", {})
    version = digest(entry)
    # This is a stateless read. Check the supplied position against this
    # guide and cutoff. The recipient can compare adjacent half-open spans.
    if offset or "cursor" in command:
        require(command.get("cursor") == digest([version, at, offset]),
                "restart at the first page of this guide")
    choices, reads = [], []
    reads.append(dict(op="design", at=at))
    if guard.can("full-prefix"):
        reads.append(dict(op="design", history=True, at=at))
    for group in ("standing", "amendments"):
        for row in entry.get(group, []):
            choices.append(dict(group=group, **row, read=dict(op="locate", source=row["source"], at=at)))
    for claim in entry.get("claims", []):
        choices.append(dict(group="claims", claim=claim, read=dict(op="claim", claim=claim, at=at)))
    for term in entry.get("terms", []):
        choices.append(dict(group="terms", words=term, read=dict(op="search", words=term, at=at)))
    require(not offset or offset < len(choices), "past the end of this guide")
    # The opening stays short. A deliberate walk of a large guide needs
    # fewer requests than repeating the six-item opening at every position.
    size = 64 if command["op"] == "grounds" and len(choices) > 64 else PAGE
    shown = choices[offset:offset + size]
    reads.extend(r["read"] for r in shown)
    more = offset + size < len(choices)
    if more:
        reads.append(guide_page(version, at, offset + size))
    gaps = [f"No configured {key} sources." for key in ("standing", "amendments") if not entry.get(key)]
    if more:
        gaps.append("More project sources remain. Continue with grounds.")
    optional = {}
    if command["op"] == "consult":
        question = text(command["question"])
        require(len(question.encode()) <= 4096, "give a shorter decision")
        if "work" in command:
            optional["work"] = work_context.start(guard, command["work"], reads, gaps)
        if u.words(question):
            reads.append(dict(op="search", words=question, at=at))
        else:
            gaps.append("Choose a task word or exact locator separately.")
    checked = dict(available=guard.can("decision"),
                   scope="A checked question needs full-prefix and decision grants. Reporting needs record.")
    if checked["available"]:
        d = guard.decision
        if "results_through" in d:
            checked["read"] = dict(op="prepare-return", query=dict(receipt=d["question"], consumer=d["use"],
                                                                   through=d["results_through"]))
        elif "returning" in d:
            checked["read"] = dict(op="prepare-return", query=dict(name=d["question"], use=d["use"]))
        else:
            checked["read"] = dict(op="prepare", query=dict(name=d["question"]))
    if command["op"] == "consult":
        import planning
        optional["account"] = dict(op="account", question=question, at=at, history=guard.can("full-prefix"),
                                   **planning.context(command))
        optional["after_purposes"] = dict(route="planning")
        optional["account"]["entry_version"] = version
    return dict(at=at, **optional, entry_version=version, sources=shown, total=len(choices), reads=reads,
                offset=offset, through=offset + len(shown),
                gaps=gaps, checked=checked, decline=dict(op="decline"),
                order=["Check declared purpose and amendments before narrowing to task words.",
                       "Open decisive originals and objections. Ask which intention this choice might overlook.",
                       "Return a recommendation, grounds for and against, scope, gaps and a reopening condition."],
                scope="Approved pointers only. The host does not open paths. " + VERIFY)


def publications(host, claim, at, offset):
    key = text(claim)
    rows = host.read(at, ["claim:" + key])["history"]
    rows = [r for r in reversed(rows) if r["change"]["claim"]["id"] == key]
    shown = rows[offset:offset + PAGE]
    reads = [dict(op="open", at=at, receipt=i["receipt"]) for row in shown for i in row["change"]["inputs"]]
    if offset + PAGE < len(rows):
        reads.append(dict(op="claim", claim=key, at=at, offset=offset + PAGE))
    return dict(at=at, history=shown, total=len(rows), reads=reads,
                scope="Publication history for this claim only. Check challenges on its inputs. " + VERIFY,
                limits=LIMIT)


def qualifications(value):
    """Named limits on use, including those recorded outside the passage or conditions."""
    for key in ("scope", "check", "uncertainty", "next", "rivals", "premises", "return_at", "deadline",
                "end", "position", "rule", "grounds", "alternatives", "survives", "answer", "outcome",
                "reason", "status", "remaining", "reopen", "acceptance"):
        raw = value.get(key)
        if raw:
            yield key, raw if isinstance(raw, list) else [raw]
    gaps = value.get("assessment", {}).get("gaps")
    if gaps:
        yield "assessment_gaps", gaps


def preview(value, standing="unchecked", replies=()):
    """Keep the limits distinct from truncation of the quoted field itself."""
    v = value
    quote = v.get("proposition") or v["passage"]
    limits = {}
    omitted = {}
    sections = dict(qualifications(v))
    if v.get("part"):
        sections["part"] = [v["part"]]
    if v.get("conditions"):
        sections["conditions"] = v["conditions"]
    for key, values in sections.items():
        limits[key] = [x[:240] for x in values[:4]]
        if len(values) > 4 or any(len(x) > 240 for x in values):
            omitted[key] = "Open the original for all " + str(len(values)) + " entries in full."
    if v.get("proposition"):
        omitted["passage"] = "The displayed proposition is a reading. Check the passage."
    if len(replies) > 4:
        omitted["replies"] = "Follow the linked history."
    return dict(field="proposition" if v.get("proposition") else "passage",
                clipped=len(quote) > 240, limits=limits, omitted=omitted, standing=standing,
                replies=list(replies[:4]), incomplete=bool(omitted) or len(quote) > 240)


def add_previews(result, previews):
    # Keep near-limit reads usable. All earlier follow-ups remain available.
    import basis
    if len(encode(result)) + len(encode(previews)) + 1024 < basis.CAP:
        result["scope"] = "Previews are navigation only. Inspect the pinned originals. " + result["scope"]
        for item, detail in zip(result["matches"], previews):
            item["preview"] = detail
    elif previews:
        note = "Previews incomplete. Use the pinned reads for qualifications and standing."
        result["scope"] = note if len(result["scope"]) >= len(note) else "Open pinned reads."
    return result


def describe(row):
    value = u.decode(row)
    f = row["finding"]
    if value is None:
        return dict(kind="note" if not f["note"].startswith("commonbasis:") else "other format",
                    source=f["source"], revision=f["source_revision"], excerpt=f["note"][:240])
    return dict(kind=value["kind"], source=value["source"], revision=value["revision"],
                excerpt=value.get("proposition", value["passage"])[:240])


def matches(host, command, at, offset):
    """Read only direct matches first. A broad word or linked subject cannot crowd out an exact locator."""
    exact = command["op"] == "locate"
    by_idea = exact and "idea" in command
    if by_idea:
        from design import slug
        subject = "idea:" + slug(command["idea"])
        keys = {"term:upkeep:subject:" + subject}
    elif exact:
        source = text(command["source"])
        keys = u.lookup_keys(None, None, None, None, None, source, None)
    else:
        words = text(command["words"])
        require(len(words.encode()) <= 4096 and u.words(words), "give a distinctive word")
        keys = u.lookup_keys(words, None, None, None, None, None, None)
    start = dict(host.cost)
    items, reads, gaps, saved, previews = [], [], [], [], []
    try:
        rows = host.read(at, keys)["reports"]
        total = len(rows)
        for row in reversed(rows[max(0, total-offset-PAGE):max(0, total-offset)]):
            rid = u.receipt_id(row["receipt"])
            try:
                item = describe(row)
                require(row["project"] == host.project, "inconsistent match")
                if by_idea:
                    value = u.decode(row)
                    require(value and subject in value["subjects"], "wrong subject")
                elif exact:
                    require(item["source"] == source, "wrong source")
            except stewardship.INCOMPLETE:
                gaps.append("Unverified catalog entry " + rid)
                continue
            items.append(dict(receipt=rid, event=row["event"], **item))
            previews.append(preview(u.decode(row) or dict(passage=row["finding"]["note"],
                                                         part=row["finding"].get("part"))))
            reads.extend([dict(op="original", at=at, receipt=rid), dict(op="open", at=at, receipt=rid)])
        if offset + PAGE < total:
            reads.append(dict(command, at=at, offset=offset + PAGE))
    except stewardship.INCOMPLETE:
        total = None
        gaps.append("Catalog search incomplete. Try a literal locator, a narrower term or a refreshed index.")
    activity = {k: host.cost[k] - start[k] for k in ("hits", "loaded", "scanned")}
    if not exact:
        try:
            found = host.find(words, at)
            saved = [dict(q, saved_name=q["name"]) for q in found.get("questions", [])]
            reads.extend(q["read"] for q in saved if "read" in q)
            if found.get("incomplete"):
                gaps.append("Narrow the word search for saved question names.")
        except stewardship.INCOMPLETE:
            gaps.append("Saved question lookup incomplete.")
    route = "literal subject" if by_idea else "literal source" if exact else "any catalog word"
    result = dict(at=at, route=route, total=total, matches=items,
                saved=saved, reads=reads, gaps=gaps, limits=LIMIT, index=activity,
                accounting="Direct search only. Hits count index entries, not returned records.",
                scope="Open linked history separately. Use saved_name to ask, matched for search terms. " + VERIFY)

    return add_previews(result, previews)


def originals(host, at, receipts):
    u.strings(receipts)
    require(1 <= len(receipts) <= 16, "name one to sixteen inputs")
    keys = ["receipt:" + u.receipt_id(r) for r in receipts]
    rows = host.read(at, keys)["reports"]
    found = {r["receipt"]: r for r in rows}
    require(found.keys() == set(receipts) and len(rows) == len(receipts) and
            all(row["project"] == host.project for row in rows), "check named inputs")
    return [found[r] for r in receipts]


def issue(guard, at, receipts):
    rows = originals(guard.host, at, receipts)
    # The receipt names a version of the reported account. Its source can still move independently.
    inputs = [dict(receipt=r["receipt"], event=r["event"], version=digest(r)) for r in rows]
    p = guard.profile
    return dict(format=VERSION, at=at, inputs=inputs, entry=digest(p.get("entry", {})),
                audience=digest(p["audience"]), generation=digest(p["generation"]),
                reader=digest([p["program"], p["build"]]))


def linked(host, at, receipts):
    from design import claim_trace
    page, rows, histories = claim_trace(host, at, {"receipt:" + r for r in receipts})
    require(set(receipts) <= rows.keys(), "missing named receipt")
    page["claims"] = sorted(histories)
    require(not any(error["kind"] == "coverage" for error in page["causes"]), "check catalog bounds")
    return {r["receipt"]: digest([r["digest"], r["reviews"]]) for r in page["records"]}, page


def recheck(guard, ref):
    fields(ref, "format at inputs entry audience generation reader")
    require(ref["format"] == VERSION and len(encode(ref)) <= 8192, "unsupported reference")
    pin = text(ref["at"])
    position(pin, guard.host.project)
    at = guard.initial
    receipts = [item["receipt"] for item in ref["inputs"]]
    prior = issue(guard, pin, receipts)
    current = issue(guard, at, receipts) if pin != at else prior
    for key in ("inputs", "audience", "generation"):
        require(encode(ref[key]) == encode(prior[key]) == encode(current[key]), "wrong inputs or audience")
    changes = [key for key in ("entry", "reader") if ref[key] != current[key]]
    reads = [dict(op="grounds", at=at)]
    for rid in receipts:
        reads.extend([dict(op="original", at=at, receipt=rid), dict(op="open", at=at, receipt=rid)])
    try:
        old, before = linked(guard.host, pin, receipts)
        new, after = linked(guard.host, at, receipts) if at != pin else (old, before)
        changed = sorted(rid for rid in old.keys() | new.keys() if old.get(rid) != new.get(rid))
        if changed:
            changes.append("linked records or review")
        gaps = sorted(set(before["gaps"] + after["gaps"]))
        causes = after["causes"]
        reads.extend(dict(op="claim", at=at, claim=k) for k in after["claims"])
    except stewardship.INCOMPLETE:
        changed, causes = None, []
        gaps = ["Linked history incomplete. " + LIMIT]
    return dict(at=at, before=pin, originals_verified=receipts, changes=changes, linked_changes=changed,
                gaps=gaps, causes=causes, reads=reads,
                scope="Only named catalog inputs verified. The supplied list and earlier metadata are untrusted. "
                      "Check omissions and changed sources outside the store even at the same pin. " + VERIFY)


def handle(guard, command):
    op = command["op"]
    if op == "work-context":
        return work_context.resume(guard, command)
    if op == "recheck":
        fields(command, "op reference")
        return recheck(guard, command["reference"])
    if op == "reference":
        fields(command, "op at receipts")
        ref = issue(guard, text(command["at"]), command["receipts"])
        return dict(at=ref["at"], reference=ref,
                    scope="Share only with approval for this audience. No authority, search text or reliance travels.")
    if op == "original":
        fields(command, "op at receipt")
        at = text(command["at"])
        row, = originals(guard.host, at, [command["receipt"]])
        return dict(at=at, original=row, reads=[dict(command, op="open")], scope="One receipt only. " + VERIFY)
    required = {"consult": "question", "grounds": "", "claim": "claim", "search": "words", "locate": "source"}
    if op == "locate" and "idea" in command:
        required["locate"] = "idea"
    import planning
    optional = ["at", "offset", "cursor"] if op == "grounds" else ["at", "offset"]
    fields(command, "op " + required[op], [*planning.CONTEXT, "work"] if op == "consult" else optional)
    at = text(command.get("at", guard.initial))
    if at != guard.initial:
        require(guard.host.head(at)["pin"] == at, "check cutoff")
    offset = command.get("offset", 0)
    require(type(offset) is int and offset >= 0, "invalid page")
    if op in ("consult", "grounds"):
        return grounds(guard, command, at, offset)
    if op == "claim":
        return publications(guard.host, command["claim"], at, offset)
    return matches(guard.host, command, at, offset)
