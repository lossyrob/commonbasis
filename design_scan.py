"""Opt-in design reading over a resumable, host-private event prefix."""
from bisect import bisect_right
from collections import defaultdict
from collections.abc import Mapping, Sequence
from contextlib import closing
from functools import cached_property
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
# A kept lookup records where each search key occurs in the sealed prefix. It depends on
# that prefix, this archive and the interpreter, and on no cutoff and no request.
LOOKUP = "design-lookup/1"
RUNTIME = digest([sys.implementation.name, sys.version, unicodedata.unidata_version])
KEEP = 2
# A paired check sets this to reconstruct every history read from the checked events alone.
# Nothing kept is then loaded, used or saved. No request, profile or environment sets it.
CLEAN = False
# Local work of one history read. The host reports it beside the response, never in it.
# A response keeps the form and size it has without a kept interpretation or lookup.
COSTS = ("decoded", "hashed", "hashed_bytes", "checked_bytes", "rebuilt", "reused", "reused_bytes",
         "retained_bytes", "retained_writes", "unsaved", "indexed", "lookup_bytes")
# What the private file raises when it declines a write or cannot complete it, as when it is
# locked or full. A malformed file and a misused connection raise other classes.
DECLINED = (sqlite3.OperationalError, sqlite3.IntegrityError, sqlite3.DataError)


class Unsaved(Exception):
    """A step that writes what the reader keeps failed. Nothing the read requires did."""


def persist(step, *args):
    """Take one step that writes what the reader keeps. Its failure fails the save and nothing else."""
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
        # A clean reconstruction loads nothing kept, so it can neither use nor replace it.
        tables = set() if CLEAN else {name for name, in
                                      db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        kept, lookup = [], []
        if "_readings" in tables:
            kept = db.execute("SELECT pin, through, runtime, seal, body FROM _readings").fetchall()
        if "_lookup" in tables:
            lookup = db.execute("SELECT through, runtime, seal, body FROM _lookup").fetchall()
        return progress, History(guard, root, binding, at, (checkpoint, chain), texts, links, kept, local,
                                 lookup)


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


def entry(row):
    """Search keys of one event, and whether the whole of it could be read. The complete
    index and the kept lookup both take an event's keys from here, so they cannot differ."""
    if row["kind"] == "publication":
        change = row["change"]
        return (["claim:" + change["claim"]["id"]] +
                ["review:" + item["receipt"] for item in change["inputs"]]), True
    keys = []
    try:
        for key in receipt_keys(row):
            keys.append(key)
        if row["finding"]["source"] == u.SOURCE:
            u.decode(row)
    except (ValueError, TypeError, KeyError, RecursionError):
        return keys, False
    return keys, True


class Rows(Sequence):
    """The events of a checked history up to a cutoff, in order. One is decoded when first
    used, from text that history checked against its seal in this read."""

    def __init__(self, history, end):
        self.history, self.end = history, end

    def __len__(self):
        return self.end

    def __getitem__(self, at):
        if isinstance(at, slice):
            start, stop, step = at.indices(self.end)
            if (start, step) == (0, 1):
                # An earlier cutoff of the same history. Still nothing is decoded.
                return Rows(self.history, stop)
            return [self.history.row(n + 1) for n in range(start, stop, step)]
        if at < 0:
            at += self.end
        if not 0 <= at < self.end:
            raise IndexError("event outside this prefix")
        return self.history.row(at + 1)


class Places(Mapping):
    """Where each search key occurs among the events up to a cutoff, in event order."""

    def __init__(self, places, end):
        self.places, self.end = places, end

    def __getitem__(self, key):
        numbers = self.places[key]
        found = numbers[:bisect_right(numbers, self.end)]
        if not found:
            raise KeyError(key)
        return found

    def __iter__(self):
        return (key for key, numbers in self.places.items() if numbers[0] <= self.end)

    def __len__(self):
        return sum(numbers[0] <= self.end for numbers in self.places.values())


class Prefix:
    """Finite, checked input for the ordinary design traversal. No arbitrary lookups exposed.
    Given the events of a checked history, it decodes one only when a read reaches it."""
    history = None

    def __init__(self, host, pin, events):
        self.host, self.project, self.pin = host, host.project, pin
        revision, end = p.position(pin, self.project)
        self.events = events[:end]
        if isinstance(self.events, Rows):
            # That history checked every one of these events against its seal and keeps where
            # their keys occur. Nothing is decoded or indexed here. The cutoff is still checked.
            self.history = self.events.history
            require(len(self.events) == end and self.history.reviewed(pin), "wrong historical cutoff")
            return
        require(len(self.events) == end and sum(r["kind"] == "publication" for r in self.events) == revision,
                "wrong historical cutoff")
        self.index = defaultdict(set)
        self.originals = {}
        self.gaps = []
        for row in self.events:
            n = row["event"]
            if row["kind"] != "publication":
                self.originals[row["receipt"]] = row
            keys, readable = entry(row)
            for key in keys:
                self.index[key].add(n)
            if not readable:
                self.gaps.append("unreadable history event " + str(n))
        cost = getattr(host, "history_cost", None)
        if cost is not None:
            # Local work of the read that built this index. The host reports it beside the response.
            cost["indexed"] += end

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

    # Over a checked history the three names below load when a read first asks for them.
    # Given a list of events they are filled in at once, and these never run.

    @cached_property
    def index(self):
        return Places(self.history.lookup()["keys"], len(self.events))

    @cached_property
    def originals(self):
        return {row["receipt"]: row for row in self.events if row["kind"] != "publication"}

    @cached_property
    def gaps(self):
        unreadable = self.history.lookup()["unreadable"]
        return ["unreadable history event " + str(n)
                for n in unreadable[:bisect_right(unreadable, len(self.events))]]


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

    def __init__(self, guard, root, binding, pin, sealed, texts, links, kept, cost, lookup=()):
        self.guard, self.host, self.root, self.binding = guard, guard.host, root, binding
        self.pin, self.sealed, self.texts, self.links = pin, sealed, texts, links
        self.cost, self.loaded, self.named, self.kept = cost, {}, {pin}, {}
        # The kept lookup: its text once authenticated, its parsed form once a read needs it,
        # and the number of events it covers.
        self.held, self.places, self.reach = None, None, 0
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
        require(len(lookup) <= 1, "damaged private prefix")
        for through, runtime, seal, body in lookup:
            # The kept lookup authenticates on the same terms, whether or not this read uses it.
            if runtime == RUNTIME:
                require(all(isinstance(v, str) for v in (seal, body)) and seal.isascii() and
                        type(through) is int and 0 < through < len(links), "damaged private prefix")
                data = body.encode()
                require(hmac.compare_digest(self.seal(None, through, data, LOOKUP), seal),
                        "damaged private prefix")
                cost["checked_bytes"] += len(data)
                self.held, self.reach = (body, len(data)), through

    def keep(self, pin):
        """Prefer the cutoff this request compares with when making room."""
        if isinstance(pin, str):
            self.named.add(pin)

    def row(self, n):
        """One stored event, decoded once in this read from text checked against the seal."""
        row = self.loaded.get(n)
        if row is None:
            row = json.loads(self.texts[n-1], object_pairs_hook=unique)
            require(row["event"] == n, "damaged private prefix")
            self.loaded[n] = row
            self.cost["decoded"] += 1
        return row

    def decoded(self, end):
        """Input for a clean reconstruction: every event up to a cutoff."""
        return [self.row(n) for n in range(1, end + 1)]

    def original(self, card):
        """The stored event behind a reached card, from text checked in this read."""
        n = card["event"]
        require(type(n) is int and 0 < n <= len(self.texts), "damaged private prefix")
        row = self.row(n)
        require(row["kind"] == "receipt" and row["receipt"] == card["receipt"], "damaged private prefix")
        return row

    def seal(self, pin, end, data, purpose=READING):
        # The kept lookup has no cutoff of its own. Its purpose keeps its seal apart.
        return self.guard.seal(purpose, [p.FORMAT, self.binding, pin, self.links[end],
                                         sha256(data).hexdigest(), RUNTIME])

    def prefix(self):
        """Checked input for an investigation at this cutoff. Where each key occurs is kept once
        for the whole sealed prefix, so a read decodes only the events it reaches."""
        _, end = p.position(self.pin, self.host.project)
        if CLEAN:
            return Prefix(self.host, self.pin, self.decoded(end))
        if self.reach < end:
            self.extend(end)
        return Prefix(self.host, self.pin, Rows(self, end))

    def reviewed(self, pin):
        """Whether a cutoff names the publications among its own events, as a prefix requires."""
        revision, end = p.position(pin, self.host.project)
        if end in (0, len(self.links) - 1):
            # No event precedes the first. At the last one the sealed checkpoint counted
            # every retained publication as its page was committed.
            return not end or pin == self.sealed[0]
        if pin in self.kept:
            # An interpretation kept at this cutoff was built from a prefix that passed this check.
            return True
        return bisect_right(self.lookup()["publications"], end) == revision

    def lookup(self):
        """Where each key occurs, as far as the lookup reaches. The kept text is parsed once,
        when a read first needs it. With nothing kept, nothing is known yet."""
        if self.places is None:
            if self.held:
                body, size = self.held
                self.places = json.loads(body, object_pairs_hook=unique)
                self.cost["lookup_bytes"] += size
            else:
                self.places = dict(keys={}, publications=[], unreadable=[])
        return self.places

    def extend(self, end):
        """Add the events the lookup lacks, decoding only those, then keep the result."""
        lookup = self.lookup()
        for n in range(self.reach + 1, end + 1):
            row = self.row(n)
            keys, readable = entry(row)
            for key in keys:
                places = lookup["keys"].setdefault(key, [])
                if places[-1:] != [n]:
                    places.append(n)
            if row["kind"] == "publication":
                lookup["publications"].append(n)
            if not readable:
                lookup["unreadable"].append(n)
        self.cost["indexed"] += end - self.reach
        self.reach = end
        self.optional(self.hold, end, lookup)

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
        if not CLEAN:
            self.optional(self.retain, pin, end, value)
        return value

    def optional(self, save, *args):
        """Keeping is optional, and only keeping. The answer rests on history this read
        already checked, so it stands once the view and authority checks of a save pass.
        What could not be saved is not kept. The next read that needs it rebuilds."""
        try:
            save(*args)
        except Unsaved:
            require(p.config(self.host) == (self.root, self.binding), "grant changed")
            self.guard.authority()
            self.cost["unsaved"] += 1

    def save(self, write):
        """Commit what this read keeps. Only the steps that write can fail the save alone. The
        checkpoint is still read as required, and a changed grant or view still refuses."""
        with closing(persist(p.store, self.root / "design.sqlite")) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            persist(db.execute, "BEGIN IMMEDIATE")
            # Another reader may have moved the checkpoint since this read checked
            # it. Save nothing then. The next read rebuilds and says so.
            current = p.state(db, self.binding)
            if current is None or tuple(current[1:]) != self.sealed:
                return False
            write(db)
            # A revoked or redirected request leaves nothing behind.
            require(p.config(self.host) == (self.root, self.binding), "grant changed")
            self.guard.authority()
            persist(db.commit)
            self.cost["retained_writes"] += db.total_changes
        return True

    def retain(self, pin, end, value):
        """Save before the caller adds sources, selections or gaps of its own."""
        if not end:
            return
        # Keep insertion order. An idea read lists cards in event order.
        body = json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        data = body.encode()
        seal = self.seal(pin, end, data)

        def write(db):
            persist(db.execute, "CREATE TABLE IF NOT EXISTS _readings"
                                "(pin PRIMARY KEY, through INTEGER, runtime, seal, body)")
            persist(db.execute, "INSERT OR REPLACE INTO _readings VALUES (?,?,?,?,?)",
                    (pin, end, RUNTIME, seal, body))
            rows = [k for k, in db.execute("SELECT pin FROM _readings ORDER BY through, pin")]
            for k in [k for k in rows if k not in self.named][:max(0, len(rows) - KEEP)]:
                persist(db.execute, "DELETE FROM _readings WHERE pin=?", (k,))
                self.kept.pop(k, None)

        if self.save(write):
            self.cost["retained_bytes"] += len(data)
            self.kept[pin] = body

    def hold(self, end, lookup):
        """Keep one lookup for the whole prefix, sealed to exactly the events it covers."""
        body = json.dumps(lookup, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        data = body.encode()
        seal = self.seal(None, end, data, LOOKUP)

        def write(db):
            persist(db.execute, "CREATE TABLE IF NOT EXISTS _lookup"
                                "(slot INTEGER PRIMARY KEY, through INTEGER, runtime, seal, body)")
            persist(db.execute, "INSERT OR REPLACE INTO _lookup VALUES (1,?,?,?,?)",
                    (end, RUNTIME, seal, body))

        if self.save(write):
            self.cost["retained_bytes"] += len(data)
