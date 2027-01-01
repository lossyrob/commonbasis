"""Routes from a decision to prior questions. Project text is evidence only."""
from collections import Counter
import sys

import basis
from compare import fields, require, text
import consultation
import decision_sources as sources
from investigate import digest, encode
from projection import position
import stewardship
import upkeep as u


CONTEXT = ("affected", "scope", "timing", "facts", "beliefs")
PURPOSE = "purpose goal objective intent"
QUESTIONS = "lesson exception specialist question"
STOP = set("are but can the this that were have should could would what which when where who why how "
           "about with without from for our not and any their they then before after only does will".split())
HEADER = "Pending specialist account v1\n"


def context(data, limit=8192):
    extra = {k: data[k] for k in CONTEXT if k in data}
    for k, v in extra.items():
        if k in ("facts", "beliefs"):
            u.strings(v)
        else:
            text(v)
    require(len(encode(extra)) <= limit, "shorten the decision context")
    return extra


def terms(phrases):
    return {w for phrase in phrases for w in u.words(phrase)
            if 3 <= len(w.encode()) <= 48 and w not in STOP and not w.isdecimal()}


def clues(data):
    # Do not seed a search from the caller's hypothesis or deadline.
    return terms([data["question"], data.get("affected", ""), data.get("scope", ""), *data.get("facts", [])])


def batches(words):
    """Fit even the direct client's short search. Report the selection, never claim completeness."""
    result = []
    for word in sorted(words, key=lambda w: (-len(w), w)):
        if len(result) == 24 or len(" ".join(result + [word]).encode()) > 480:
            yield " ".join(result)
            result = []
        result.append(word)
    if result:
        yield " ".join(result)


def offline(data):
    """No client, credentials, files or dispatch. Return words for a separately guarded read."""
    fields(data, "question", [*CONTEXT, "at", "page"])
    require(len(text(data["question"]).encode()) <= 4096, "shorten the question")
    context(data)
    words = clues(data)
    choices = list(batches(words))
    result = dict(discover=dict(purposes=PURPOSE, prior_questions=QUESTIONS, choice=choices[0] if choices else ""),
                  more_choices=choices[1:],
                  scope="Suggested words only. Use permitted searches at one verified pin. Check the project "
                        "entry, later qualifications and contrary originals before comparing the queue. "
                        "A miss leaves other wording and unlinked sources open.")
    require(("page" in data) == ("at" in data), "give one authorized page and its full cutoff")
    if "page" not in data:
        return result
    page, at = data["page"], text(data["at"])
    require(page["pin"] == at, "different discovery cutoff")
    _, end = position(at, u.receipt_id(at.split(":")[1]))
    require(isinstance(page["items"], list) and len(page["items"]) <= 50, "use one discovery page")
    leads = []
    for item in page["items"]:
        n = item["event"]
        require(type(n) is int and 0 < n <= end, "event outside cutoff")
        matched = item["matched_terms"]
        u.strings(matched)
        # Do not relay argument arrays or execute text from the page.
        leads.append(dict(event=n, matched=matched, disputed=item["thread_disputed"], withdrawn=item["withdrawn"],
                          later_reply=item.get("latest_reply"), exact=item["exact"],
                          from_events=[route["from_event"] for route in item["via"]],
                          other_words=next(batches(terms([item["excerpt"]]) - words - set(matched)), "")
                          if not item["excerpt"].startswith("commonbasis:") else ""))
    return dict(result, at=at, leads=leads, next_after=page["next_after"], unmatched=page["unmatched"],
                check="Unverified previews. Open a relevant event at this pin with the authorized reader. "
                      "Check the original, replies and review inputs. Try a distinctive word from the purpose "
                      "or its exception separately. Continue the same search for remaining pages.")


def main():
    try:
        raw = encode(offline(basis.strict(sys.stdin.buffer.read(basis.CAP + 1))))
        require(len(raw) <= basis.CAP, "split this page")
    except stewardship.INCOMPLETE:
        sys.exit("Expected a short question and optionally one discovery page at its full pin.")
    sys.stdout.buffer.write(raw + b"\n")


def prior(value):
    """Extract a *reported* question, never a decision or an authority assertion."""
    raw = value["passage"]
    # A structured interpretation may quote a whole earlier account.
    # Its direct citations and labels belong to the interpretation itself.
    if value.get("kind") == "note" and raw.startswith(HEADER):
        packet = basis.strict(raw[len(HEADER):].encode())
        require(packet["format"] == "decision-account/1", "unsupported account")
        lesson = packet["lesson"]
        if lesson is None:
            return None
        fields(lesson, "question because exception")
        for line in lesson.values():
            text(line)
        # These are suggested reads only. No input is opened on the author's say-so.
        ids = sorted(u.receipt_id(key) for key in packet["premises"] if not key.startswith("outside:"))
        return lesson, ids
    labels = {}
    for line in value.get("conditions", []):
        key, sep, phrase = line.partition(":")
        selected = key.startswith("planning/") and key[9:] in ("use", "reopen", "by", "state", "at")
        if sep and (key in ("question", "because", "exception") or selected):
            name = key[9:] if selected else key
            require(name not in labels, "ambiguous label")
            labels[name] = text(phrase)
    if "question" in labels:
        return labels, sorted(u.links(value))


def retired(trace, pin, spec, version, count):
    """Only a complete, gap-free replacement walk can retire older batch positions."""
    older = [step for step in trace if step.get("read", {}).get("route") == "planning"]
    obsolete = {step["read"].get("batch", 0) for step in older} - set(range(count))
    if not obsolete:
        return []
    # Walk back from the final page through the actual offered continuations.
    # A refresh, partial retry or a changed term partition cannot join two walks.
    for step in reversed(trace):
        if not spec.get("batch") and not spec.get("offset"):
            return sorted(obsolete)
        if "rechecks" in step:
            return []
        if step.get("read", {}).get("route") == "planning":
            if (step.get("at") != pin or step.get("gaps") or step.get("expansion") != version
                    or step.get("continuation") != spec):
                return []
            spec = step["read"]
    return []


def inspect(guard, host, pin, spec, journal):
    """Search direct reports, then borrow words from recorded purposes at this same cutoff."""
    fields(spec, "route", ["offset", "limit", "batch"])
    batch = spec.get("batch", 0)
    require(type(batch) is int and batch >= 0, "invalid search batch")
    start, size = spec.get("offset", 0), spec.get("limit", 8)
    require(type(start) is int and start >= 0 and type(size) is int and 1 <= size <= 16, "invalid page")
    rows, searched = {}, {}
    gaps = list(getattr(host, "gaps", ()))
    entry = guard.profile.get("entry", {})

    def search(name, phrase="", keys=None):
        seeds = keys if keys is not None else (u.lookup_keys(phrase, None, None, None, None, None, None)
                                               if phrase else set())
        if len(seeds) > 128:
            # The same complete guide is searched on every planning page.
            # Refer back to its pointers instead of retransmitting all keys.
            query = dict(key_count=len(seeds), key_digest=digest(sorted(seeds)),
                         entry_version=digest(entry), guide_read=consultation.guide_page(digest(entry), pin))
        else:
            query = dict(keys=sorted(seeds))
        searched[name] = query
        try:
            hits = sources.read(host, pin, seeds)
        except stewardship.INCOMPLETE:
            query["matches"] = None
            gaps.append("Incomplete " + name + " search. Try a narrower clue or permitted originals.")
            if phrase:
                query["narrow"] = [dict(route="clue", value=word) for word in phrase.split()]
            return
        query["matches"] = len(hits)
        for row in hits:
            rid = row["receipt"]
            if rid not in rows:
                try:
                    value = sources.original(row)
                except stewardship.INCOMPLETE:
                    gaps.append("Unreadable event " + str(row["event"]))
                    continue
                rows[rid] = dict(row=row, value=value, why={})
            item = rows[rid]
            value = item["value"]
            item["why"][name] = u.matches(row, value if "refs" in value else None, seeds)

    search("standing", keys=sources.keys(dict(route="purposes"), entry))
    search("amendments", keys=sources.keys(dict(route="amendments"), entry))
    search("purposes", PURPOSE)
    # Rotate through *all* purposes and eligible terms, keeping each lookup small.
    # An earlier account's JSON keys are not the project's design vocabulary.
    anchors = sources.roots([i["row"] for i in rows.values() if not i["value"]["passage"].startswith(HEADER)])
    choice = clues(journal)
    choices = list(batches(choice))
    expansions, used = [], set(choice)
    for i in range(0, len(anchors), 12):
        group = anchors[i:i+12]
        borrowed = set()
        for anchor in group:
            v = rows[anchor["receipt"]]["value"]
            borrowed.update(terms([v["passage"], *v.get("conditions", [])]))
        expansions.extend((phrase, i) for phrase in batches(borrowed - used))
        used.update(borrowed)
    count = max(1, len(choices), len(expansions))
    if batch:
        rows.clear()
    if batch >= count:
        gaps.append("Search batches changed. Restart from the first planning page.")
    if batch < len(choices):
        search("choice", choices[batch])
    expanded, offset = (expansions[batch] if batch < len(expansions) else ("", len(anchors)))
    if expanded:
        search("from_purposes", expanded)
    if not batch:
        search("questions", QUESTIONS)
    counts = Counter()
    for item in rows.values():
        row, v = item["row"], item["value"]
        counts[digest(sources.origin(row))] += 1
        try:
            item["lesson"] = prior(v)
        except stewardship.INCOMPLETE:
            gaps.append("Unrecognized question at event " + str(row["event"]) + ". Inspect the original.")
            item["lesson"] = None

    def rank(item):
        why = item["why"]
        return (not item["lesson"], -len(why), "from_purposes" not in why,
                "choice" not in why, item["row"]["event"])

    ordered = sorted(rows.values(), key=rank)
    items = []
    for n, item in enumerate(ordered[start:start+size], start+1):
        row, v = item["row"], item["value"]
        rid = row["receipt"]
        lesson = item["lesson"]
        card = dict(event=row["event"], receipt=rid, position=n, why=item["why"],
                    source=v["source"], revision=v["revision"], actor=row["actor"], kind=v["kind"],
                    excerpt=(v.get("proposition") or v["passage"])[:240], preview=consultation.preview(v),
                    same_origin=counts[digest(sources.origin(row))],
                    read=dict(route="open", receipts=[rid]), replies=dict(route="reverse", value=rid))
        if v["source"] or v.get("execution"):
            card["related"] = dict(route="origin", value=rid)
        if lesson:
            lesson, ids = lesson
            if ids:
                card["reported_inputs"] = dict(total=len(ids), read=dict(route="open", receipts=ids[:16]))
            card["reported_lesson"] = {k: line[:320] for k, line in lesson.items()}
            card["lesson_clipped"] = any(len(line) > 320 for line in lesson.values())
        items.append(card)
    more = dict(spec, offset=start+size) if start+size < len(rows) else None
    if not more and batch + 1 < count:
        more = dict(route="planning", limit=size, batch=batch+1)
    result = dict(items=items, total=len(rows), next=more, searched=searched, gaps=gaps,
                  batch=batch, batches=count, expanded_from=[r["event"] for r in anchors[offset:offset+12]],
                  further_anchors=max(0, len(anchors)-offset-12),
                  limits="Word leads and attributed reports only. Inspect the original, replies and review history. "
                         "Check the current use, independent alternatives and exceptions. Try another clue or all "
                         "authorized history. A missing lead cannot establish safety.")
    # A changed expansion can expose a new page even if this batch has identical hits.
    version = digest([choices, expansions])
    record = dict(total=len(rows), returned=[i["event"] for i in items], inventory=digest([sorted(rows), version]),
                  gaps=gaps, expansion=version, continuation=more)
    if not more and not gaps:
        old = retired(journal.get("trace", []), pin, spec, version, count)
        if old:
            result["retired_batches"] = record["retired_batches"] = old
    return result, record
