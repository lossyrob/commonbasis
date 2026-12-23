"""Read the complete Simplex event interval since a saved full view."""


_PAGE_SIZE = "500"


def recover(read, before, budget=3):
    """Return interval events, affected claims, and the pending queue at a fresh pin."""
    if type(budget) is not int or budget < 0:
        raise ValueError("expected a nonnegative inspection budget")
    start = _view_position(before)
    after = read("view", "--limit", "1")
    finish = _view_position(after)
    project = before["project"]
    if after["project"] != project or finish < start or after["revision"] < before["revision"]:
        raise ValueError("fresh view is not a continuation of the saved project")
    pin = after["pin"]

    # A quiet interval can still have work relying on an older design.
    archive = {}
    events = _publications(read, before, after, archive)
    if start + len(events) < finish:
        for receipt in _arrivals(read, project, start, finish):
            events.append({"kind": "arrival", "record": receipt})

    events.sort(key=lambda entry: entry["record"]["event"])
    if len(events) != finish - start or any(
        entry["record"]["event"] != event
        for event, entry in enumerate(events, start + 1)
    ):
        raise ValueError("event interval has missing or duplicate records")

    affected_claims = {}
    for claim, current in after["claims"].items():
        prior = before["claims"].get(claim)
        if (
            prior is None
            or prior["last_reviewed"] != current["last_reviewed"]
            or prior["challenges"] != current["challenges"]
        ):
            affected_claims[claim] = {"before": prior, "after": current}

    pending = list(_pending(read, project, pin, finish))
    return {
        "project": project,
        "from_pin": before["pin"],
        "pin": pin,
        "events": events,
        "affected_claims": affected_claims,
        "pending": pending,
        "focus": focus(after, affected_claims, pending, budget, archive),
    }


def _view_position(view):
    through = view["through"]
    revision = view["revision"]
    if (
        not 0 <= revision <= through
        or view["pin"] != f"at:{view['project']}:{revision}:{through}"
    ):
        raise ValueError("expected a full view and its matching pin")
    return through


def _pages(read, command, *args):
    cursor = None
    seen = set()
    while True:
        params = args if cursor is None else ("--cursor", cursor)
        page = read(command, *params, "--limit", _PAGE_SIZE)
        yield page
        cursor = page["next_cursor"]
        if cursor is None:
            return
        if cursor in seen:
            raise ValueError(f"{command} cursor repeated")
        seen.add(cursor)


def _arrivals(read, project, start, finish):
    previous = start
    through = None
    for page in _pages(read, "inbox", "--after", str(start)):
        if through is None:
            through = page["through"]
        if page["project"] != project or page["through"] != through or through < finish:
            raise ValueError("inbox cutoff changed or does not cover the interval")
        for receipt in page["receipts"]:
            event = receipt["event"]
            if receipt["project"] != project or not previous < event <= through:
                raise ValueError("inbox is out of order or belongs to a different project")
            if event > finish:
                return
            yield receipt
            if event == finish:
                return
            previous = event


def _pending(read, project, pin, finish):
    previous = 0
    for page in _pages(read, "reports", "--pending", "--at", pin):
        if page["project"] != project or page["through"] != finish or page["pin"] != pin:
            raise ValueError("pending reports do not match the fresh view")
        for report in page["reports"]:
            arrival = report["arrival"]
            event = arrival["event"]
            if arrival["project"] != project or not previous < event <= finish:
                raise ValueError("pending reports are out of order or outside the view")
            previous = event
            yield report


def _publications(read, before, after, archive):
    claims = after["claims"]
    older = any(
        link["revision"] != claims[link["target"]]["last_reviewed"]
        for row in claims.values()
        for link in row["change"]["claim"].get("links", [])
        if link["kind"] == "depends_on"
    )
    if before["revision"] == after["revision"] and not older:
        return []
    project = after["project"]
    start, finish = before["through"], after["through"]
    history = read("history", "--at", after["pin"])
    if history["project"] != project:
        raise ValueError("history belongs to a different project")

    events = []
    revision = 0
    previous = 0
    at_start = 0
    for publication in history["revisions"]:
        event = publication["event"]
        revision += 1
        if not previous < event <= finish or revision != publication["revision"]:
            raise ValueError("history is incomplete or out of order")
        previous = event
        archive[revision] = publication["change"]["claim"]
        if event <= start:
            at_start = revision
        else:
            events.append({"kind": "publication", "record": publication})

    if at_start != before["revision"] or revision != after["revision"]:
        raise ValueError("history does not match the saved and fresh views")
    return events


def _dependencies(claims, archive):
    """Walk from today's work through the exact versions it uses."""
    paths = {}
    outdated = set()
    for row in claims.values():
        claim = row["change"]["claim"]
        if claim.get("kind") not in ("work", "decision"):
            continue
        queue = [(claim, row["last_reviewed"], [])]
        seen = {row["last_reviewed"]}
        for source, revision, path in queue:
            for link in source.get("links", []):
                if link["kind"] != "depends_on":
                    continue
                key, used = link["target"], link["revision"]
                if used in seen:
                    continue
                seen.add(used)
                current = claims[key]["last_reviewed"]
                target = claims[key]["change"]["claim"]
                if used != current:
                    outdated.add(key)
                    target = archive.get(used)
                    if not target or target["id"] != key:
                        raise ValueError("missing cited version of " + key)
                route = [{"from": source["id"], "from_revision": revision,
                          "to": key, "used": used, "current": current}] + path
                # A plan can depend on a proof of its own earlier version.
                # Only the same revision is a repeat.
                paths.setdefault(key, []).append(route)
                queue.append((target, used, route))
    return paths, outdated


def questions(claims, changed, pending, archive):
    """One inspection group per premise. Follow explicit dependencies only."""
    routes, outdated = _dependencies(claims, archive)
    tasks = []
    for key, row in claims.items():
        ids = [r["receipt"] for r in row["challenges"]]
        if not ids and key not in changed and key not in outdated:
            continue
        paths = routes.get(key, [])
        # Without an open challenge, prioritize only consumers still behind.
        # Keep the publications themselves visible in the interval and below.
        if not ids:
            paths = [path for path in paths if path[0]["used"] != path[0]["current"]]
        tasks.append({"claim_id": key, "challenges": ids, "paths": paths})
    tasks.sort(key=lambda t: (not t["challenges"], not t["paths"], t["claim_id"]))
    grouped = {receipt for item in tasks for receipt in item["challenges"]}
    remaining = [{"receipt": r["arrival"]["receipt"]} for r in pending
                 if r["arrival"]["receipt"] not in grouped]
    return ([t for t in tasks if t["challenges"] or t["paths"]] + remaining
            + [t for t in tasks if not t["challenges"] and not t["paths"]])


def focus(view, changed, pending, budget, archive=None):
    """Keep cited earlier statements separate from today's account."""
    archive = archive or {}
    choices = questions(view["claims"], changed, pending, archive)
    selected = choices[:budget]
    ids, prior = set(), set()
    for item in selected:
        if "claim_id" in item:
            ids.add(item["claim_id"])
            for path in item["paths"]:
                ids.update(edge["from"] for edge in path)
                prior.update(edge["used"] for edge in path if edge["used"] != edge["current"])
    return {"pin": view["pin"], "inspect": selected, "remaining": len(choices) - len(selected),
            "statements": [view["claims"][k]["change"]["claim"] for k in sorted(ids)],
            "earlier": [{"revision": r, "claim": archive[r]} for r in sorted(prior)]}
