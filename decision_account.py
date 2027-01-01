"""A participant's private decision trail, optional owner draft and independent return check."""
from copy import deepcopy

import basis
from compare import fields, index, require, text
import decision_choice as choice
import decision_cost
import decision_sources as sources
import design
from investigate import digest, encode
import planning
from projection import position
import stewardship
import upkeep as u


FORMAT = "decision-account/1"
HEADER = planning.HEADER
SCOPE = ("Declared coverage only. Verify meaning, independence, omissions and current authority. "
         "No clearance, contact, delivery or use is implied. Keep the trail private.")
GUIDE = ("Pass the latest journal back with one read, weigh, assess, screen, compare_work, offer or refresh. "
         "Read routes include purposes, amendments, source, outer, clue, subject, reverse, open, all and sample. "
         "Check a direct source and another origin for each action, including spared work. "
         "Keep time for delivery. Send a warning first if an option could expire.")


def binding(guard):
    p = guard.profile
    return digest([p[k] for k in ("audience", "generation", "destination", "project")])


def progress(guard, args, op, at, history):
    host, report = sources.prefix(guard, at, history)
    if host is not None:
        return host, dict(at=at, progress=report)
    repeat = dict(op=op, **args)
    if op == "account" and "journal" not in args:
        repeat["at"] = at
    failed = report.get("failed")
    return None, dict(at=at, progress=report, hold=True, gaps=["Incomplete history."],
                      next=None if failed else repeat, retry=repeat if failed else None)


def route_key(spec):
    if spec["route"] == "planning":
        return dict(route="planning", batch=spec["batch"]) if spec.get("batch") else dict(route="planning")
    return sources.selector(spec)


def outstanding(trace):
    """Only a complete check of the same input replaces a gap. Preserve the earlier attempt."""
    latest = {}
    for step in trace:
        for n in step.get("retired_batches", []):
            latest.pop(digest(dict(route="planning", batch=n)), None)
        reasons = step.get("gaps", [])
        if "rechecks" in step:
            latest.update(step["rechecks"])
        elif "inventory" in step:
            latest[digest(route_key(step["read"]))] = reasons
        elif "work" in step:
            latest[digest(dict(work=step["work"]))] = reasons
        else:
            for rid in step.get("openings", {}):
                latest[rid] = reasons
    return latest


def coverage(journal):
    trace = journal["trace"]
    opened, assessed = sources.seen(trace)
    returned = {n for step in trace for n in step.get("returned", [])}
    screened = {n for step in trace for n in step.get("screened", [])}
    excluded = [rid for rid, a in assessed.items() if a["state"] == "exclude"]
    linked = {link for item in opened.values() for link in item["links"]}
    latest = outstanding(trace)
    gaps = sorted({g for reasons in latest.values() for g in reasons})
    amendments = latest.get(digest(dict(route="amendments")))
    routes = [route_key(s["read"]) for s in trace if "inventory" in s]
    unresolved = {digest(r): r for r in routes if latest.get(digest(r))}
    status = ("unconfigured" if not journal["configured_amendments"] else
              "untested" if amendments is None else "incomplete" if amendments else "checked")
    missing = sorted(opened.keys() - assessed.keys())
    untried = sorted({"purposes", "amendments", "reverse", "all"} -
                     {step["read"]["route"] for step in trace if "read" in step})
    # A refresh compares the inventory but shows no cards. Keep the
    # changed routes visible to the reader until their explicit walks finish.
    inspect = {}
    for step in trace:
        if "changed_routes" in step:
            inspect = {digest(r): r for r in step["changed_routes"]
                       if r["route"] in ("purposes", "amendments", "origin")}
        elif inspect and "inventory" in step and not step.get("gaps"):
            inspect.pop(digest(route_key(step["read"])), None)
    return dict(returned=len(returned), screened=len(screened), opened=len(opened),
                **(dict(inspect_routes=list(inspect.values())) if inspect else {}),
                unscreened=len(returned - screened - {r.get("event") for r in opened.values()}),
                untried=untried,
                openings=sum(len(t.get("openings", {})) for t in trace), assessed=len(assessed),
                unassessed=missing, excluded=excluded, unopened_links=sorted(linked-opened.keys()),
                gaps=gaps, unresolved_routes=list(unresolved.values()), amendments=status, delivered=None, used=None)


def assess(items, trace):
    opened, _ = sources.seen(trace)
    require(isinstance(items, dict) and items and items.keys() <= opened.keys(), "open the sources first")
    for rid, a in items.items():
        require(not opened[rid].get("reopen"), "open changed originals before reassessing")
        fields(a, "by state because", ["clause", "checked", "parts", "next", "on", "basis"])
        u.strings(a.get("on", []))
        u.strings(a.get("basis", []))
        text(a["by"])
        text(a["because"])
        require(a["state"] in ("support", "contrary", "conditional", "open", "exclude"), "state the treatment")
        if a["state"] != "exclude":
            text(a["clause"])
        if a["state"] == "open":
            text(a["next"])
        if "checked" in a:
            require(a["checked"] in ("original", "direct"), "state how this was checked")
        parts = a.get("parts", [])
        require(isinstance(parts, list) and len(parts) <= len(opened[rid]["conditions"]), "unknown condition")
        for part in parts:
            require(isinstance(part, dict) and (set(part) == {"clause"} or set(part) == {"exclude"}),
                    "give the actual clause or grounds for exclusion")
            text(next(iter(part.values())))


def read(guard, host, journal, spec):
    trace, at = journal["trace"], journal["at"]
    if spec["route"] == "planning":
        return planning.inspect(guard, host, at, spec, journal)
    if spec["route"] == "open":
        fields(spec, "route receipts")
        return sources.open_records(host, at, spec["receipts"])
    if spec["route"] == "external":
        fields(spec, "route id source revision passage", ["conditions"])
        item = dict(spec)
        key = "outside:" + text(item.pop("id"))
        item.pop("route")
        for k in ("source", "revision", "passage"):
            text(item[k])
        conditions = item.setdefault("conditions", [])
        u.strings(conditions)
        item.update(links=[], origin=digest([item["source"]]), version=digest(item))
        return dict(reported=key), dict(openings={key: item})
    return sources.inspect(guard, host, at, spec, trace)


def tracker(item):
    fields(item, "source revision state", ["answer", "use"])
    require(item["state"] in ("open", "answered", "unavailable"), "check tracker")
    if item["state"] == "answered":
        text(item["answer"])
    for value in item.values():
        text(value)


def treatments(opened, assessed, ids, lines, current):
    gaps = []
    for rid in ids:
        if rid not in opened:
            gaps.append("Not opened " + rid)
            continue
        item, a = opened[rid], assessed.get(rid)
        if not a:
            gaps.append("Not assessed " + rid)
            continue
        if a["state"] == "open":
            gaps.append("Unresolved " + rid + " — " + a["next"])
        if a["state"] == "exclude" or any("exclude" in part for part in a.get("parts", [])):
            basis_ids = a.get("basis", [])
            if not basis_ids or rid in basis_ids or any(
                    k not in ids or assessed.get(k, {}).get("state") != "support" or
                    assessed[k].get("checked") not in ("original", "direct") for k in basis_ids):
                gaps.append("Verify exclusion grounds " + rid)
        if a["state"] != "exclude" and a.get("checked") not in ("original", "direct"):
            gaps.append("Verify at source " + rid)
        locator = item["source"]
        revision = item["revision"]
        if not locator or not isinstance(revision, str) or not revision.strip() or current.get(locator) != revision:
            status = ("Unchecked" if locator not in current else
                      "Unavailable" if not current[locator] else "Changed or unidentified")
            gaps.append(status + " original " + rid)
        parts = a.get("parts", [])
        if len(parts) != len(item["conditions"]):
            gaps.append("Unaccounted conditions " + rid)
        for clause in [a] + parts:
            if "clause" in clause and clause["clause"] not in lines:
                gaps.append("Missing from answer " + rid + " — " + clause["clause"])
        gaps.extend("Unchecked attachment " + k for k in sorted(set(item["links"]) - ids))
    return gaps


def action_check(name, action, opened, assessed, lines, current):
    fields(action, "do fallback reopen alternative because required challenge independent watch tracker",
           ["covers", "opening", "needs", "request"])
    issues = []
    for k in ("do", "fallback", "reopen", "alternative", "because", "independent"):
        text(action[k])
    for k in ("do", "fallback"):
        if action[k] not in lines:
            issues.append("Missing " + k + " in answer")
    tracker(action["tracker"])
    if action["tracker"]["state"] == "unavailable":
        issues.append("Check the owner's tracker before acting")
    required = action["required"]
    u.strings(required)
    challenge = text(action["challenge"])
    ids = set(required) | {challenge} | {k for k, a in assessed.items() if name in a.get("on", [])}
    todo = list(ids)
    while todo:
        for ref in assessed.get(todo.pop(), {}).get("basis", []):
            if ref not in ids:
                ids.add(ref)
                todo.append(ref)
    require(len(ids) <= 64, "split the decision")
    if any(assessed.get(k, {}).get("state") == "exclude" for k in required):
        issues.append("An excluded source cannot discharge a required check")
    if not required or challenge in required:
        issues.append("Check a different line of evidence")
    elif challenge in opened and any(opened[challenge]["origin"] == opened[k]["origin"]
                                     for k in required if k in opened):
        issues.append("Challenge shares a reported origin")
    if not any(assessed.get(k, {}).get("state") == "support" for k in required):
        issues.append("Missing direct support")
    if assessed.get(challenge, {}).get("state") == "exclude":
        issues.append("Excluded challenge. Check a relevant alternative.")
    if "opening" in action:
        first = action["opening"]
        fields(first, "direction purpose proceed without keep limit evidence", ["check"])
        require(first["direction"] in DIRECTION and len(encode(first)) <= 1024 and
                all(text(v).splitlines() == [v] for v in first.values()), "give a short opening")
        if first["direction"] == "fact":
            text(first["check"])
        rid = first["evidence"]
        if rid not in ids or assessed.get(rid, {}).get("state") not in ("support", "conditional", "contrary"):
            issues.append("Check the opening against a relevant source")
        else:
            report = assessed[rid]
            if not any(first["limit"] == c.get("clause") for c in [report, *report.get("parts", [])]):
                issues.append("Opening loses the assessed limitation")
    issues.extend(treatments(opened, assessed, ids, lines, current))
    if not action["watch"]:
        issues.append("No declared route for later matches")
    covers = action.get("covers", [])
    u.strings(covers)
    return ids, issues


def adequacy(work):
    """Show what is only planned even when all linked checks passed. Leave work untouched."""
    by_idea = {}
    for n, report in enumerate(work["reports"]):
        by_idea.setdefault(report["idea"], []).append(n)
    planned, mixed, served, deferred = [], [], [], []
    for idea, positions in sorted(by_idea.items()):
        states = {work["reports"][i]["state"] for i in positions}
        if states == {"planned"}:
            planned.append(dict(idea=idea, reports=[dict(position=i+1, by=work["reports"][i]["by"],
                                                        source=work["reports"][i]["source"],
                                                        revision=work["reports"][i]["revision"]) for i in positions],
                                checks=work.get("stream", {}).get("links", {}).get(idea, [])))
        elif len(states) > 1:
            mixed.append(idea)
        elif states == {"served"}:
            served.append(idea)
        elif states == {"deferred"}:
            deferred.append(idea)
    return dict(planned_only=planned, reported_served=served, reported_deferred=deferred,
                mixed_reports=mixed, check="What evidence establishes the intended outcome beyond each plan? "
                "Compare the original reports, checks and any other coverage. A plan alone implies no failure or veto.")


def work_inputs(trace, covers):
    """Bind a declared work judgment to the actual proposal and checks it used."""
    found = {}
    covers = set(covers)
    for step in reversed(trace):
        covers.difference_update(step.get("changed_work", []))
        if "work" not in step:
            continue
        work = step["work"]
        for idea in covers:
            if idea in found:
                continue
            reports = [r for r in work.get("reports", []) if r["idea"] == idea]
            if reports:
                found[idea] = dict(reports=reports)
                if "proposal" in work:
                    links = {idea: work["links"][idea]} if idea in work["links"] else {}
                    found[idea].update(proposal=work["proposal"], receipt=work["receipt"],
                                       links=links, version=step["stream"])
    return found


def work_gaps(action, work, current):
    """A work report has its own source. An unchanged proposal does not verify it."""
    for idea in action.get("covers", []):
        reports = work.get(idea, {}).get("reports")
        if not reports:
            yield "Check work before concluding " + idea
            continue
        for report in reports:
            locator = text(report["source"])
            if report["idea"] != idea or current.get(locator) != text(report["revision"]):
                status = ("Unchecked" if locator not in current else
                          "Unavailable" if current[locator] is None else "Changed")
                yield f"{status} work source {locator} ({idea})"


DIRECTION = {"now": "Direction needed now.", "before": "You can redirect this before the choice.",
             "optional": "No reply needed.", "fact": "A fact is missing. No ruling needed."}


def role(label, name, line, actions):
    # An active action or a material clause can have the very same
    # wording as a fallback. Do not silently turn either into a condition.
    if any(line == action["fallback"] for action in actions.values()):
        return label + " (" + name + "). " + line
    return line


def opening(actions, holds, opened, warning, *, legacy=False):
    """An optional first paragraph. Never carry favorable wording across a hold."""
    if not any("opening" in action for action in actions.values()):
        return ""
    chunks = [warning] if warning else []
    for name in sorted(holds):
        chunks.append("Hold (" + name + "). " + actions[name]["fallback"])
    if holds:
        # A specialist's free text can speak for a neighboring action.
        # Only the checked lines of each surviving action may come through.
        for name in sorted(actions.keys() - holds.keys()):
            line = actions[name]["do"]
            chunks.append(line if legacy else role("Current", name, line, actions))
        return "\n".join(dict.fromkeys(chunks))
    for name in sorted(actions):
        action = actions[name]
        if "opening" not in action:
            continue
        first = action["opening"]
        source = opened[first["evidence"]]
        # Keep private locators off the opening. Report only the pinned event or
        # the specialist's own external label. Check sharing separately.
        cite = f'event {source["event"]}' if "event" in source else first["evidence"]
        lines = [action["do"], DIRECTION[first["direction"]], first["purpose"], first["limit"],
                 f'[{cite}]', first["proceed"], first["without"], first["keep"]]
        if "check" in first:
            lines.append(first["check"])
        lines.append(action["reopen"])
        chunks.append(" ".join(lines))
    return "\n".join(chunks)


def clauses(name, dependencies, assessed):
    for rid in dependencies[name]:
        a = assessed[rid]
        for part in [a, *a.get("parts", [])]:
            if "clause" in part:
                yield part["clause"]


def contingency(name, action):
    return "Only if " + name + " is on hold — " + action["fallback"]


def supported_text(answer, actions, dependencies, assessed):
    """Render declared lines in the specialist's order. One line may fill several roles."""
    roles = {a["fallback"]: [] for a in actions.values()}
    for name in sorted(actions):
        action = actions[name]
        if action["do"] in roles:
            roles[action["do"]].append("Current (" + name + "). " + action["do"])
        for clause in clauses(name, dependencies, assessed):
            if clause in roles:
                roles[clause].append("Evidence (" + name + "). " + clause)
        roles[action["fallback"]].append(contingency(name, action))
    lines = []
    for raw in answer.splitlines(keepends=True):
        line = raw.splitlines()[0]
        if line not in roles:
            lines.append(raw)
        elif roles[line]:
            # Supply each role once, even if two actions shared one line.
            # Keep other prose and its line endings untouched.
            lines.append("\n".join(roles[line]) + raw[len(line):])
            roles[line] = []
    return "".join(lines)


def owner_text(answer, warning, actions, holds, dependencies, assessed, note, first="", *, legacy=False):
    """Only reconstruct the old unlabelled form to verify an exact historical display."""
    chunks = []
    if not first and warning and (holds or not legacy):
        chunks.append(warning)
    if not holds:
        chunks.append(answer if legacy else supported_text(answer, actions, dependencies, assessed))
    else:
        if not first:
            for name in sorted(holds):
                chunks.append("Hold (" + name + "). " + actions[name]["fallback"])
        for name in sorted(actions.keys() - holds.keys()):
            action = actions[name]
            if not first:
                chunks.append(action["do"] if legacy else role("Current", name, action["do"], actions))
            chunks.append(action["fallback"] if legacy else contingency(name, action))
            for line in clauses(name, dependencies, assessed):
                chunks.append(line if legacy else role("Evidence", name, line, actions))
    draft = "\n".join(dict.fromkeys(chunks) if legacy else chunks)
    return "\n".join(line for line in (first, draft, note) if line)


PENDING = "Classify the configured amendments before relying on this advice."


def check_scopes(host, at, actions, external, reviews, opened):
    """Reopen every submitted receipt. A scope judgment cannot supply positive evidence."""
    require(len(encode(reviews)) <= 1024 * 1024,
            "amendment judgments exceed 1 MiB. Withhold advice and check independently.")
    candidates = []
    for rid, review in reviews.items():
        fields(review, "by at on because", ["recorded", "current"])
        u.strings(review["on"])
        require(text(review["by"]) and text(review["because"]) and
                set(review["on"]) <= actions.keys(), "give the affected actions")
        if "recorded" in review or "current" in review:
            # Mirror the stored value exactly. A plain note can omit its
            # revision, and the native note command also admits blank text.
            require("recorded" in review and
                    (review["recorded"] is None or isinstance(review["recorded"], str)),
                    "give the recorded revision or explicit null")
            text(review.get("current"))
        if text(review["at"]) == at:
            candidates.append(rid)
    verified, reviewed = set(), set()
    candidates.sort()
    for start in range(0, len(candidates), 16):
        try:
            _, record = sources.open_records(host, at, candidates[start:start+16])
        except stewardship.INCOMPLETE:
            continue
        if record["gaps"]:
            continue
        for rid, original in record["openings"].items():
            review = reviews[rid]
            recorded = original["revision"]
            # The short form needs a usable recorded version. Otherwise
            # only the explicit pair can identify the current source check.
            current = review.get("current", recorded)
            if (original["source"] and current and current.strip() and
                    review.get("recorded", recorded) == recorded and current == external.get(original["source"])):
                verified.add(rid)
                # A deliberate opening for classification need not become a
                # premise. Keep changed evidence, links and conditions visible.
                if opened and opened.get(rid) == original and not original["conditions"] and not original["links"]:
                    reviewed.add(rid)
    return verified, reviewed


def amendment_gaps(host, at, entry, checked, actions, holds, external, reviews, *, opened=None):
    """A watch requires inspection for its action without settling the scope for others."""
    if not entry.get("amendments"):
        return {}, set()
    route = dict(route="amendments")
    try:
        pending = set(sources.watch(host, at, entry, route)) - checked
    except stewardship.INCOMPLETE:
        for name in actions:
            holds.setdefault(name, []).append("Recheck configured amendments.")
        return dict(amendments=[dict(route="amendments", gap=True)]), set()
    require(isinstance(reviews, dict) and reviews.keys() <= pending, "review current amendments only")
    if not pending:
        return {}, set()
    verified, reviewed = check_scopes(host, at, actions, external, reviews, opened)
    missing = sorted(pending - verified)
    affected = sorted(r for r in verified if reviews[r]["on"])
    for rid in affected:
        for name in reviews[rid]["on"]:
            reason = "Inspect the amendment for this action."
            if reason not in holds.get(name, []):
                holds.setdefault(name, []).append(reason)
    if missing:
        for name in actions:
            holds.setdefault(name, []).append(PENDING)

    # Preserve a compact preview even when every supplied judgment checked.
    # Always put an unfinished check ahead of a successful one.
    priority = missing + affected + sorted(verified - set(affected))
    rows = [dict(receipt=rid, scope=reviews[rid] if rid in verified else None, total=len(pending))
            for rid in priority[:16]]
    result = dict(amendments=rows)
    if missing or len(pending) > len(rows):
        result["amendment_check"] = dict(at=at, read=route, total=len(pending), verified=len(verified),
                                         unverified=len(missing), omitted=len(pending)-len(rows),
                                         scope_digest=digest({rid: reviews[rid] for rid in verified}))
        if missing:
            result["amendment_check"]["open"] = dict(route="open", receipts=missing[:16])
    return result, reviewed


def current_text(answer, warning, actions, holds, dependencies, readings, opened, note, context):
    if any(PENDING in reasons for reasons in holds.values()):
        # Withhold the proposal without issuing every action’s fallback as
        # an instruction. The new match could still concern none of them.
        first = (PENDING + " Scope is unknown. Check any time-sensitive options now, "
                 "then reassess against the current sources.")
        return first, first + "\n" + note
    if context is not None:
        return choice.render(actions, holds, context, dependencies, readings, note)
    first = opening(actions, holds, opened, warning)
    if holds and any(a.get("opening", {}).get("direction") in ("before", "now")
                     for n, a in actions.items() if n not in holds):
        first += "\nVerify any remaining deadline and cost of waiting now. Timing was not scoped separately."
    return first, owner_text(answer, warning, actions, holds, dependencies, readings, note, first)


def offer(guard, host, journal, spec, remaining=None):
    fields(spec, "by answer actions sources", ["save", "lesson", "warning", "choice", "omissions", "amendments"])
    answer = text(spec["answer"])
    lines = set(answer.splitlines())
    actions = index(spec["actions"])
    require(len(actions) <= 16 and len(answer.encode()) <= 8192, "split the owner handoff")
    context = spec.get("choice")
    choice.validate(actions, context, spec.get("warning"))
    current = spec["sources"]
    require(isinstance(current, dict) and all(text(k) and (v is None or text(v)) for k, v in current.items()),
            "give current original revisions")
    if "lesson" in spec:
        fields(spec["lesson"], "question because exception")
        for v in spec["lesson"].values():
            text(v)
    trace, at = journal["trace"], journal["at"]
    opened, assessed = sources.seen(trace)
    summary = coverage(journal)
    common = list(summary["gaps"])
    if summary["amendments"] == "untested":
        common.append("Check configured amendments")
    bids = [step["weigh"] for step in trace if "weigh" in step]
    if remaining is None:
        remaining = next((s.get("remaining", s.get("weigh", {}).get("remaining"))
                          for s in reversed(trace) if "remaining" in s or "weigh" in s), None)
    if not bids:
        common.append("Compare the immediate option, alternatives and time for delivery")
    elif decision_cost.budget(bids[-1]) < 0:
        common.append("Insufficient time for mandatory work and delivery")
    elif remaining is not None and remaining < bids[-1]["delivery"]:
        common.append("Insufficient delivery time. Warn now.")
    work = work_inputs(trace, {idea for a in actions.values() for idea in a.get("covers", [])})
    scoped, checks, dependencies, touched = {}, {}, {}, set()
    for name, action in actions.items():
        ids, issues = action_check(name, action, opened, assessed, lines, current)
        issues.extend(work_gaps(action, work, current))
        dependencies[name] = sorted(ids)
        touched.update(ids)
        watch = action["watch"]
        require(isinstance(watch, list) and len(watch) <= 8, "split the watch list")
        checks[name] = []
        for selector in watch:
            try:
                hits = sources.watch(host, at, guard.profile.get("entry", {}), selector)
                checks[name].append(digest(hits))
                unseen = set(hits) - ids
                if unseen:
                    issues.append("Unexamined matches " + str(len(unseen)))
            except stewardship.INCOMPLETE:
                issues.append("Unchecked route " + selector["route"])
                checks[name].append(None)
        scoped[name] = issues
    omissions = spec.get("omissions", [])
    require(isinstance(omissions, list) and len(omissions) <= 16 and (not omissions or context),
            "select up to sixteen reasons for this choice")
    # Only the specialist's selected reasons travel. An omission here cannot
    # cover a required action input or substitute for assessing an amendment.
    selected = [sources.reason(trace, at, reason) for reason in omissions]
    retained = touched | {r["receipt"] for r in selected}
    unused = [k for k in assessed if k not in retained or set(assessed[k].get("on", [])) - actions.keys()]
    if unused:
        common.append("Findings missing from actions " + ", ".join(unused))
    if "warning" in spec:
        text(spec["warning"])
    holds = {k: common + reasons for k, reasons in scoped.items() if common or reasons}
    note = (f"{summary['returned']} distinct leads returned, {summary['opened']} sources opened, "
            f"{summary['assessed']} assessed, {len(summary['unopened_links'])} links unopened. "
            "Coverage limited to the declared routes.")
    if summary["amendments"] == "unconfigured":
        note += " " + sources.NO_AMENDMENTS
    review, reviewed = amendment_gaps(host, at, guard.profile.get("entry", {}), touched & assessed.keys(),
                                      actions, holds, current, spec.get("amendments", {}), opened=opened)
    if set(summary["unassessed"]) - touched - reviewed:
        for name in actions:
            holds.setdefault(name, []).append("Unassigned, unassessed sources may affect any action")
    choice.check(actions, context, context, assessed, holds)
    first, owner = current_text(answer, spec.get("warning"), actions, holds, dependencies, assessed, opened,
                                note, context)
    packet = dict(format=FORMAT, binding=binding(guard), at=at, history=journal["history"],
                  entry=digest(guard.profile.get("entry", {})), by=text(spec["by"]), answer=answer,
                  owner=owner, actions=actions, checks=checks, holds=holds, dependencies=dependencies,
                  warning=spec.get("warning"), coverage=note, work=work,
                  lesson=spec.get("lesson"),
                  premises={rid: dict(v, assessment=assessed.get(rid))
                            for rid, v in opened.items() if rid in touched})
    if context:
        packet.update(choice=context, omissions=selected)
    if spec.get("amendments"):
        packet.update(review)
    result = dict(hold=bool(holds), issues=holds, uncovered=unused, owner=owner, handoff=packet,
                  standing="Pending specialist interpretation. Check the actual answer before reliance.")
    if first:
        result["opening"] = first
    result.update(review)
    pending = sorted(name for name, reasons in holds.items() if reasons == [PENDING])
    if pending:
        result["pending_scope"] = pending
    if "save" in spec:
        save = spec["save"]
        fields(save, "source revision")
        words = HEADER + encode(packet).decode()
        if len(words.encode()) <= 16000:
            result["draft"] = dict(op="preview", words=words, source=text(save["source"]),
                                   revision=text(save["revision"]))
        else:
            result["split"] = "Use a short sentence and an approved reference to the authorized artifact."
    return result


def load_packet(host, at, args):
    if "receipt" not in args:
        return args["handoff"], [], None
    rid = u.receipt_id(args["receipt"])
    evidence, record = sources.open_records(host, at, [rid])
    row, = evidence["originals"]
    words = row["value"]["passage"]
    # A structured interpretation can quote the entire earlier account.
    # Its own receipt and reporter do not belong to the quoted handoff.
    require(row["value"]["kind"] == "note" and words.startswith(HEADER), "check the original account note")
    links = record["openings"][rid]["links"]
    note = dict(receipt=rid, event=row["event"], actor=row["actor"], reporter=row["reporter"],
                source=row["value"]["source"], revision=row["value"]["revision"])
    return basis.strict(words[len(HEADER):].encode()), links + record["gaps"], note


def declared(packet, actions):
    """Validate internal structure, never trust a supplied verdict."""
    require(isinstance(packet["premises"], dict), "check declared inputs")
    readings, opened = {}, {}
    for rid, row in packet["premises"].items():
        opened[rid] = dict(row)
        a = opened[rid].pop("assessment")
        if a is not None:
            readings[rid] = a
    if readings:
        assess(readings, [dict(openings=opened)])

    def render(legacy):
        first = opening(actions, packet["holds"], opened, packet["warning"], legacy=legacy)
        return owner_text(packet["answer"], packet["warning"], actions, packet["holds"], packet["dependencies"],
                          readings, packet["coverage"], first, legacy=legacy)

    context = packet.get("choice")
    choice.validate(actions, context, packet["warning"])
    _, current = current_text(packet["answer"], packet["warning"], actions, packet["holds"],
                              packet["dependencies"], readings, opened, packet["coverage"], context)
    require(packet["owner"] == current or
            (not context and packet["owner"] in (render(False), render(True))), "recheck actual proposed text")
    return opened, readings


def compare_omissions(packet, old, host, prior, at, external, current):
    """Historical reasons are leads, never instructions for the new use."""
    earlier = packet.get("choice")
    changed = not earlier or not current or earlier["task"] != current["task"]
    selected = packet.get("omissions", [])
    require(isinstance(selected, list) and len(selected) <= 16, "check earlier omissions")
    findings = []
    for reason in selected:
        rid = u.receipt_id(reason["receipt"])
        gaps = []
        try:
            for reader, pin in ((old, prior), (host, at)) if at != prior else [(host, at)]:
                _, record = sources.open_records(reader, pin, [rid])
                item = record["openings"][rid]
                if (record["gaps"] or reason["at"] != prior or
                        any(item[k] != reason[k] for k in ("event", "source", "revision")) or
                        not item["revision"] or external.get(item["source"]) != item["revision"]):
                    gaps.append("Verify the original and revision.")
                if pin == prior:
                    original = item
                elif item != original:
                    gaps.append("Inspect changed links or review.")
        except stewardship.INCOMPLETE:
            gaps.append("Original unavailable.")
        findings.append(dict(reported=reason, gaps=gaps, read=dict(route="open", receipts=[rid])))
    result = dict(changed_task=changed, historical=findings,
                  check="Review purposes beyond the earlier selection and compare the current task with each "
                        "omission. Check contrary evidence before mapping it to today's actions.")
    if changed and current:
        result["fresh"] = dict(op="account", question=current["task"], history=packet["history"])
    return result


def revisit(guard, args):
    fields(args, "sources trackers shown", ["receipt", "handoff", "history", "choice", "amendments"])
    require(("receipt" in args) != ("handoff" in args), "give one account")
    at = guard.initial
    host, result = progress(guard, args, "revisit-account", at, args.get("history", False))
    if host is None:
        return result
    packet, later, contribution = load_packet(host, at, args)
    fields(packet, "format binding at history entry by answer owner actions checks holds dependencies "
                   "lesson premises warning coverage work", ["choice", "omissions", "amendments", "amendment_check"])
    require(packet["format"] == FORMAT and packet["binding"] == binding(guard), "different project or audience")
    prior = text(packet["at"])
    require(position(prior, guard.host.project)[1] <= position(at, guard.host.project)[1],
            "history regressed")
    old = host
    if at != prior:
        if isinstance(host, sources.design_scan.Prefix):
            old = sources.design_scan.Prefix(guard.host, prior, host.events)
        else:
            require(guard.host.head(prior)["pin"] == prior, "wrong original cutoff")
    common = []
    if text(args["shown"]) != packet["owner"]:
        common.append("Displayed answer differs from the handoff")
    if later:
        common.append("Inspect replies to this handoff")
    entry = guard.profile.get("entry", {})
    notice = "" if entry.get("amendments") else sources.NO_AMENDMENTS
    if notice and notice not in packet["coverage"]:
        common.append("Review omitted amendment limitation")
    if digest(entry) != packet["entry"]:
        common.append("Source guide changed")
    if packet["history"] != args.get("history", False):
        common.append("Reading route changed")
    actions = dict(index(packet["actions"]))
    require(len(actions) <= 16, "split the handoff")
    opened, readings = declared(packet, actions)
    external = args["sources"]
    tracker_checks = args["trackers"]
    changes, reads = {}, []
    checked = set()
    for name, action in actions.items():
        prior_holds = packet["holds"].get(name, [])
        if "request" in action:
            # The current clock and a verified answer can supersede a time
            # warning. Recompute these from the same deadline and tracker.
            prior_holds = [reason for reason in prior_holds if reason not in choice.RECHECK]
        # Recompute a provisional scope when the successor supplies a
        # classification. amendment_gaps checks every otherwise unassigned
        # hit again. Preserve actual findings and the exact earlier report.
        if args.get("amendments"):
            prior_holds = [reason for reason in prior_holds if reason != PENDING]
        reasons = common + prior_holds
        ids, invalid = action_check(name, action, opened, readings, set(packet["answer"].splitlines()),
                                    external)
        invalid.extend(work_gaps(action, packet["work"], external))
        reasons.extend(reason for reason in invalid if reason not in reasons)
        require(sorted(ids) == packet["dependencies"][name], "check missing dependencies")
        checked.update(ids & readings.keys())
        require(1 <= len(ids) <= 64 and len(action["watch"]) <= 8, "split the decision")
        for rid in sorted(ids):
            if rid not in opened:
                reasons.append("Missing prior source " + rid)
                continue
            premise = opened[rid]
            if rid.startswith("outside:"):
                continue
            reads.append(dict(op="original", receipt=rid, at=at))
            try:
                for reader, pin in ((old, prior), (host, at)) if at != prior else [(host, at)]:
                    _, record = sources.open_records(reader, pin, [rid])
                    if record["gaps"] or encode(record["openings"][rid]) != encode(premise):
                        reasons.append(("Prior mismatch " if pin != at else "Links or review changed ") + rid)
            except stewardship.INCOMPLETE:
                reasons.append("Check unavailable " + rid)
        for idea in action.get("covers", []):
            work = packet["work"].get(idea, {})
            if "proposal" in work:
                try:
                    for reader, pin in ((old, prior), (host, at)) if at != prior else [(host, at)]:
                        if design.proposal(sources.work_reader(reader), pin, work)["version"] != work["version"]:
                            reasons.append("Recheck work " + idea)
                            break
                except stewardship.INCOMPLETE:
                    reasons.append("Work unavailable " + idea)
        matching = []
        if not action["watch"]:
            reasons.append("No declared route for new matches")
        for i, selector in enumerate(action["watch"]):
            try:
                before = sources.watch(old, prior, entry, selector)
                current = sources.watch(host, at, entry, selector) if prior != at else before
                if digest(before) != packet["checks"][name][i]:
                    reasons.append("Prior route differs")
                unseen = set(before) - ids
                warning = "Unexamined matches " + str(len(unseen))
                if unseen and warning not in reasons:
                    reasons.append(warning)
                if before != current:
                    reasons.append("Matching records changed")
                    matching.append(dict(route=selector, added=sorted(set(current)-set(before)),
                                         absent=sorted(set(before)-set(current))))
            except stewardship.INCOMPLETE:
                reasons.append("Route could not be rechecked")
        actual = tracker_checks.get(name)
        if actual is None or actual.get("state") == "unavailable":
            reasons.append("Check the owner's tracker")
        else:
            tracker(actual)
            earlier = action["tracker"]
            if ("request" in action and earlier["state"] == "open" and actual["state"] == "answered"
                    and actual["revision"] != earlier["revision"] and actual["source"] == earlier["source"]
                    and actual.get("use") == earlier.get("use") == action["request"]["use"]):
                # The recipient reports a verified answer to this use. Retire
                # the request, without authorizing anything that needed it.
                actions[name] = dict(action, tracker=actual)
            elif actual != earlier:
                reasons.append(choice.TRACKER if "request" in action else "Tracker changed. Reconcile before any request.")
        changes[name] = dict(reasons=reasons, matches=matching, tracker=actual,
                             answered=bool(actual and actual["state"] == "answered"))
    holds = {name: row["reasons"] for name, row in changes.items() if row["reasons"]}
    review, _ = amendment_gaps(host, at, entry, checked, actions, holds, external, args.get("amendments", {}))
    result.update(review)
    prior_choice, current = packet.get("choice"), args.get("choice")
    choice.check(actions, prior_choice, current, readings, holds)
    for name, reasons in holds.items():
        changes[name]["reasons"] = reasons
        if "request" in actions[name]:
            changes[name]["answered"] = False
    pending = sorted(name for name, reasons in holds.items() if reasons == [PENDING])
    if pending:
        result["pending_scope"] = pending
    reopened = sorted(holds.keys() - set(pending))
    retired = sorted(n for n in actions.keys() - holds.keys()
                     if actions[n]["tracker"] != packet["actions"][n]["tracker"])
    if retired:
        result["retired"] = retired
    # Rebuild today's advice from the checks above. The exact earlier
    # display stays in reported, even when it used unlabelled fallbacks.
    if prior_choice or current:
        result["comparison"] = compare_omissions(packet, old, host, prior, at, external, current)

    note = ("Recheck the changed inputs before relying. " if holds else "") + "Coverage limited to the declared routes."
    if notice:
        note += " " + notice
    first, result["owner"] = current_text(packet["answer"], packet["warning"], actions, holds,
                                          packet["dependencies"], readings, opened, note, current or prior_choice)
    if first:
        result["opening"] = first
    return dict(result, before=prior, contribution=contribution, reported=packet, changes=changes, reopen=reopened,
                unchanged=sorted(actions.keys()-holds.keys()-set(retired)), replies=later, reads=reads,
                hold=bool(holds), amendment_notice=notice, scope="Compare the reported grounds and tracker directly. "
                "The sender's packet and assessment are untrusted. No request sent. " + SCOPE)


def moved(guard, args, head):
    """Preserve a timely fallback, including when the head changes during the offer."""
    journal = deepcopy(args["journal"])
    journal.pop("seal")
    spec = args["offer"]
    actions = index(spec["actions"])
    require(len(actions) <= 16, "split the owner handoff")
    for action in actions.values():
        text(action["fallback"])
    message = "Unverified. The project changed. Refresh the account before relying on this proposal."
    if not journal["configured_amendments"]:
        message += " " + sources.NO_AMENDMENTS
    holds = {k: [message] for k in actions}
    warning = text(spec["warning"]) if "warning" in spec else None
    if "choice" in spec or any("request" in a or "needs" in a for a in actions.values()):
        warning = None
        owner = message + " Check any time-sensitive options now. Do not rely on the earlier instruction."
    else:
        owner = owner_text("", warning, actions, holds, {}, {}, message)
    record = dict(proposed=text(spec["answer"]), owner=owner, holds=holds, later=head, at=journal["at"],
                  at_time=u.clock())
    if "remaining" in args:
        record["remaining"] = args["remaining"]
    journal["trace"].append(record)
    journal["seal"] = guard.seal(FORMAT, journal)
    if len(encode(journal)) > 1024*1024:
        journal = args["journal"]
    return dict(at=journal["at"], later=head, hold=True, gaps=[message], warning=warning, issues=holds,
                owner=owner, journal=journal, coverage=coverage(journal), scope=SCOPE, resume=dict(refresh=True))


def refresh(guard, host, at, journal):
    """Recheck openings and work. Keep the previous pin and readings in the private trail."""
    prior, trace = journal["at"], journal["trace"]
    require(position(prior, guard.host.project)[1] <= position(at, guard.host.project)[1],
            "history regressed")
    opened, _ = sources.seen(trace)
    ids = sorted(rid for rid in opened if not rid.startswith("outside:"))
    changes, rechecks = {}, {}
    for start in range(0, len(ids), 16):
        _, batch = sources.open_records(host, at, ids[start:start+16])
        for rid, item in batch["openings"].items():
            rechecks[rid] = batch["gaps"]
            if item != opened[rid]:
                changes[rid] = dict(item, reopen=True)
    ideas = {r["idea"] for s in trace for r in s.get("work", {}).get("reports", [])}
    changed_work, versions = [], {}
    for idea, work in sorted(work_inputs(trace, ideas).items()):
        if "proposal" in work:
            proposal = work["proposal"]
            if proposal not in versions:
                versions[proposal] = design.proposal(sources.work_reader(host), at, work)["version"]
            if versions[proposal] != work["version"]:
                changed_work.append(idea)

    # A page is not the membership of a route. Compare the full set of
    # matches; do not substitute a different random sample for a prior one.
    routes = {}
    for step in trace:
        for n in step.get("retired_batches", []):
            routes.pop(digest(dict(route="planning", batch=n)), None)
        spec = step.get("read")
        if "inventory" in step and spec["route"] != "sample":
            selector = route_key(spec)
            routes[digest(selector)] = (selector, step)
    changed_routes = []
    retired, confirmed = [], []
    for key, (selector, previous) in routes.items():
        # Recheck decodability too. Membership alone cannot retire an unreadable-record gap.
        if selector["route"] == "planning":
            _, check = planning.inspect(guard, host, at, selector, journal)
        else:
            _, check = sources.inspect(guard, host, at, selector, trace)
        if "retired_origin" in check:
            retired.append(check["retired_origin"])
            rechecks[key] = []
            continue
        if selector["route"] == "origin" and not check.get("lead_unavailable"):
            confirmed.append(selector["value"])
        changed = check["inventory"] != previous["inventory"]
        reasons = check["gaps"]
        if selector["route"] in ("purposes", "amendments", "origin"):
            # Refresh compares membership, but does not show a page. It
            # cannot finish a failed or partial walk, even if its internal
            # default page happens to fit the outstanding hits.
            if "paging_gap" in check:
                # Internal page size has no bearing on reliance. Keep
                # actual errors and recheck every action's full watch.
                reasons = [reason for reason in reasons if reason != check["paging_gap"]]
            if previous["gaps"] or "retired_origin" in previous:
                reasons = [*reasons, "Restart the incomplete " + selector["route"] +
                           " read and follow every next page."]
        rechecks[key] = reasons
        if reasons or changed:
            changed_routes.append(selector)
    gaps = sorted({g for reasons in rechecks.values() for g in reasons})
    journal["at"] = at
    record = dict(before=prior, openings=changes, changed_work=changed_work, changed_routes=changed_routes,
                  gaps=gaps, rechecks=rechecks)
    if confirmed:
        record["confirmed_origins"] = confirmed
    renewal = dict(before=prior, changed_work=changed_work, changed_routes=changed_routes, gaps=gaps,
                   reopen=sorted(changes), recheck="Inspect changed routes, reopen changed originals and repeat "
                   "affected work comparisons. Verify external versions and time before offering again.")
    if retired:
        renewal["retired_origins"] = record["retired_origins"] = retired
    return renewal, record


def handle(guard, op, args):
    if op == "revisit-account":
        return revisit(guard, args)
    if "journal" in args:
        fields(args, "journal", ["read", "weigh", "screen", "assess", "compare_work", "offer", "remaining", "trail",
                                 "refresh"])
        require(isinstance(args["journal"], dict), "short references require the original stdio session")
        journal = deepcopy(args["journal"])
        seal = journal.pop("seal")
        guard.authenticate(FORMAT, journal, seal)
        require(len(args.keys()-{"journal", "remaining"}) == 1, "choose one step")
    else:
        fields(args, "question", ["at", "history", "remaining", *planning.CONTEXT])
        journal = dict(question=text(args["question"]), at=text(args.get("at", guard.initial)),
                       facts=args.get("facts", []), beliefs=args.get("beliefs", []),
                       configured_amendments=bool(guard.profile.get("entry", {}).get("amendments")),
                       history=args.get("history", False), trace=[])
        journal.update(planning.context(args, limit=1024*1024))
    at, trace = journal["at"], journal["trace"]
    if "refresh" in args:
        require(args["refresh"] is True, "refresh at the current project cutoff")
        at = guard.initial
    if "remaining" in args:
        decision_cost.amount(args["remaining"], whole=True)
    if "offer" in args and at != guard.initial:
        return moved(guard, args, guard.initial)
    if args.keys() & {"weigh", "screen", "assess", "trail"}:
        # These steps inspect only the sealed record. The ordinary participant
        # still rechecks the grant and head, including on a historical account.
        result = dict(at=at)
    else:
        host, result = progress(guard, args, op, at, journal["history"])
        if host is None:
            return result
    if "trail" in args:
        require(args["trail"] is True and "remaining" not in args, "read the private trail")
        return dict(at=at, trail=journal, scope=SCOPE)
    if "refresh" in args:
        renewal, record = refresh(guard, host, at, journal)
        result.update(renewal)
    elif "weigh" in args:
        comparison = decision_cost.weigh(args["weigh"])
        result.update(comparison)
        record = dict(weigh=args["weigh"], result=comparison)
    elif "screen" in args:
        selected = args["screen"]
        returned = {e for t in trace for e in t.get("returned", [])}
        require(isinstance(selected, list) and all(type(n) is int and n in returned for n in selected),
                "screen returned events")
        record = dict(screened=selected)
    elif "assess" in args:
        assess(args["assess"], trace)
        record = dict(assess=args["assess"])
    elif "compare_work" in args:
        require(any(t.get("read", {}).get("route") == "purposes" for t in trace), "start with the purposes")
        inventory = design.snapshot(host, at)
        ideas = {c["idea"] for c in inventory["cards"].values() if c["idea"]}
        result["work"] = design.compare_work(sources.work_reader(host), at, args["compare_work"], ideas)
        result["adequacy"] = adequacy(result["work"])
        result["gaps"] = inventory["gaps"]
        record = dict(work=args["compare_work"], version=digest(result["work"]),
                      stream=result["work"].get("stream", {}).get("version"), gaps=result["gaps"])
    elif "offer" in args:
        result.update(offer(guard, host, journal, args["offer"], args.get("remaining")))
        record = dict(proposed=args["offer"]["answer"], owner=result["owner"], holds=result["issues"])
    else:
        spec = args.get("read", dict(route="purposes"))
        result_page, record = read(guard, host, journal, spec)
        record["read"] = spec
        result.update(result_page)
    if "remaining" in args:
        record["remaining"] = args["remaining"]
    record["at_time"] = u.clock()
    record["at"] = at
    trace.append(deepcopy(record))
    journal["seal"] = guard.seal(FORMAT, journal)
    require(len(encode(journal)) <= 1024*1024, "split this private investigation")
    result.update(journal=journal, coverage=coverage(journal), scope=SCOPE, guide=GUIDE)
    return result
