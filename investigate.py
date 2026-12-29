"""Inspect authorized project history with local, investigator-supplied SQL.

This is an explicit companion to a trusted CommonBasis client. No project
credentials or live connection are given to SQLite. Use reviewed SQL only.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import time
import uuid

from maintain_subjects import require, suggestion


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def digest(value):
    return hashlib.sha256(encode(value)).hexdigest()


class Client:
    """Only these native commands touch the original store."""

    def __init__(self, args):
        self.args = args
        self.calls = []
        self.operation = "investigation-" + str(uuid.uuid4())

    def __call__(self, command, *options):
        a = self.args
        require(command in ("changes", "reports", "workstream", "version"), "invalid operation")
        guards = [] if command == "version" else [
            "--backend", a.backend, "--project", a.project,
            "--expect-destination", a.expect_destination, "--operation-id", self.operation]
        if guards and a.unattended_keychain:
            guards.append("--unattended-keychain")
        env = os.environ.copy()
        if not a.capture:
            env["COMMONBASIS_ACTIVITY"] = "off"
        start = time.monotonic()
        result = subprocess.run([a.client, *guards, command, *options], capture_output=True,
                                timeout=60, env=env)
        self.calls.append(dict(command=command, selector=int(options[1]) if command == "workstream" else None,
                               bytes=len(result.stdout),
                               ms=round((time.monotonic() - start) * 1000)))
        require(result.returncode == 0 and not result.stderr,
                f"{command} failed or warned, check the guarded client directly")
        page = json.loads(result.stdout)
        require(page["format"] == 1, "unsupported client response")
        return page


def pages(read, a, command, field):
    position = ["--at", a.at]
    _, _, rev, end = a.at.split(":")
    seen = set()
    offset = revision = 0
    while True:
        page = read(command, "--limit", str(a.page_size), *position)
        require(page["pin"] == a.at and page["project"] == a.project
                and page["through"] == int(end), f"wrong {command} view")
        items = page[field]
        if command == "changes":
            require((page["revision"], page["after"], page["after_revision"])
                    == (int(rev), offset, revision), "gap or overlap in history")
            for row in items:
                offset += 1
                require(row["event"] == offset, "inconsistent event number")
                if row["kind"] == "publication":
                    revision += 1
                    require(row["revision"] == revision and row["change"]["project"] == a.project
                            and row["change"]["base"] == revision - 1, "inconsistent publication")
                else:
                    require(row["kind"] == "receipt" and row["project"] == a.project,
                            "unknown event or project")
            require(page["read_through"] == offset, "wrong page boundary")
        require(isinstance(items, list) and len(items) <= a.page_size, "invalid page")
        yield from items
        cursor = page["next_cursor"]
        if cursor is None:
            if command == "changes":
                require((offset, revision) == (int(end), int(rev)), "incomplete project history")
            return
        require(items and cursor and cursor not in seen and len(seen) < int(end), "invalid continuation")
        seen.add(cursor)
        position = ["--cursor", cursor]


def work_requests(receipts):
    """Plan selectors from the event stream, never from returned summaries."""
    marked, proposals = {}, []
    prefix = "commonbasis:workstream:v1\n"
    for row in receipts.values():
        f = row["finding"]
        if f.get("relation") or not f["note"].startswith(prefix):
            continue
        n = row["event"]
        try:
            entry = json.loads(f["note"][len(prefix):])
        except (ValueError, RecursionError):
            entry = None
        marked[n] = entry
        if (isinstance(entry, dict) and isinstance(entry.get("action"), dict)
                and entry["action"].get("kind") == "proposal"):
            proposals.append(n)
    # Ask the native decoder for diagnostics even if all markers look invalid.
    return marked, proposals or list(marked)[:1]


def work(read, a, receipts):
    marked, expected = work_requests(receipts)
    entries, checks, invalid, routes = {}, {}, None, []
    for n in expected:
        page = read("workstream", "--event", str(n), "--at", a.at)
        require(page["pin"] == a.at and page.get("project", a.project) == a.project
                and page["selector"] == {"event": n}, "wrong workstream view")
        if invalid is None:
            invalid = set(page["invalid"])
        require(invalid == set(page["invalid"]), "inconsistent diagnostics")
        found = {}
        for row in page["entries"]:
            event = row["event"]
            routes.append((n, event))
            original = receipts[row["receipt"]]
            f = original["finding"]
            require(original["event"] == event and event in marked and event not in invalid
                    and (row["source"], row["revision"], row["basis"], row["actor"]) ==
                    (f["source"], f["source_revision"], f["basis"], original["actor"]),
                    "entry does not match its origin")
            require(entries.setdefault(event, row) == row, "conflicting connected entries")
            action = row["entry"]["action"]
            if action["kind"] == "proposal":
                found[str(event)] = {c["id"] for c in action["checks"]}
        require(n in invalid or (n in page["matched"] and str(n) in found), "missing proposal")
        require(found == {p: set(cs) for p, cs in page["checks"].items()}, "incomplete checks")
        for p, cs in page["checks"].items():
            require(checks.setdefault(int(p), cs) == cs, "conflicting connected summaries")
    invalid = invalid or set()
    require(entries.keys() | invalid == marked.keys(), "missing workstream entries")
    route_set = set(routes)
    require(len(routes) == len(route_set), "duplicate workstream entry")
    # Every entry in a stream and every connected stream must occur on
    # exactly the same routes. Check both directions, including references.
    selectors = {e: set() for e in entries}
    for n, e in routes:
        selectors[e].add(n)
    for event, item in entries.items():
        route = selectors[event]
        require(route == selectors[item["stream"]], "incomplete workstream response")
        action = item["entry"]["action"]
        if action["kind"] == "proposal":
            for check in action["checks"]:
                for use in check.get("uses", []):
                    require(route == selectors[use["proposal"]], "incomplete connected response")
    return expected, entries, checks, sorted(invalid), sorted(routes)


def collect(read, a):
    events = list(pages(read, a, "changes", "events"))
    receipts = {r["receipt"]: r for r in events if r["kind"] == "receipt"}
    reports = list(pages(read, a, "reports", "reports"))
    require(len(receipts) == sum(r["kind"] == "receipt" for r in events), "duplicate receipt")
    require([dict(r["arrival"], kind="receipt") for r in reports] == list(receipts.values()),
            "incomplete reports or changed history")
    return (events, reports, *work(read, a, receipts))


# Preserve history and direct targets. No inferred approval or applicability.
TABLES = {
    "events": "event INTEGER PRIMARY KEY, kind, receipt, actor, source, source_revision, basis, body, raw",
    "replies": "event INTEGER, relation, target INTEGER, part",
    "suggestions": "event INTEGER, target INTEGER, kind, value",
    "reviews": "event INTEGER, revision INTEGER, claim, scope",
    "inputs": "event INTEGER, target INTEGER, part, disposition, reason",
    "citations": "event INTEGER, source, source_revision, passage",
    "links": "event INTEGER, relation, target_claim, target_revision INTEGER, reason",
    "reports": "event INTEGER, coverage, evaluations, open_challenges",
    "entries": "event INTEGER, stream INTEGER, author, reason, action, proposal INTEGER, "
               "check_id, state, replaces_event INTEGER, details",
    "checks": "proposal INTEGER, check_id, outcome, consumer, verification, reported, "
              "report_count INTEGER, reports, reconsider, disputed_history",
    "dependencies": "proposal INTEGER, check_id, relation, target_proposal INTEGER, target_check",
    "routes": "selector INTEGER, event INTEGER",
    "invalid_workstream": "event INTEGER",
    "sources": "id, locator, revision, available, effective, body",
    "catalog": "name, columns",
}


def project(db, bundle, sources):
    events, reports, _, entries, checks, invalid, routes = bundle

    def add(table, *values):
        db.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in values)})",
                   [encode(v).decode() if isinstance(v, (dict, list)) else v for v in values])

    for name, columns in TABLES.items():
        db.execute(f"CREATE TABLE {name} ({columns})")
    for name, columns in TABLES.items():
        add("catalog", name, columns)
    earlier = {}
    for r in events:
        n = r["event"]
        if r["kind"] == "receipt":
            f = r["finding"]
            add("events", n, r["kind"], r["receipt"], r["actor"], f.get("source"),
                f.get("source_revision"), f.get("basis"), f["note"], r)
            for kind, rid in (f.get("relation") or {}).items():
                add("replies", n, kind, earlier[rid], f.get("part"))
            route = suggestion(f, earlier)
            if route:
                rid, kind, value = route
                add("suggestions", n, earlier[rid], kind, value)
            earlier[r["receipt"]] = n
        else:
            change = r["change"]
            claim = change["claim"]
            add("events", n, r["kind"], None, r["reviewer"], None, None, change["base"], claim["text"], r)
            add("reviews", n, r["revision"], claim["id"], claim["scope"])
            for item in change["inputs"]:
                add("inputs", n, earlier[item["receipt"]], item.get("part"), item["disposition"], item["reason"])
            for cite in change["evidence"]:
                add("citations", n, cite["source"], cite["revision"], cite["passage"])
            for link in claim.get("links", []):
                add("links", n, link["kind"], link["target"], link["revision"], link["reason"])
    for r in reports:
        add("reports", r["arrival"]["event"], r["coverage"], r["evaluations"], r["open_challenges"])
    for pair in routes:
        add("routes", *pair)
    for n in invalid:
        add("invalid_workstream", n)
    for n, row in sorted(entries.items()):
        entry = row["entry"]
        act = entry["action"]
        add("entries", n, row["stream"], entry["by"], entry["reason"], act["kind"],
            act.get("proposal"), act.get("check"), act.get("state"), act.get("replaces"), act)
        if act["kind"] != "proposal":
            continue
        for c in act["checks"]:
            key = c["id"]
            status = checks[n][key]
            add("checks", n, key, c["outcome"], c["consumer"], c["verify"], status["reported"],
                len(status["reports"]), status["reports"], status["reconsider"],
                status.get("disputed_history", []))
            for pre in c.get("requires", []):
                add("dependencies", n, key, "requires", n, pre)
            for use in c.get("uses", []):
                add("dependencies", n, key, "relies" if use["relies"] else "reference",
                    use["proposal"], use["check"])
    for row in sources:
        add("sources", row["id"], row["locator"], row["revision"], row["available"],
            row.get("effective"), row["body"])
    db.commit()


def external(path):
    """Require an externally supplied inventory, distinct from project time."""
    if not path:
        return [], {"status": "not requested"}
    from datetime import datetime
    manifest = json.loads(path.read_bytes())

    def instant(value):
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")

    end = instant(manifest["through"])
    required = manifest["expected"]
    rows = manifest["sources"]
    require(isinstance(required, dict) and isinstance(rows, list) and len(rows) == len(required),
            "external inventory mismatch")
    seen = set()
    for row in rows:
        key = row["id"]
        require(all(isinstance(row[k], str) and row[k].strip()
                    for k in ("id", "locator", "revision", "available", "body"))
                and key not in seen and required.get(key) == [row["locator"], row["revision"]],
                "unexpected, missing or duplicate external source")
        require(instant(row["available"]) <= end, "external source after cutoff")
        seen.add(key)
    return rows, dict(status="supplied inventory only", through=manifest["through"],
                      expected=required, digest=digest(manifest))


def read_sql(path):
    sql = path.read_text(encoding="utf-8").strip()
    require(sql and len(sql.encode()) <= 32768, "empty or oversized SQL")
    return sql


def model(definitions):
    # A flat, explicit import list. No path comes from the project or the SQL.
    names = set(TABLES)
    imports = {}
    for spec in definitions:
        name, sep, path = spec.partition("=")
        require(sep and re.fullmatch("[a-z][a-z0-9_]*", name) and name not in names,
                "use a distinct name=path for each definition")
        names.add(name)
        imports[name] = read_sql(Path(path))
    return imports


def query(db, imports, sql, params):
    # Trusted local investigators only. These limits guard common mistakes,
    # not hostile programs or all SQLite allocations.
    functions = {"abs", "coalesce", "count", "group_concat", "ifnull", "instr", "length",
                 "like", "lower", "max", "min", "nullif", "json_extract", "json_type", "json_array_length", "replace", "round", "substr",
                 "sum", "trim", "upper", "avg", "row_number", "rank", "dense_rank"}
    db.execute("PRAGMA trusted_schema=OFF")
    if hasattr(db, "setlimit"):
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 2_000_000)
    for name, body in imports.items():
        db.execute(f'CREATE VIEW "{name}" AS {body}')
    db.execute("PRAGMA query_only=ON")

    def authorize(op, obj, detail, schema, origin):
        if op in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE):
            return sqlite3.SQLITE_OK
        if op == sqlite3.SQLITE_READ and (obj in TABLES or obj in imports):
            return sqlite3.SQLITE_OK
        if op == sqlite3.SQLITE_FUNCTION and detail in functions:
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    db.set_authorizer(authorize)
    ticks = iter(range(20000))
    db.set_progress_handler(lambda: next(ticks, None) is None, 1000)
    # Check every imported view even if a particular query doesn't reference it.
    for name in imports:
        db.execute(f'SELECT * FROM "{name}" LIMIT 0')
    cur = db.execute(sql, params)
    require(cur.description, "expected a SELECT")
    result = dict(columns=[c[0] for c in cur.description], rows=[])
    size = 0
    for row in cur:
        size += len(encode(row))
        require(size <= 2_000_000 and len(result["rows"]) < 2000,
                "incomplete result, narrow the query")
        result["rows"].append(row)
    return result


def investigate(a, read):
    kind, project_id, rev, end = a.at.split(":")
    require(kind == "at" and str(uuid.UUID(a.project)) == project_id == a.project
            and 0 <= int(rev) <= int(end), "expected a full pin for this project")
    sql = read_sql(a.sql) if a.sql else "SELECT * FROM catalog ORDER BY name"
    imports = model(a.define)
    params = {}
    for binding in a.param:
        name, sep, value = binding.partition("=")
        require(sep and name.isidentifier() and name not in params, "use distinct key=value parameters")
        params[name] = value
    sources, inventory = external(a.sources)
    adapter = digest([p.read_text(encoding="utf-8") for p in
                      (Path(__file__), Path(__file__).with_name("maintain_subjects.py"))])
    definition = dict(format=1, adapter=adapter, sql=digest(sql),
                      definitions={k: digest(v) for k, v in imports.items()})
    model_id = digest(definition)
    if a.expect_model is not None:
        require(model_id == a.expect_model, "reader, scanner or SQL definitions changed")
    version = read("version")
    if a.expect_build is not None:
        require(version["build"] == a.expect_build, "client build changed")
    require(version["schema"] == 4, "expected a schema 4 client")
    bundle = collect(read, a)
    events, reports, selectors, entries, checks, invalid, routes = bundle
    db = sqlite3.connect(":memory:", cached_statements=0)
    try:
        db.execute("PRAGMA temp_store=MEMORY")
        project(db, bundle, sources)
        result = query(db, imports, sql, params)
    finally:
        db.close()
    recipe = dict(**definition, model=model_id, retrospective=a.retrospective,
                  engine=sqlite3.sqlite_version, pin=a.at, destination=a.expect_destination,
                  evidence=digest(events), reports=digest(reports), work=digest([entries, checks, invalid, routes]),
                  selectors=selectors, external=inventory, parameters=digest(params), result=digest(result))
    if a.replay:
        prior = json.loads(a.replay.read_bytes())
        saved = prior["recipe"]
        require(digest(prior["result"]) == saved["result"], "saved result changed")
        require(saved == recipe, "replay changed: " + ", ".join(
            k for k in recipe if saved.get(k) != recipe[k]))
    return dict(recipe=recipe, client=version, calls=read.calls,
                activity=dict(operation=read.operation, requested=a.capture,
                              scope="Native client calls only. SQL and local results are not captured."),
                coverage=dict(events=len(events), receipts=len(reports), invalid_workstream=invalid,
                              scope="Logical prefix and v1 workstream summaries. Check diagnostics, "
                                    "external inputs and query filters before inferring absence. "
                                    "No claim of committed visibility, receipt or reliance."),
                result=result)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("client", "backend", "project", "expect-destination", "at"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--unattended-keychain", action="store_true")
    p.add_argument("--expect-build", help="Require this verified native build digest")
    p.add_argument("--expect-model", help="Require this reader, scanner, SQL and definitions digest")
    p.add_argument("--page-size", type=int, default=500)
    p.add_argument("--capture", action="store_true", help="Allow native activity on disposable data only")
    p.add_argument("--retrospective", action="store_true", help="Label a later interpretation of earlier inputs")
    p.add_argument("--sql", type=Path, help="Trusted local SELECT file. Default lists relations.")
    p.add_argument("--define", action="append", default=[], metavar="NAME=VIEW.sql")
    p.add_argument("--param", action="append", default=[], metavar="KEY=VALUE")
    p.add_argument("--sources", type=Path, help="Dated external inventory and sources (JSON)")
    p.add_argument("--replay", type=Path, help="Require the same recipe and result as a previous run")
    args = p.parse_args()
    if not Path(args.client).is_absolute() or not 1 <= args.page_size <= 500:
        p.error("use an absolute trusted client path and page size 1..500")
    read = Client(args)
    try:
        output = investigate(args, read)
        sys.stdout.buffer.write(encode(output) + b"\n")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError,
            sqlite3.Error, subprocess.TimeoutExpired) as ex:
        p.exit(1, f"Incomplete investigation ({read.operation}): {ex}\n")


if __name__ == "__main__":
    main()
