"""Research reader for paged history and pinned inbox. See README.md for assumptions."""
from attention import recovery as base


def _check_page(page, after, key, lower):
    if (any(page[k] != after[k] for k in ("project", "pin", "through"))
            or page[key] != lower
            or key == "after_revision" and page["revision"] != after["revision"]):
        raise ValueError("page does not match the requested pin or lower bound")


def _publication(row, after, revision, low, high):
    change = row["change"]
    if (row["revision"] != revision or not low < row["event"] <= high
            or change["project"] != after["project"] or change["base"] != revision - 1):
        raise ValueError("missing, misplaced or foreign publication")
    return change["claim"]


def _interval(read, before, after, archive):
    start, finish = before["through"], after["through"]
    revision, previous = before["revision"], start
    latest = {key: (row["last_reviewed"], row["change"]) for key, row in before["claims"].items()}
    events = []
    if revision < after["revision"]:
        for page in base._pages(read, "history", "--after-revision", str(revision), "--at", after["pin"]):
            _check_page(page, after, "after_revision", revision)
            for row in page["revisions"]:
                revision += 1
                claim = _publication(row, after, revision, previous, finish)
                latest[claim["id"]] = revision, row["change"]
                archive[revision] = claim
                previous = row["event"]
                events.append({"kind": "publication", "record": row})
            if (not page["revisions"] or revision > after["revision"]
                    or (page["next_cursor"] is None) != (revision == after["revision"])):
                raise ValueError("incomplete or overlapping history")
    if latest != {k: (r["last_reviewed"], r["change"]) for k, r in after["claims"].items()}:
        raise ValueError("publications do not explain the fresh claims")

    if len(events) < finish - start:
        previous = start
        for page in base._pages(read, "inbox", "--after", str(start), "--at", after["pin"]):
            _check_page(page, after, "after", previous)
            for row in page["receipts"]:
                if row["project"] != after["project"] or not previous < row["event"] <= finish:
                    raise ValueError("unexpected receipt")
                previous = row["event"]
                events.append({"kind": "arrival", "record": row})
            if not page["receipts"] and page["next_cursor"] is not None:
                raise ValueError("inbox cursor made no progress")

    events.sort(key=lambda entry: entry["record"]["event"])
    if len(events) != finish - start or any(
        entry["record"]["event"] != event for event, entry in enumerate(events, start + 1)
    ):
        raise ValueError("event interval has missing or duplicate records")
    return events


def _complete_archive(read, before, after, archive):
    # Seed from today's work and decisions. Follow the exact versions they use.
    todo = []
    for key, row in after["claims"].items():
        revision, claim = row["last_reviewed"], row["change"]["claim"]
        if (not 0 < revision <= after["revision"] or key != claim["id"]
                or row["change"]["project"] != after["project"] or row["change"]["base"] != revision - 1
                or revision in archive and claim != archive[revision]):
            raise ValueError("inconsistent current claim")
        archive[revision] = claim
        if claim.get("kind") in ("work", "decision"):
            todo.append(revision)
    seen = set()
    prior_events = {}
    while todo:
        source = todo.pop()
        if source in seen:
            continue
        seen.add(source)
        for link in archive[source].get("links", []):
            if link["kind"] != "depends_on":
                continue
            key, used = link["target"], link["revision"]
            current = after["claims"].get(key)
            if (not current or type(used) is not int or not 0 < used < source
                    or used > current["last_reviewed"]):
                raise ValueError("invalid dependency on " + key)
            if used not in archive:
                if used > before["revision"]:
                    raise ValueError("missing interval publication")
                page = read("history", "--after-revision", str(used - 1), "--limit", "1",
                            "--at", after["pin"])
                _check_page(page, after, "after_revision", used - 1)
                if len(page["revisions"]) != 1:
                    raise ValueError("missing cited version of " + key)
                row = page["revisions"][0]
                saved = before["claims"].get(key)
                if (not saved or saved["last_reviewed"] < used
                        or saved["last_reviewed"] == used and saved["change"] != row["change"]):
                    raise ValueError("citation conflicts with saved view")
                prior_events[used] = row["event"]
                archive[used] = _publication(row, after, used, 0, before["through"])
            if archive[used]["id"] != key:
                raise ValueError("wrong cited version of " + key)
            todo.append(used)
    # Even sparse lookups must leave room for intervening publications.
    gap = 0
    for rev, event in sorted(prior_events.items()):
        if not gap <= event - rev <= before["through"] - before["revision"]:
            raise ValueError("inconsistent prior event positions")
        gap = event - rev


def recover(read, before, budget=3):
    """Read a pinned return without advancing the caller's assessment."""
    if type(budget) is not int or budget < 0:
        raise ValueError("expected a nonnegative inspection budget")
    start = base._view_position(before)
    after = read("view", "--limit", "1")
    finish = base._view_position(after)
    if (after["project"] != before["project"] or finish < start
            or after["revision"] < before["revision"]):
        raise ValueError("fresh view is not a continuation of the saved project")
    archive = {}
    events = _interval(read, before, after, archive)
    _complete_archive(read, before, after, archive)
    changed = {}
    for key, row in after["claims"].items():
        prior = before["claims"].get(key)
        if not prior or any(prior[k] != row[k] for k in ("last_reviewed", "challenges")):
            changed[key] = {"before": prior, "after": row}
    pending = list(base._pending(read, after["project"], after["pin"], finish))
    return {"project": after["project"], "from_pin": before["pin"], "pin": after["pin"],
            "events": events, "affected_claims": changed, "pending": pending,
            "focus": base.focus(after, changed, pending, budget, archive)}
