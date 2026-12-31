"""Rebuildable, host-private project facts. No authority or policy lives here."""
from contextlib import closing, contextmanager
from contextvars import ContextVar
import json
import os
from pathlib import Path
import sqlite3
import tempfile

from compare import require, fields, text, unique
from investigate import TABLES, digest, encode
from maintain_subjects import suggestion
import exchange
import upkeep


# The adapter digest in investigate.py includes that file and maintain_subjects.py.
# Leave those readers intact. Never copy computed "current" summaries into history.
FORMAT = "facts/4"
TABLE = {name: TABLES[name] for name in (
    "events", "replies", "suggestions", "reviews", "inputs", "citations", "links",
    "entries", "dependencies", "catalog")}
TABLE.update(
    obligations="event INTEGER, check_id, consumer, outcome, verification",
    knowledge="event INTEGER PRIMARY KEY, kind, execution_id, source, revision, payload",
    conditions="event INTEGER, condition",
    subjects="event INTEGER, subject",
    refs="event INTEGER, target",
    successors="event INTEGER PRIMARY KEY, prior INTEGER",
    mentions="event INTEGER, identity",
    bindings="event INTEGER, name, part, target",
    editions="event INTEGER, stream, origin, audience, topic, edition, request, kind, previous, packet, reply_id",
    names="event INTEGER, label",
    gaps="event INTEGER, reason",
)
# Index event as well as the reverse direction on one-to-many relations.
INDEX = {
    "events": ["source,source_revision", "kind", "actor"],
    "replies": ["target", "event"], "inputs": ["target", "event"],
    "reviews": ["claim,revision", "event"], "citations": ["source,source_revision", "event"],
    "suggestions": ["target", "event"], "links": ["target_claim", "event"],
    "entries": ["proposal,check_id", "stream", "action", "event"],
    "dependencies": ["target_proposal,target_check", "proposal,check_id"],
    "obligations": ["event,check_id"], "knowledge": ["kind", "execution_id", "source,revision"],
    "bindings": ["name,part", "target", "event"], "names": ["label", "event"],
    "editions": ["stream,edition", "stream,request", "event", "stream,reply_id"],
    "gaps": ["event"], "refs": ["target", "event"], "conditions": ["condition", "event"],
    "mentions": ["identity", "event"], "subjects": ["subject", "event"],
    "successors": ["prior"],
}
WORK = "commonbasis:workstream:v1\n"
MARK = "commonbasis:knowledge:v1\n"


def create(db):
    db.execute("CREATE TABLE _state(binding, decoder, pin, chain)")
    for name, columns in TABLE.items():
        db.execute(f"CREATE TABLE {name} ({columns})")
    db.executemany("INSERT INTO catalog VALUES (?,?)", TABLE.items())
    db.execute("CREATE UNIQUE INDEX receipt_id ON events(receipt)")
    for name, columns in INDEX.items():
        for i, column in enumerate(columns):
            db.execute(f"CREATE INDEX i_{name}_{i} ON {name}({column})")


def add(db, table, *values):
    db.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in values)})",
               [encode(v).decode() if isinstance(v, (dict, list)) else v for v in values])


def target(db, receipt):
    row = db.execute("SELECT event FROM events WHERE receipt=?", (receipt,)).fetchone()
    require(row, "unresolved reference")
    return row[0]


def work(db, n, note, through):
    # These are attributed declarations, not a substitute for native validation
    # of workstream status, competing replacements or review authorizations.
    entry = json.loads(note[len(WORK):], object_pairs_hook=unique)
    fields(entry, "by reason action")
    act = entry["action"]
    kind = act["kind"]
    required, optional = {
        "proposal": ("intent checks", ["revises"]), "select": ("proposal", []),
        "adopt": ("proposal discretion escalate", ["replaces"]), "accept": ("adoption scope", []),
        "request": ("proposal check ask", []), "answer": ("request reply", []),
        "assess": ("proposal check state next", ["replaces"])}[kind]
    fields(act, "kind " + required, optional)
    for key in ("scope", "reply", "next", "ask", "discretion", "escalate"):
        if key in act:
            text(act[key])
    if kind == "assess":
        require(act["state"] in ("observed", "unknown", "deferred", "contradicted"), "invalid state")

    def lookup_entry(event, expected):
        require(type(event) is int and 0 < event <= through, "invalid event")
        row = db.execute("SELECT stream,proposal,check_id FROM entries WHERE event=? AND action=?",
                         (event, expected)).fetchone()
        require(row, "missing predecessor")
        return row

    def check(proposal, key):
        lookup_entry(proposal, "proposal")
        require(db.execute("SELECT 1 FROM obligations WHERE event=? AND check_id=?",
                           (proposal, text(key))).fetchone(), "unknown check")

    lookup = {"proposal": "revises", "select": "proposal", "adopt": "proposal", "accept": "adoption",
              "request": "proposal", "answer": "request", "assess": "proposal"}[kind]
    parent = act.get(lookup)
    stream = n
    if kind != "proposal" or parent is not None:
        stream = lookup_entry(parent, {"accept": "adopt", "answer": "request"}.get(kind, "proposal"))[0]
    if "check" in act:
        check(parent, act["check"])
    if act.get("replaces") is not None:
        earlier = lookup_entry(act["replaces"], kind)
        require(earlier[0] == stream and (kind == "adopt" or earlier[1:] == (parent, act["check"])),
                "unrelated replacement")
    add(db, "entries", n, stream, text(entry["by"]), text(entry["reason"]), kind,
        act.get("proposal"), act.get("check"), act.get("state"), act.get("replaces"), act)
    if kind == "proposal":
        text(act["intent"])
        seen = set()
        require(isinstance(act["checks"], list) and 0 < len(act["checks"]) <= 256, "invalid checks")
        for c in act["checks"]:
            fields(c, "id consumer outcome verify", ("claims", "requires", "uses"))
            require(all(isinstance(c.get(k, []), list) for k in ("claims", "requires", "uses")), "invalid links")
            key = text(c["id"])
            require(key not in seen and len(key.encode()) <= 128, "invalid check")
            for claim in c.get("claims", []):
                require(db.execute("SELECT 1 FROM reviews WHERE claim=? AND event<=? LIMIT 1",
                                   (text(claim), through)).fetchone(), "missing claim")
            add(db, "obligations", n, key, text(c["consumer"]), text(c["outcome"]), text(c["verify"]))
            for pre in c.get("requires", []):
                require(pre in seen, "missing check")
                add(db, "dependencies", n, key, "requires", n, pre)
            for use in c.get("uses", []):
                fields(use, "proposal check reason relies")
                text(use["reason"])
                require(type(use["relies"]) is bool, "invalid reliance")
                check(use["proposal"], use["check"])
                add(db, "dependencies", n, key, "relies" if use["relies"] else "reference",
                    use["proposal"], use["check"])
            seen.add(key)


def edition(db, n, value):
    p = value["packet"]
    exchange.inspect(p)
    stream = digest({k: p[k] for k in exchange.STREAM.split()})
    rev, request = p["edition"], p["request"]
    same = db.execute("SELECT packet FROM editions WHERE stream=? AND kind=? AND "
                      "((kind='offer' AND edition=?) OR (kind='reply' AND reply_id=?))",
                      (stream, p["kind"], rev, p.get("id"))).fetchone()
    if same:
        require(json.loads(same[0]) == p, "conflicting identity")
        return
    if p["kind"] == "offer":
        old = db.execute("SELECT edition FROM editions WHERE stream=? AND kind='offer' "
                         "ORDER BY event DESC LIMIT 1", (stream,)).fetchone()
        require(p["previous"] == (old[0] if old else None), "missing or conflicting predecessor")
        require(not db.execute("SELECT 1 FROM editions WHERE stream=? AND (edition=? OR request=?)",
                               (stream, rev, request)).fetchone(), "conflicting edition")
    else:
        require(db.execute("SELECT 1 FROM editions WHERE stream=? AND edition=? AND request=? AND kind='offer'",
                           (stream, rev, request)).fetchone(), "missing offer")
    add(db, "editions", n, stream, p["origin"], p["audience"], p["topic"], rev, request,
        p["kind"], p.get("previous"), p, p.get("id"))


def knowledge(db, event):
    n = event["event"]
    f = event["finding"]
    obj = json.loads(f["note"][len(MARK):], object_pairs_hook=unique)
    require(digest(obj) == f["source_revision"], "knowledge digest mismatch")
    kind, value = text(obj["kind"]), obj["value"]
    require(f.get("source") == (upkeep.SOURCE if kind == "upkeep" else "knowledge/" + kind)
            and not f.get("relation"), "invalid knowledge source")
    require(isinstance(obj["keys"], list), "expected knowledge keys")
    for name in obj["keys"]:
        add(db, "names", n, text(name))
    execution = source = revision = None
    if kind == "upkeep":
        value = upkeep.decode(event)
        kind = value["kind"]
        if value.get("execution"):
            execution = upkeep.execution_id(value["execution"])
        source, revision = value["source"], value["revision"]
        for column, table in (("subjects", "subjects"), ("conditions", "conditions"), ("refs", "refs")):
            for member in value.get(column, []):
                if column == "refs":
                    require(target(db, member) < n, "forward reference")
                add(db, table, n, text(member))
        previous = value.get("previous")
        if previous:
            row = db.execute("SELECT e.event,k.payload FROM events e JOIN knowledge k USING(event) "
                             "WHERE e.receipt=? AND e.source=?", (previous, upkeep.SOURCE)).fetchone()
            require(row and row[0] < n and upkeep.predecessor(value, json.loads(row[1])),
                    "wrong predecessor")
            if previous not in value.get("refs", []):
                add(db, "refs", n, previous)
            # A fork is valid history. Keep both edges. Only a question
            # reaching this family has to resolve competing accounts.
            add(db, "successors", n, row[0])
    elif kind == "manifest":
        require(target(db, value["receipt"]) == value["proposal"] < n, "wrong proposal")
        for part, ref in value["parts"].items():
            receipt = ref["receipt"]
            prior = db.execute("SELECT e.source_revision, k.kind, k.payload FROM events e JOIN knowledge k "
                               "USING(event) WHERE e.receipt=?", (receipt,)).fetchone()
            require(prior and prior[:2] == (ref["sha256"], part)
                    and digest(json.loads(prior[2])) == ref["value"], "mismatched part")
            add(db, "bindings", n, text(value["name"]), part, receipt)
            add(db, "refs", n, receipt)
    elif kind == "exchange":
        edition(db, n, value)
    else:
        require(kind in ("model", "policy", "evidence", "actions") or
                kind.startswith(("use:", "record:", "rule:", "atom:")), "unsupported part")
        if kind.startswith("use:"):
            source, revision = value["source"], value["revision"]
    if obj.get("previous") and obj["kind"] != "upkeep":
        require(target(db, obj["previous"]) < n, "missing predecessor")
        add(db, "refs", n, obj["previous"])
    add(db, "knowledge", n, kind, execution, source, revision, encode(value).decode())


def ingest(db, event):
    n = event["event"]
    if event["kind"] == "publication":
        change = event["change"]
        claim = change["claim"]
        add(db, "events", n, event["kind"], None, event["reviewer"], None, None,
            change["base"], claim["text"], event)
        add(db, "reviews", n, event["revision"], claim["id"], claim["scope"])
        for item in change["inputs"]:
            add(db, "inputs", n, target(db, item["receipt"]), item.get("part"),
                item["disposition"], item["reason"])
        for cite in change["evidence"]:
            add(db, "citations", n, cite["source"], cite["revision"], cite["passage"])
        for link in claim.get("links", []):
            add(db, "links", n, link["kind"], link["target"], link["revision"], link["reason"])
        return

    f = event["finding"]
    note = f["note"]
    add(db, "events", n, "receipt", event["receipt"], event["actor"], f.get("source"),
        f.get("source_revision"), f.get("basis"), note, event)
    for relation, receipt in (f.get("relation") or {}).items():
        prior = target(db, receipt)
        require(prior < n, "invalid reply")
        add(db, "replies", n, relation, prior, f.get("part"))
    if f.get("source") == upkeep.SOURCE and not note.startswith(MARK):
        add(db, "gaps", n, "unresolved upkeep record")
    elif f.get("relation") and note.startswith(WORK):
        # Native workstreams consider only roots as entries. A quoted
        # declaration in a challenge is still a challenge, even if valid.
        return
    elif note.startswith((WORK, MARK)):
        db.execute("SAVEPOINT decode")
        try:
            if note.startswith(MARK):
                knowledge(db, event)
            else:
                require(len(note.encode()) <= 65536 and
                        len(text(f["source"]).encode()) + len(text(f["source_revision"]).encode())
                        + len(text(f["basis"]).encode()) <= 8192 and
                        position(f["basis"], event["project"])[1] < n, "invalid workstream source")
                work(db, n, note, position(f["basis"], event["project"])[1])
        except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError,
                OverflowError, sqlite3.ProgrammingError):
            db.execute("ROLLBACK TO decode")
            add(db, "gaps", n, "unresolved or unsupported declaration")
        db.execute("RELEASE decode")
    elif note.startswith("commonbasis:"):
        add(db, "gaps", n, "unknown marker")
    else:
        # Exact identifiers are leads only. No semantic join on similar words.
        tokens = set(note.split()) | {f.get("source"), f.get("source_revision")}
        db.executemany("INSERT INTO mentions VALUES (?,?)", ((n, k) for k in sorted(tokens - {None, ""})))
        route = suggestion(f, ReceiptSet(db, n))
        if route:
            receipt, kind, value = route
            add(db, "suggestions", n, target(db, receipt), kind, value)


class ReceiptSet:
    def __init__(self, db, before):
        self.db, self.before = db, before

    def __contains__(self, rid):
        return self.db.execute("SELECT 1 FROM events WHERE receipt=? AND event<?",
                               (rid, self.before)).fetchone() is not None


def position(pin, project):
    label, source, version, end = pin.split(":")
    require((label, source) == ("at", project) and 0 <= int(version) <= int(end)
            and str(int(version)) == version and str(int(end)) == end, "wrong full cutoff")
    return int(version), int(end)


def pages(host, old, end_pin, *, limit=500):
    """Consume to exhaustion before relying on any prefix, including empty pages."""
    rev, through = position(end_pin, host.project)
    reviewed, event = position(old, host.project) if old else (0, 0)
    require(event <= through and reviewed <= rev, "store moved backwards, verify generation")
    args = ["--at", end_pin] + (["--after", old] if old else [])
    while True:
        page = host.native("changes", "--limit", str(limit), *args)
        rows = page["events"]
        require((page["pin"], page["project"], page["through"], page["revision"],
                 page["after"], page["after_revision"]) ==
                (end_pin, host.project, through, rev, event, reviewed)
                and len(rows) == min(limit, through - event), "missing or changed page")
        for row in rows:
            event += 1
            require(row["event"] == event, "history gap or overlap")
            if row["kind"] == "receipt":
                require(row["project"] == host.project and
                        (row.get("received_under") == reviewed or
                         (reviewed == 0 and row.get("received_under") is None)), "invalid receipt")
            else:
                require(row["kind"] == "publication" and row["change"]["project"] == host.project
                        and row["change"]["base"] == reviewed and row["revision"] == reviewed + 1,
                        "invalid publication")
                reviewed += 1
        require(page["read_through"] == event, "page boundary mismatch")
        token = page["next_cursor"]
        if event == through:
            require(token is None and reviewed == rev, "incomplete end")
            yield rows
            return
        require(token == f"changes:{reviewed}:{event}:{end_pin}", "cursor mismatch")
        yield rows
        args = ["--cursor", token]


def advance(host, db, old, end_pin, chain, cost, expected=None):
    """Commit only a full interval. A page may split one publication set."""
    for rows in pages(host, old, end_pin):
        cost["pages"] += 1
        for row in rows:
            ingest(db, row)
            cost["decoded"] += 1
            chain = digest([chain, row])
            if expected and row["event"] == expected[0]:
                require(chain == expected[1], "earlier history differs, check generation")
    return chain


_meter = ContextVar("projection_meter", default=None)


@contextmanager
def measured(cost):
    """Optional host accounting for the current task, including authorization and lookup."""
    def step():
        cost["validation_steps"] += 1
        return 0

    token = _meter.set(step)
    try:
        yield
    finally:
        _meter.reset(token)


def store(path):
    if not path.exists():
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    require(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
            "expected a private file")
    db = sqlite3.connect(path, isolation_level=None, timeout=30)
    if _meter.get():
        db.set_progress_handler(_meter.get(), 1)
    return db


def config(host):
    v = host.view
    fields(v, "directory project destination actor generation audience grant",
           ("queries", "author", "focus"))
    require((host.project, host.destination) == (v["project"], v["destination"]), "wrong grant")
    root = Path(text(v["directory"]))
    require(root.is_absolute() and root.is_dir() and not root.is_symlink(), "give a private directory")
    if os.name == "posix":
        st = root.stat()
        require(st.st_uid == os.geteuid() and not st.st_mode & 0o077, "use a private directory")
    binding = digest([text(v[k]) for k in ("destination", "project", "actor", "generation",
                                           "audience", "grant")])
    return root, binding


def authorize(host):
    head = host.head()
    require(head["actor"] == host.view["actor"], "wrong account")
    return head["pin"]


@contextmanager
def locked(host, *, release=None):
    """Serialize the host and its read-only subprocess without sharing a connection."""
    root, binding = config(host)
    with closing(store(root / "lock.sqlite")) as lock:
        lock.execute("BEGIN IMMEDIATE")
        pin = authorize(host)
        yield root, binding, pin
        # Withhold results if the host's grant or route changed during a read.
        require(config(host) == (root, binding), "grant changed")
        head = authorize(host)
        if release is not None:
            release["head"] = head


def state(db, binding):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='_state'").fetchone():
        return None
    row, = db.execute("SELECT binding, decoder, pin, chain FROM _state")
    require(row[0] == binding, "grant or generation changed, use a new private directory")
    return row[1:]


def boundary(host, db, pin, cost):
    """Compare the cached last event to the source. Earlier continuity still needs a generation."""
    revision, n = position(pin, host.project)
    if n == 0:
        return
    row = db.execute("SELECT raw FROM events WHERE event=?", (n,)).fetchone()
    require(row, "missing boundary, check generation")
    event = json.loads(row[0])
    prior = revision - (event["kind"] == "publication")
    start = f"at:{host.project}:{prior}:{n-1}"
    before = host.cost["bytes"]
    [actual], = pages(host, start, pin)
    cost["continuity"] += 1
    cost["continuity_bytes"] += host.cost["bytes"] - before
    require(encode(actual) == encode(event), "changed boundary, check generation and rebuild")


def refresh(host, root, binding, head, at, *, verify=None, expected=None):
    """One current file and at most one older prefix. No later rows in a replay worker."""
    decoder = digest([FORMAT, upkeep.DECODER, TABLE])
    at = at or head
    _, end = position(at, host.project)
    _, last = position(head, host.project)
    require(end <= last, "future cutoff")
    path = root / "facts.sqlite"
    with closing(store(path)) as db:
        current = state(db, binding)
        if current:
            _, prev = position(current[1], host.project)
            require(prev <= last, "project rewound, require a new generation")
            if end < prev:
                path = root / "earlier.sqlite"
    cost = dict(pages=0, decoded=0, writes=0, refresh_steps=0, rebuild=False)
    with closing(store(path)) as db:
        past = state(db, binding)
    reset = not past or past[0] != decoder or position(past[1], host.project)[1] > end
    # Never reuse cached facts across decoder versions. The replacement starts
    # empty and atomically takes over only after a verified complete refresh.
    work = path
    if reset:
        # Never reuse the name of an interrupted build or its rollback journal.
        fd, staging = tempfile.mkstemp(dir=root, suffix=".sqlite")
        os.close(fd)
        work = Path(staging)
        cost["rebuild"] = True
    with closing(store(work)) as db:
        def step():
            cost["refresh_steps"] += 1
            return 0

        db.execute("PRAGMA trusted_schema=OFF")
        db.set_progress_handler(step, 1)
        db.execute("BEGIN IMMEDIATE")
        if reset:
            create(db)
            old, chain = None, digest(host.project)
        else:
            _, old, chain = past
            if verify is not None:
                boundary(host, db, old, verify)
        if expected and old and position(old, host.project)[1] == expected[0]:
            require(chain == expected[1], "earlier history differs, check generation")
        chain = advance(host, db, old, at, chain, cost, expected)
        if at != old:
            db.execute("DELETE FROM _state")
            add(db, "_state", binding, decoder, at, chain)
        db.commit()
        cost["writes"] = db.total_changes
    if reset:
        os.replace(work, path)
    return path, chain, decoder, cost
