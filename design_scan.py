"""Opt-in design reading over a resumable, host-private event prefix."""
from collections import defaultdict
from contextlib import closing
from hashlib import sha256
import hmac
import json
import sqlite3
import sys
import unicodedata
from pathlib import Path
from tempfile import TemporaryDirectory

import basis
from compare import require, unique
from investigate import digest, encode
import projection as p
import stewardship
import upkeep as u


READER = "design-history/1"
# A kept interpretation depends on the sealed prefix, the cutoff, this archive
# and the interpreter. The profile seal already binds the archive and client.
# Word leads follow the interpreter's Unicode tables, so bind the runtime too.
READING = "design-reading/1"
RUNTIME = digest([sys.implementation.name, sys.version, unicodedata.unidata_version])
KEEP = 2
# Local work of one history read. The host reports it beside the response, never in it.
# A response keeps the form and size it has without a kept interpretation.
COSTS = ("decoded", "hashed", "hashed_bytes", "checked_bytes", "rebuilt", "reused", "reused_bytes",
         "retained_bytes", "retained_writes", "unsaved")
# What the private file raises when it declines a write or cannot complete it, as when it is
# locked or full. A malformed file and a misused connection raise other classes.
DECLINED = (sqlite3.OperationalError, sqlite3.IntegrityError, sqlite3.DataError)


class Unsaved(Exception):
    """A step that writes a kept interpretation failed. Nothing the read requires did."""


def persist(step, *args):
    """Take one step that writes a kept interpretation. Its failure fails the save and nothing else."""
    try:
        return step(*args)
    except DECLINED as error:
        raise Unsaved from error


def page(host, old, at):
    # A native page is bounded by event count. Reduce that count if the
    # serialized response exceeds the existing transport bound.
    limit = 500
    while True:
        try:
            return next(p.pages(host, old, at, limit=limit))
        except basis.OversizedResponse:
            if limit == 1:
                raise
            limit //= 2


def advance(guard, at):
    """Commit one checked page. Only a complete prefix can reach the investigator."""
    host = guard.host
    require(guard.can("full-prefix"), "full-prefix retention required")
    local = host.history_cost = dict.fromkeys(COSTS, 0)
    _, end = p.position(at, host.project)
    with p.locked(host) as (root, binding, head), closing(p.store(root / "design.sqlite")) as db:
        _, current = p.position(head, host.project)
        require(end <= current, "unavailable pin")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN IMMEDIATE")
        prior = p.state(db, binding)
        cost = dict(continuity=0, continuity_bytes=0)
        if prior:
            seal, old, chain = prior
            guard.authenticate(READER, [p.FORMAT, binding, old, chain], seal)
            revision, through = p.position(old, host.project)
            require(through <= current, "history rewound, verify generation")
            p.boundary(host, db, old if through <= end else at, cost)
        else:
            p.create(db)
            old, chain = None, digest(host.project)
            revision = through = 0
        start, checkpoint = min(through, end), old
        if through < end:
            try:
                for event in page(host, old, at):
                    p.ingest(db, event)
                    chain = digest([chain, event])
                    revision += event["kind"] == "publication"
                    through = event["event"]
            except stewardship.INCOMPLETE + (sqlite3.Error,):
                db.rollback()
                return dict(through=start, remaining=end-start, added=0, writes=0, failed=True, **cost), None
            checkpoint = f"at:{host.project}:{revision}:{through}"
            seal = guard.seal(READER, [p.FORMAT, binding, checkpoint, chain])
            db.execute("DELETE FROM _state")
            p.add(db, "_state", binding, seal, checkpoint, chain)
        elif not prior:
            # No persistent state is needed for the empty interval.
            db.rollback()
            progress = dict(through=0, remaining=0, added=0, writes=0, **cost)
            return progress, History(guard, root, binding, at, None, [], [chain], [], local)
        guard.authority()
        db.commit()
        progress = dict(through=min(end, through), remaining=max(0, end-through),
                        added=min(through, end)-start, writes=db.total_changes, **cost)
        if through < end:
            return progress, None

        # Check every retained row against the sealed chain on each completed
        # read, including rows after this cutoff. A link hashed the canonical
        # text stored here, so the check decodes nothing. Positions in that
        # verified sequence decide the cutoff. The event column only orders it.
        links, texts = [digest(host.project)], []
        for (raw,) in db.execute("SELECT raw FROM events ORDER BY event"):
            require(isinstance(raw, str), "damaged private prefix")
            body = raw.encode()
            links.append(sha256(b'["' + links[-1].encode() + b'",' + body + b"]").hexdigest())
            local["hashed_bytes"] += len(body)
            if len(texts) < end:
                texts.append(raw)
        require(links[-1] == chain and len(texts) == end, "damaged private prefix")
        local["hashed"] = len(links) - 1
        kept = []
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='_readings'").fetchone():
            kept = db.execute("SELECT pin, through, runtime, seal, body FROM _readings").fetchall()
        return progress, History(guard, root, binding, at, (checkpoint, chain), texts, links, kept, local)


def receipt_keys(row):
    """Design search vocabulary. Separate plain words from declared envelope keys."""
    f = row["finding"]
    note = f["note"]
    yield "receipt:" + row["receipt"]
    if f["source"]:
        yield "source:" + f["source"]
    if f["relation"]:
        yield "reply:" + next(iter(f["relation"].values()))
    if note.startswith(p.MARK):
        obj = json.loads(note[len(p.MARK):], object_pairs_hook=unique)
        require(isinstance(obj, dict) and isinstance(obj.get("keys"), list), "unknown envelope")
        for key in obj["keys"]:
            yield "term:" + key
    elif not note.startswith(p.WORK):
        for word in u.words(note + " " + (f["source"] or "")):
            yield "word:" + word
        if not note.startswith("commonbasis:") and f["source"] != u.SOURCE:
            for token in set(note.split()) | {f["source"], f["source_revision"]}:
                if token and len(token) == 64:
                    yield "mention:" + token


class Prefix:
    """Finite, checked input for the ordinary design traversal. No arbitrary lookups exposed."""

    def __init__(self, host, pin, events):
        self.host, self.project, self.pin = host, host.project, pin
        revision, end = p.position(pin, self.project)
        self.events = events[:end]
        require(len(self.events) == end and sum(r["kind"] == "publication" for r in self.events) == revision,
                "wrong historical cutoff")
        self.index = defaultdict(set)
        self.originals = {}
        self.gaps = []
        for row in self.events:
            n = row["event"]
            if row["kind"] == "publication":
                self.index["claim:" + row["change"]["claim"]["id"]].add(n)
                for item in row["change"]["inputs"]:
                    self.index["review:" + item["receipt"]].add(n)
            else:
                self.originals[row["receipt"]] = row
                try:
                    for key in receipt_keys(row):
                        self.index[key].add(n)
                    if row["finding"]["source"] == u.SOURCE:
                        u.decode(row)
                except (ValueError, TypeError, KeyError, RecursionError):
                    self.gaps.append("unreadable history event " + str(n))

    def read(self, at, keys=(), *, follow=False):
        require(at == self.pin, "different cutoff")
        todo, seen = set(keys), set()
        found = set()
        while todo:
            key = todo.pop()
            if key in seen:
                continue
            seen.add(key)
            for n in self.index.get(key, ()):
                if n in found:
                    continue
                found.add(n)
                row = self.events[n-1]
                if follow and row["kind"] == "receipt":
                    rid = row["receipt"]
                    todo.update(("reply:" + rid, "review:" + rid))
                    rel = row["finding"]["relation"]
                    if rel:
                        todo.add("receipt:" + next(iter(rel.values())))
        result = dict(reports=[], history=[])
        for n in sorted(found):
            row = dict(self.events[n-1])
            result["reports" if row.pop("kind") == "receipt" else "history"].append(row)
        return result

    def trace(self, seeds):
        audit = dict(rounds=[], errors=[], digests={})
        gaps = list(self.gaps)
        rows, pubs = u.collect(self, self.pin, seeds, gaps, audit, prefix=True)
        result = u.describe(self.pin, None, None, rows, pubs, gaps, audit)
        for row in result["records"]:
            row["digest"] = audit["digests"][row["receipt"]]
        return result


class _Work:
    """Read a proposal only at the exact cutoff supplied by the checked project reader."""

    def __init__(self, host, pin):
        self.host, self.pin = host, pin

    def read(self, at, *, proposal, projection=None):
        require(at == self.pin, "different cutoff")
        # The bounded catalog could fail on unrelated unindexed events.
        # Use the ordinary whole-project validators at the same cutoff.
        if projection is None:
            return self.host.native("workstream", "--event", str(proposal), "--at", at)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "projection.json"
            path.write_bytes(encode(projection))
            return self.host.native("reconcile", str(path), "--at", at)


class History(_Work):
    """A complete private prefix whose stored text matched the seal in this read."""

    def __init__(self, guard, root, binding, pin, sealed, texts, links, kept, cost):
        self.guard, self.host, self.root, self.binding = guard, guard.host, root, binding
        self.pin, self.sealed, self.texts, self.links = pin, sealed, texts, links
        self.cost, self.events, self.named, self.kept = cost, [], {pin}, {}
        for at, through, runtime, seal, body in kept:
            # Every kept interpretation must authenticate, needed or not, before
            # one is used or replaced. One from another runtime is rebuilt on demand.
            if runtime == RUNTIME:
                require(all(isinstance(v, str) for v in (at, seal, body)) and seal.isascii() and
                        type(through) is int and 0 < through < len(links), "damaged private prefix")
                data = body.encode()
                require(hmac.compare_digest(self.seal(at, through, data), seal), "damaged private prefix")
                cost["checked_bytes"] += len(data)
                self.kept[at] = body

    def keep(self, pin):
        """Prefer the cutoff this request compares with when making room."""
        if isinstance(pin, str):
            self.named.add(pin)

    def decoded(self, end):
        """Input for a clean reconstruction. Decode an event once, and only to rebuild."""
        for n in range(len(self.events) + 1, end + 1):
            row = json.loads(self.texts[n-1], object_pairs_hook=unique)
            require(row["event"] == n, "damaged private prefix")
            self.events.append(row)
            self.cost["decoded"] += 1
        return self.events

    def original(self, card):
        """The stored event behind a reached card, from text checked in this read."""
        n = card["event"]
        require(type(n) is int and 0 < n <= len(self.texts), "damaged private prefix")
        if n <= len(self.events):
            row = self.events[n-1]
        else:
            row = json.loads(self.texts[n-1], object_pairs_hook=unique)
            self.cost["decoded"] += 1
        require(row["kind"] == "receipt" and (row["event"], row["receipt"]) == (n, card["receipt"]),
                "damaged private prefix")
        return row

    def seal(self, pin, end, data):
        return self.guard.seal(READING, [p.FORMAT, self.binding, pin, self.links[end],
                                      sha256(data).hexdigest(), RUNTIME])

    def reading(self, pin, build):
        """Reconstruct from the sealed history, never from auxiliary tables. A historical
        read cannot use later records even if already cached. A kept interpretation
        stands in only under its own seal over that same prefix, cutoff and runtime."""
        _, end = p.position(pin, self.host.project)
        require(end <= len(self.texts), "different cutoff")
        self.named.add(pin)
        body = self.kept.get(pin)
        if body is not None:
            self.cost["reused"] += 1
            self.cost["reused_bytes"] += len(body.encode())
            return json.loads(body, object_pairs_hook=unique)
        value = build(Prefix(self.host, pin, self.decoded(end)), pin)
        self.cost["rebuilt"] += 1
        try:
            self.retain(pin, end, value)
        except Unsaved:
            # Keeping is optional, and only keeping. The answer rests on history this read
            # already checked, so it stands once the view and authority checks of a save
            # pass. This interpretation is not kept. The next read at its cutoff rebuilds.
            require(p.config(self.host) == (self.root, self.binding), "grant changed")
            self.guard.authority()
            self.cost["unsaved"] += 1
        return value

    def retain(self, pin, end, value):
        """Save before the caller adds sources, selections or gaps of its own."""
        if not end:
            return
        # Keep insertion order. An idea read lists cards in event order.
        body = json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        data = body.encode()
        seal = self.seal(pin, end, data)
        # Only the steps that write can fail the save alone. The checkpoint and the kept
        # rows are still read as required, and a changed grant or view still refuses.
        with closing(persist(p.store, self.root / "design.sqlite")) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            persist(db.execute, "BEGIN IMMEDIATE")
            # Another reader may have moved the checkpoint since this read checked
            # it. Save nothing then. The next read rebuilds and says so.
            current = p.state(db, self.binding)
            if current is None or tuple(current[1:]) != self.sealed:
                return
            persist(db.execute, "CREATE TABLE IF NOT EXISTS _readings"
                                "(pin PRIMARY KEY, through INTEGER, runtime, seal, body)")
            persist(db.execute, "INSERT OR REPLACE INTO _readings VALUES (?,?,?,?,?)",
                    (pin, end, RUNTIME, seal, body))
            rows = [k for k, in db.execute("SELECT pin FROM _readings ORDER BY through, pin")]
            for k in [k for k in rows if k not in self.named][:max(0, len(rows) - KEEP)]:
                persist(db.execute, "DELETE FROM _readings WHERE pin=?", (k,))
                self.kept.pop(k, None)
            # A revoked or redirected request leaves nothing behind.
            require(p.config(self.host) == (self.root, self.binding), "grant changed")
            self.guard.authority()
            persist(db.commit)
            self.cost["retained_writes"] += db.total_changes
        self.cost["retained_bytes"] += len(data)
        self.kept[pin] = body
