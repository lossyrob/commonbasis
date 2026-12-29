"""Find questions worth maintaining in an authorized, pinned CommonBasis project."""

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid
from typing import NamedTuple


# Bound single-report round trips, not the number of new standalone notes.
MAX_REFRESH = 8


class Previous(NamedTuple):
    pin: str
    build: str
    history: list
    reports: list


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Reader:
    def __init__(self, args):
        self.args = args
        self.calls = []

    def read(self, command, *args):
        a = self.args
        guard = [] if command == "version" else [
            "--backend", a.backend, "--project", a.project, "--expect-destination", a.expect_destination]
        if guard and getattr(a, "unattended_keychain", False):
            guard.append("--unattended-keychain")
        start = time.perf_counter()
        result = subprocess.run(
            [a.client, *guard, command, *args],
            env=dict(os.environ, COMMONBASIS_ACTIVITY="off"),
            timeout=60, capture_output=True)
        self.calls.append(dict(command=command, bytes=len(result.stdout),
                               ms=round((time.perf_counter() - start) * 1000, 2)))
        require(not result.returncode and not result.stderr,
                f"{command} failed or warned; check the trusted client, destination and cutoffs")
        page = json.loads(result.stdout)
        require(page["format"] == 1, "unexpected response format")
        if command == "workstream":
            # Unlike reports, workstream identifies the project in its full pin.
            require(a.at.startswith(f"at:{a.project}:") and page["pin"] == a.at
                    and page.get("project", a.project) == a.project
                    and page["selector"] == {"event": a.proposal}
                    and type(page["selector"]["event"]) is int,
                    "workstream pin or proposal selector changed")
        elif command != "version":
            require(page.get("project") == a.project, "unexpected project")
        return page

    def pages(self, command, field):
        position = ["--at", self.args.at]
        cursors = set()
        while True:
            page = self.read(command, "--limit", "500", *position)
            require(page["pin"] == self.args.at, f"{command} pin changed")
            yield from page[field]
            cursor = page["next_cursor"]
            if cursor is None:
                return
            require(cursor and cursor not in cursors, f"invalid {command} continuation")
            cursors.add(cursor)
            position = ["--cursor", cursor]

    def activity(self):
        end = self.args.activity_through
        if end is None:
            return {"coverage": "not requested"}, []
        require(end >= 0, "negative activity cutoff")
        status = self.read("activity", "status")
        require(not status["client_capture"], "client did not disable capture")
        if not status["tables_visible"]:
            return {"coverage": "unavailable"}, []
        after = 0
        cleared = None
        attempts = []
        while True:
            page = self.read("activity", "--after", str(after), "--through", str(end),
                             "--limit", "500")
            if cleared is None:
                cleared = page["cleared_through"]
            require(page["through"] == end and page["cleared_through"] == cleared
                    and page["after"] == after, "activity range changed")
            for attempt in page["attempts"]:
                require(max(after, cleared) < attempt["seq"] <= end, "unordered activity page")
                attempts.append(attempt)
                after = attempt["seq"]
            following = page["next_after"]
            if following is None:
                return dict(coverage="recorded attempts only", through=end,
                            cleared_through=cleared, attempts=len(attempts)), attempts
            require(page["attempts"] and following == after < end, "invalid activity continuation")

    def changes(self, since):
        """Read the last saved event again as well as the entire suffix."""
        position_args = ["--after", since, "--at", self.args.at]
        after = int(since.rsplit(":", 1)[1])
        while True:
            page = self.read("changes", "--limit", "500", *position_args)
            require(page["pin"] == self.args.at and page["after"] == after,
                    "changes pin or offset changed")
            for row in page["events"]:
                after += 1
                require(row["event"] == after, "incomplete change range")
                yield row
            require(page["read_through"] == after, "incorrect change boundary")
            if page["next_cursor"] is None:
                require(after == page["through"], "missing changes continuation")
                return
            require(page["events"] and after < page["through"], "invalid changes continuation")
            position_args = ["--cursor", page["next_cursor"]]


def update_project(reader, state):
    """Only newly evaluated inputs and their descendants can change old reports."""
    args = reader.args
    history, reports = state.history, state.reports
    end = position(state.pin, args.project, history)
    require(end == len(history) + len(reports), "incomplete saved project")
    require(end <= int(args.at.rsplit(":", 1)[1]), "project rewind")
    at_publication = bool(history and history[-1]["event"] == end)
    previous = f"at:{args.project}:{len(history) - int(at_publication)}:{max(0, end - 1)}"
    changes = reader.changes(previous)
    if end:
        overlap = next(changes, None)
        expected = (dict(history[-1], kind="publication") if at_publication
                    else dict(reports[-1]["arrival"], kind="receipt"))
        require(overlap == expected, "project boundary changed")

    history, reports = history.copy(), reports.copy()
    affected = set()
    for row in changes:
        kind = row.pop("kind")
        if kind == "publication":
            history.append(row)
            affected.update(i["receipt"] for i in row["change"]["inputs"])
        else:
            require(kind == "receipt", "unknown project event")
            # Earlier publications cannot select a future receipt. A new
            # root is not a challenge, and any later selection in this
            # interval adds it to affected before we expose the result.
            if "relation" in row["finding"] and row["finding"]["relation"] is None:
                reports.append(dict(arrival=row, coverage="none", evaluations=[], open_challenges=[]))
            else:
                reports.append({"arrival": row})
                affected.add(row["receipt"])
        require(len(affected) <= MAX_REFRESH, "broad report refresh")
    if not affected:
        return history, reports

    # Replies follow their parent in event order. Let the native reader
    # resolve excerpt overlap, older selections and open challenges.
    for report in reports:
        row = report["arrival"]
        parent = row["finding"].get("relation") or {}
        if any(rid in affected for rid in parent.values()):
            affected.add(row["receipt"])
    require(len(affected) <= MAX_REFRESH, "broad report refresh")
    for i, report in enumerate(reports):
        row = report["arrival"]
        rid = row["receipt"]
        if rid in affected:
            page = reader.read("reports", rid, "--at", args.at)
            require(page["pin"] == args.at and len(page["reports"]) == 1,
                    "missing refreshed report")
            fresh = page["reports"][0]
            require(fresh["arrival"] == row, "refreshed receipt changed")
            reports[i] = fresh
            affected.remove(rid)
    require(not affected, "missing selected receipt")
    return history, reports


def suggestion(finding, earlier):
    # A relevance locator only connects to an earlier receipt in this project.
    prefix = "commonbasis:relevance:v1:"
    source = finding.get("source") or ""
    if finding.get("relation") or finding.get("source_revision") is not None or not source.startswith(prefix):
        return None
    original, _, tail = source[len(prefix):].partition(":")
    kind, _, value = tail.partition(":")
    if kind not in ("topic", "source") or not value.strip():
        return None
    try:
        original = str(uuid.UUID(original))
    except ValueError:
        return None
    if original in earlier:
        return original, kind, value
    return None


def selector(attempt):
    request = attempt["request"]
    op = attempt["operation"]
    if op in ("context", "find", "discover", "revisit", "impact"):
        fields = request.get("selector", {})
    elif op == "workstream":
        fields = request
    elif op in ("trace", "plan"):
        fields = {"claim": request["id"]}
    else:
        return None
    # Keep a compound query together: a full page need not match every selector.
    return tuple((k, fields[k]) for k in ("source", "topic", "text", "receipt", "event", "claim",
                                        "changed_targets")
                 if fields.get(k) is not None)


def effort(attempts):
    # Group the work, not the people. A label can be reused, omitted or changed.
    trail = []
    for a in attempts:
        row = {key: a[key] for key in ("seq", "id", "session", "operation_id",
                                       "operation", "pin", "status")}
        result = a["result"] or {}
        row.update({key: result[key] for key in ("count", "total", "more", "miss", "unmatched",
                                                 "after", "claims", "receipts", "checks_only", "all_items")
                    if key in result})
        if a["operation"] == "impact":
            # A failed continuation has a request but no resolved pin or page.
            row["requested"] = {k: a["request"][k] for k in ("at", "after", "limit", "checks")
                                if k in a["request"]}
        trail.append(row)
    return dict(attempts=len(attempts),
                misses=sum(r.get("miss") is True for r in trail),
                unmatched_attempts=sum(bool(r.get("unmatched")) for r in trail),
                failures=sum(a["status"] != "ok" for a in attempts),
                known_bytes=sum(a["bytes"] or 0 for a in attempts),
                missing_bytes=sum(a["bytes"] is None for a in attempts),
                client_ms=sum(a["elapsed_ms"] for a in attempts), trail=trail)


def position(pin, project, history):
    kind, identity, revision, event = pin.split(":")
    require(kind == "at" and identity == project and 0 <= int(revision) <= len(history)
            and int(revision) == sum(row["event"] <= int(event) for row in history),
            "expected a consistent full project pin")
    return int(event)


def index_reports(reports):
    challenges = defaultdict(list)
    receipts = {}
    connections = defaultdict(list)
    withdrawn = set()
    for report in reports:
        row = report["arrival"]
        rid, finding = row["receipt"], row["finding"]
        require(rid not in receipts, "duplicate receipt")
        route = suggestion(finding, receipts)
        if route:
            original, kind, value = route
            connections[kind, value].append(dict(original=original, suggestion=rid))
        receipts[rid] = report
        relation = finding.get("relation") or {}
        if "withdraws" in relation and finding.get("part") is None:
            withdrawn.add(relation["withdraws"])
        for key in report["open_challenges"]:
            challenges[key].append(rid)
    return receipts, connections, challenges, withdrawn


def signal(item, reason):
    if reason not in item["signals"]:
        item["signals"].append(reason)


def add_work(item, current, candidate):
    candidate["work"].append(item)
    signal(candidate, "upcoming consequence")
    terms = item.get("terms", [])
    require(isinstance(terms, list) and all(isinstance(s, str) and s.strip() for s in terms),
            "work terms must be nonempty strings")
    for key, row in current.items():
        claim = row["change"]["claim"]
        fields = [claim["text"], claim["scope"], *claim.get("alternatives", [])]
        matches = [s for s in terms if any(s.casefold() in f.casefold() for f in fields)]
        if matches:
            candidate["routes"].append(dict(via="wording only", terms=matches,
                                            target=key, revision=row["revision"]))


def discover(project, pin, since, history, reports, work, attempts):
    end = position(pin, project, history)
    start = position(since, project, history) if since else 0
    require(0 <= start <= end, "invalid prior cutoff")
    events = [r["arrival"]["event"] for r in reports] + [p["event"] for p in history]
    require(len(events) == end and all(n == event for n, event in enumerate(sorted(events), 1)),
            "incomplete or duplicate project events")
    current = {}
    revisions = defaultdict(list)
    for n, row in enumerate(history, 1):
        require(row["revision"] == n, "incomplete reviewed sequence")
        key = row["change"]["claim"]["id"]
        current[key] = row
        revisions[key].append(n)
    receipts, connections, challenges, withdrawn = index_reports(reports)
    leads = {}

    def lead(**anchor):
        return leads.setdefault(tuple(anchor.items()), dict(anchor=anchor, work=[], signals=[],
                                                            routes=[], receipts=[]))

    for item in work:
        require(isinstance(item, dict) and all(isinstance(item.get(k), str) and item[k].strip()
                    for k in ("question", "source", "revision", "consequence")),
                "work needs a question, source, revision and consequence")
        add_work(item, current, lead(source=item["source"]))

    for key, row in current.items():
        change = row["change"]
        claim = change["claim"]
        for source in dict.fromkeys(e["source"] for e in change["evidence"]):
            item = lead(source=source)
            item["routes"].append(dict(via="citation", target=key, revision=row["revision"]))
            if row["event"] > start:
                signal(item, "revised claim" if len(revisions[key]) > 1 else "new claim")
            if claim.get("kind") in ("work", "intent", "proposal"):
                signal(item, "reviewed work or intent")
            if challenges[key]:
                signal(item, "open objection")

    def selections(item, rid):
        for evaluation in receipts[rid]["evaluations"]:
            key = evaluation["claim"]
            n = evaluation["revision"]
            via = "selected" if n == current[key]["revision"] else "earlier selection"
            item["routes"].append(dict(via=via, receipt=rid, target=key, revision=n,
                                       disposition=evaluation["disposition"], reason=evaluation["reason"],
                                       part=evaluation.get("part")))
            if history[n-1]["event"] > start:
                signal(item, "input reviewed")

    suggestions = {r["suggestion"] for routes in connections.values() for r in routes}
    for rid, report in receipts.items():
        row = report["arrival"]
        finding = row["finding"]
        source = finding.get("source")
        if rid in suggestions:
            continue
        item = lead(source=source) if source else lead(receipt=rid)
        item["receipts"].append(rid)
        if row["event"] > start:
            signal(item, "reply" if finding.get("relation") else "contribution")
        if report["coverage"] != "whole":
            signal(item, "incomplete review")
        if report["open_challenges"]:
            signal(item, "open objection")
        selections(item, rid)

    for (kind, value), routes in connections.items():
        item = lead(**{kind: value})
        linked = set(item["receipts"])
        for route in routes:
            pair = (route["original"], route["suggestion"])
            route["withdrawn"] = [rid for rid in pair if rid in withdrawn]
            if not route["withdrawn"]:
                for rid in pair:
                    if rid not in linked:
                        linked.add(rid)
                        item["receipts"].append(rid)
                        selections(item, rid)
        item["suggestions"] = routes
        signal(item, "suggested route, not reviewed membership")

    subjects = {}
    associated = defaultdict(set)
    for key, row in current.items():
        if not key.startswith("subject-"):
            continue
        links = []
        for link in row["change"]["claim"].get("links", []):
            target = link["target"]
            latest = current[target]["revision"]
            require(link["revision"] in revisions[target], "invalid reviewed target revision")
            links.append(dict(link, latest=latest, changed=latest != link["revision"],
                              open_objections=challenges[target]))
            associated[target].add(key)
        subjects[key] = dict(review=row, revisions=revisions[key], links=links,
                             open_objections=challenges[key], suggestions=connections["topic", key])
        item = lead(claim=key)
        if row["event"] > start:
            signal(item, "subject reviewed")
        if any(link["changed"] for link in links):
            signal(item, "changed association")
        if challenges[key] or any(link["open_objections"] for link in links):
            signal(item, "open objection")

    trails = defaultdict(list)
    for attempt in attempts:
        anchor = selector(attempt)
        if anchor:
            trails[anchor].append(attempt)
    for anchor, trail in trails.items():
        item = lead(**dict(anchor))
        item["effort"] = effort(trail)
        signal(item, "retrieval effort, not independent demand")

    candidates, targets_seen = draft_leads(leads, current, subjects, associated, withdrawn)
    reviewed = {}
    for key in sorted((targets_seen | associated.keys()) - subjects.keys()):
        row = current[key]
        change = row["change"]
        reviewed[key] = dict(revision=row["revision"], reviewer=row["reviewer"], event=row["event"],
                             claim=change["claim"], reason=change["reason"], holds=change["holds"],
                             unknown=change["unknown"], next=change["next"],
                             revisions=revisions[key], open_objections=challenges[key])
    sources = {}
    for rid, report in receipts.items():
        row = report["arrival"]
        finding = row["finding"]
        # A later objection may refer to a receipt no longer reached by a
        # live suggestion or a current selection. Keep the entire review trail.
        evaluations = [dict(e, reviewer=history[e["revision"]-1]["reviewer"])
                       for e in report["evaluations"]]
        sources[rid] = dict(event=row["event"], actor=row["actor"], run=row["run"],
                            source=finding.get("source"), revision=finding.get("source_revision"),
                            basis=finding.get("basis"), relation=finding.get("relation"),
                            part=finding.get("part"), withdrawn=rid in withdrawn,
                            coverage=report["coverage"], evaluations=evaluations,
                            open_challenges=report["open_challenges"],
                            excerpt=finding["note"][:180], truncated=len(finding["note"]) > 180)
    return dict(candidates=candidates, subjects=subjects, reviewed=reviewed, receipts=sources)


def draft_leads(leads, current, subjects, associated, withdrawn):
    candidates = []
    targets_seen = set()
    for item in leads.values():
        if not item["signals"]:
            continue
        targets = defaultdict(set)
        existing = set()
        if item["anchor"].get("claim") in subjects:
            existing.add(item["anchor"]["claim"])
        if item["anchor"].get("topic") in subjects:
            item["same_spelling_as"] = item["anchor"]["topic"]
        for route in item["routes"]:
            key = route["target"]
            targets_seen.add(key)
            if key in subjects:
                existing.add(key)
            elif (route["via"] != "earlier selection" and route.get("receipt") not in withdrawn
                  and route.get("disposition") != "no_change"):
                targets[key].add(route["via"])
                existing.update(associated[key])
        item["mentions"] = [
            dict(kind="mentions", target=key, revision=current[key]["revision"],
                 reason=f"Inspect {', '.join(sorted(ways))} for this question: "
                        + current[key]["change"]["claim"]["text"])
            for key, ways in sorted(targets.items())]
        item["existing_subjects"] = sorted(existing)
        candidates.append(item)
    candidates.sort(key=lambda c: (not c["work"], "open objection" not in c["signals"],
                                   "changed association" not in c["signals"],
                                   "reviewed work or intent" not in c["signals"],
                                   "revised claim" not in c["signals"],
                                   -c.get("effort", {}).get("client_ms", 0)))
    return candidates, targets_seen


def change_leads(source, revision, handoffs, history, reports, leads):
    """Find places to check, not evidence that the changed code was used."""
    require(source.strip() and revision.strip(), "expected a changed source and revision")
    require(isinstance(handoffs, list), "expected a list of handoff passages")
    # A short Git ID is a clue, not proof. Keep the spelling for verification.
    git_id = re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", revision) is not None
    token = r"[0-9a-fA-F]{7,64}" if git_id else re.escape(revision)
    pattern = re.compile(r"(?<!\w)" + token + r"(?!\w)")

    def mention(text):
        for match in pattern.finditer(text):
            if not git_id or revision.lower().startswith(match[0].lower()):
                return match[0]
        return None

    def same_commit(version):
        return git_id and version is not None and version.lower() == revision.lower()

    clues = []
    locators = defaultdict(set)
    for n, row in enumerate(handoffs):
        require(isinstance(row, dict) and all(isinstance(row.get(k), str) and row[k].strip()
                    for k in ("source", "revision", "passage")), "handoff needs source, revision and passage")
        match = mention(row["passage"])
        if match or same_commit(row["revision"]):
            clues.append(dict(index=n, source=row["source"], revision=row["revision"], mention=match,
                              same_commit=same_commit(row["revision"])))
            locators[row["source"]].add(row["revision"])

    records = []

    def inspect(locator, version, text, **identity):
        match = mention(text)
        handoff = None
        if locator in locators:
            handoff = "same revision" if version in locators[locator] else "different or unknown revision"
        if locator == source or handoff or match or same_commit(version):
            records.append(dict(**identity, source=locator, revision=version, mention=match,
                                component=locator == source, same_commit=same_commit(version), handoff=handoff))

    for report in reports:
        row = report["arrival"]
        finding = row["finding"]
        inspect(finding.get("source"), finding.get("source_revision"), finding["note"],
                event=row["event"], receipt=row["receipt"])
    for pub in history:
        for n, evidence in enumerate(pub["change"]["evidence"]):
            inspect(evidence["source"], evidence["revision"], evidence["passage"],
                    event=pub["event"], claim=pub["change"]["claim"]["id"],
                    review=pub["revision"], evidence=n)

    routes = next((c.get("suggestions", []) for c in leads["candidates"]
                   if c["anchor"] == {"source": source}), [])
    # Keep replies to the proposed use separate from replies to its evidence.
    threads = {route["suggestion"]: [] for route in routes}
    for rid, receipt in leads["receipts"].items():
        for parent in (receipt["relation"] or {}).values():
            if parent in threads:
                threads[rid] = threads[parent]
                threads[rid].append(rid)
    return dict(source=source, revision=revision, handoffs_checked=len(handoffs), handoffs=clues,
                records=sorted(records, key=lambda r: r["event"]),
                suggestions=[dict(r, replies=threads[r["suggestion"]]) for r in routes],
                scope="Inspection only. Exact locators can have other revisions. Verify mentions, "
                      "uses and objections at their sources. A missing route does not clear a change.")


def proposal_leads(page, event, receipts):
    """Use the reader's exact version and assessment summary, not the newest entry at a source."""
    entries = {row["event"]: row for row in page["entries"]}
    require(len(entries) == len(page["entries"]), "duplicate workstream event")
    require(event not in page["invalid"], "invalid marked proposal at this pin")
    require(event in page["matched"] and event in entries
            and entries[event]["entry"]["action"]["kind"] == "proposal",
            "expected the exact proposal event at this pin")
    proposal = entries[event]
    entry = proposal["entry"]
    action = entry["action"]
    arrival = receipts.get(proposal["receipt"])
    require(arrival and arrival["event"] == event and arrival["source"] == proposal["source"]
            and arrival["revision"] == proposal["revision"] and arrival["basis"] == proposal["basis"],
            "proposal and pinned report disagree")
    stream = page["streams"][str(proposal["stream"])]
    require(event in stream["proposals"], "proposal missing from its stream")
    statuses = page["checks"][str(event)]
    checks = action["checks"]
    require(checks and len(statuses) == len(checks) and set(statuses) == {c["id"] for c in checks},
            "incomplete proposal check coverage")
    assessments = {}
    for n, row in entries.items():
        report = row["entry"]["action"]
        if report["kind"] == "assess" and report["proposal"] == event:
            assessments[str(n)] = row

    leads = []
    for check in checks:
        key = check["id"]
        status = statuses[key]
        reports = status["reports"]
        for n in reports + status.get("disputed_history", []):
            require(str(n) in assessments and assessments[str(n)]["entry"]["action"]["check"] == key,
                    "assessment does not belong to this proposal and check")
        reported = assessments[str(reports[0])]["entry"]["action"]["state"] if len(reports) == 1 else None
        require(status["reported"] == reported, "inconsistent proposal assessment")
        # A replaced dispute alone doesn't reopen a check. Preserve the old
        # reports, reasons and objections for inspection alongside the new one.
        reasons = []
        if not reports:
            reasons.append("no current assessment")
        elif len(reports) > 1:
            reasons.append("competing assessments")
        elif reported != "observed":
            reasons.append(f"reported {reported}")
        if status["reconsider"]:
            reasons.append("reader flagged reconsideration")
        if reasons and not arrival["withdrawn"]:
            leads.append(dict(check=key, question=check["outcome"], verify=check["verify"], reasons=reasons))

    return dict(event=event, stream=proposal["stream"], source=proposal["source"],
                revision=proposal["revision"], basis=proposal["basis"], receipt=proposal["receipt"],
                actor=proposal["actor"], by=entry["by"], reason=entry["reason"], intent=action["intent"],
                revises=action.get("revises"), versions=stream["proposals"],
                current_adoptions={n: entries[int(n)]["entry"]["action"]["proposal"]
                                   for n in stream["adoptions"]},
                withdrawn=arrival["withdrawn"], objections=stream["objections"],
                checks={c["id"]: dict(statuses[c["id"]], definition=c) for c in checks},
                assessments=assessments, leads=leads, invalid=page["invalid"],
                scope="Draft questions for this proposal only, not confirmed upcoming work. "
                      "Check the applicable version, source, objections and actual plans. "
                      "A withdrawn proposal supplies no new leads.")


def scan_once(args, previous=None, append_only_from=None):
    reader = Reader(args)
    work = json.loads(args.work.read_text(encoding="utf-8")) if args.work else []
    require(isinstance(work, list), "expected a list of upcoming questions")
    change = getattr(args, "change", None)
    handoffs = getattr(args, "handoffs", None)
    require(not handoffs or change, "--handoffs requires --change")
    proposal = getattr(args, "proposal", None)
    if proposal is not None:
        require(1 <= proposal <= 2**63 - 1, "expected a positive proposal event")
        page = reader.read("workstream", "--event", str(proposal), "--at", args.at)
    reuse = {"mode": "full"}
    batch = getattr(args, "returns", False)
    if batch:
        build = reader.read("version")["build"]
        if previous is not None:
            try:
                require(append_only_from == previous.pin, "continuity not confirmed for previous pin")
                require(build == previous.build, "client build changed")
                history, reports = update_project(reader, previous)
                reuse = dict(mode="suffix", after=append_only_from)
            except ValueError as error:
                reuse["reason"] = str(error)
    if reuse["mode"] == "full":
        history = list(reader.pages("history", "revisions"))
        reports = list(reader.pages("reports", "reports"))
    coverage, attempts = reader.activity()
    leads = discover(args.project, args.at, args.since, history, reports, work, attempts)
    if change:
        passages = json.loads(handoffs.read_text(encoding="utf-8")) if handoffs else []
        leads["change"] = change_leads(*change, passages, history, reports, leads)
    if proposal is not None:
        leads["proposal"] = proposal_leads(page, proposal, leads["receipts"])
    result = dict(project=args.project, destination=args.expect_destination, pin=args.at,
                  since=args.since, activity=coverage, calls=reader.calls, **leads,
                  limits="Draft leads only. Verify sources, alternatives, objections and authority. "
                         "Activity has its own cutoff and can have gaps. No inference of demand or reliance.")
    if not batch:
        return result, None
    result["reuse"] = reuse
    return result, Previous(args.at, build, history, reports)


def scan(args):
    return scan_once(args)[0]


def run(args):
    if not args.returns:
        print(json.dumps(scan(args), allow_nan=False))
        return
    result, previous = scan_once(args)
    print(json.dumps(result, allow_nan=False), flush=True)
    del result
    for line in sys.stdin:
        request = json.loads(line)
        require(isinstance(request, dict) and request.keys() <= {
            "at", "since", "append_only_from", "activity_through"}, "invalid return fields")
        require(isinstance(request.get("at"), str) and request["at"].startswith("at:"),
                "supply a full at pin on every return")
        require(request.get("since") is None or (isinstance(request["since"], str)
                                                and request["since"].startswith("at:")),
                "expected a full since pin")
        require(request.get("activity_through") is None or type(request["activity_through"]) is int,
                "expected an integer activity cutoff")
        args.at = request["at"]
        args.since = request.get("since")
        args.activity_through = request.get("activity_through")
        result, previous = scan_once(args, previous, request.get("append_only_from"))
        print(json.dumps(result, allow_nan=False), flush=True)
        del result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, required=True, help="Absolute path of the trusted CLI")
    parser.add_argument("--backend", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--expect-destination", required=True)
    parser.add_argument("--unattended-keychain", action="store_true",
                        help="Pass the macOS noninteractive Keychain guard to every store read")
    parser.add_argument("--at", required=True, help="Full view pin")
    parser.add_argument("--since", help="Earlier full pin for change signals")
    parser.add_argument("--work", type=Path, help="JSON list of upcoming questions and consequences")
    parser.add_argument("--change", nargs=2, metavar=("SOURCE", "REVISION"),
                        help="Find revision clues and inspect proposed uses of a changed component")
    parser.add_argument("--change-source", help="Use --change-source=VALUE with --change-revision=VALUE "
                        "instead of --change for option-like values")
    parser.add_argument("--change-revision", help="Tested revision for --change-source")
    parser.add_argument("--handoffs", type=Path, help="Local JSON list of source, revision and passage for --change")
    parser.add_argument("--proposal", type=int, metavar="EVENT",
                        help="Draft leads from one proposal at each pin (requires workstream --event)")
    parser.add_argument("--activity-through", type=int, help="Opt in through this separate activity sequence")
    parser.add_argument("--returns", action="store_true",
                        help="Read further authorized pins as JSON lines on stdin. Only supply "
                             "append_only_from when the prior store history is known to be intact.")
    args = parser.parse_args()
    try:
        if args.change_source is not None or args.change_revision is not None:
            require(args.change is None and args.change_source is not None and args.change_revision is not None,
                    "supply --change-source and --change-revision together, instead of --change")
            args.change = [args.change_source, args.change_revision]
        require(args.client.is_absolute(), "use an absolute client path")
        require(str(uuid.UUID(args.project)) == args.project, "use a project UUID")
        run(args)
    except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as error:
        sys.exit(f"Subject scan stopped: {error}")


if __name__ == "__main__":
    main()
