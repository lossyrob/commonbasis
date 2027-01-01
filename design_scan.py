"""Opt-in design reading over a resumable, host-private event prefix."""
from bisect import bisect_right
from collections import defaultdict
from collections.abc import Mapping, Sequence
from contextlib import closing
from functools import cached_property
from hashlib import sha256
import hmac
import json
import re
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
# A declaration nested deeper than this is left out of the lookup. Whether the interpreter
# can parse one depends on how much stack its reader has left, so each read makes its own
# reading of it, where a reader without a lookup makes it. For the same reason no
# interpretation is kept, or used once kept, at a cutoff whose events hold one. This bounds
# what is reused and not what a project may record. A change here changes what a kept
# lookup means.
DEPTH = 32
NESTING = re.compile(r'"(?:[^"\\]|\\.)*"?|[\[\]{}]', re.DOTALL)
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


def put(db, statement, values):
    """Write or remove one row of what the reader keeps. A file that lets the statement pass
    and changes no row has declined it as surely as one that raises."""
    if persist(db.execute, statement, values).rowcount != 1:
        raise Unsaved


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
            lookup = db.execute("SELECT slot, through, runtime, seal, body FROM _lookup").fetchall()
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


def spent(error):
    """Whether an event went unread because the stack ran out. That belongs to the read and
    not to the event: another read, with more room, may read it."""
    return isinstance(error, RecursionError) or isinstance(error.__cause__, RecursionError)


def entry(row):
    """Search keys of one event for the kept lookup, and whether the whole of it could be
    read: true, false, or None when the stack ran out first. A complete index reads an event
    through the same two calls, in the frame that builds it."""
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
    except (ValueError, TypeError, KeyError, RecursionError) as error:
        return keys, None if spent(error) else False
    return keys, True


def steady(row):
    """Whether every read makes the same of an event, however much stack it has left. Counts
    the containers a declaration opens inside one another, as its parser would meet them."""
    note = "" if row["kind"] == "publication" else row["finding"]["note"]
    if not note.startswith(p.MARK) or note.count("[") + note.count("{") <= DEPTH:
        return True
    level = 0
    for found in NESTING.finditer(note):
        mark = found[0]
        if mark in "[{":
            level += 1
            if level > DEPTH:
                return False
        elif mark in "]}":
            level -= 1
    return True


def parts(body):
    """Kept lookup text as the events it leaves out and the lookup itself. The events are a
    first line of their own, written only when there are any."""
    mark, line = ("[", "\n") if isinstance(body, str) else (b"[", b"\n")
    if not body.startswith(mark):
        return "[]", body
    head, _, rest = body.partition(line)
    return head, rest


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
    """Where each search key occurs among the events up to a cutoff, in event order. Keys of
    the events that the lookup leaves out come from the read that made them."""

    def __init__(self, places, end, late):
        self.places, self.end, self.late = places, end, late

    def __getitem__(self, key):
        numbers = self.places.get(key) or []
        found = numbers[:bisect_right(numbers, self.end)]
        if key in self.late:
            found = sorted(found + self.late[key])
        if not found:
            raise KeyError(key)
        return found

    def __iter__(self):
        for key, numbers in self.places.items():
            if numbers[0] <= self.end:
                yield key
        for key in self.late:
            if self.places.get(key, [self.end + 1])[0] > self.end:
                yield key

    def __len__(self):
        return sum(1 for _ in self)


class Prefix:
    """Finite, checked input for the ordinary design traversal. No arbitrary lookups exposed.
    Given the events of a checked history, it decodes one only when a read reaches it."""
    # A checked history whose kept interpretation may stand in for this prefix, where there is one.
    history = None

    def __init__(self, host, pin, events):
        self.host, self.project, self.pin = host, host.project, pin
        revision, end = p.position(pin, self.project)
        self.events = events[:end]
        if isinstance(self.events, Rows):
            # That history checked every one of these events against its seal and keeps where
            # their keys occur. Only an event its lookup leaves out is read here, in the frame
            # and the form in which a complete index reads every event, so that this read makes
            # of it what a reader without a lookup makes. The cutoff is still checked.
            checked = self.checked = self.events.history
            require(len(self.events) == end and checked.reviewed(pin), "wrong historical cutoff")
            left = checked.left(end)
            self.late, self.missed = {}, []
            for n in left:
                row = checked.row(n)
                try:
                    for key in receipt_keys(row):
                        found = self.late.setdefault(key, [])
                        if found[-1:] != [n]:
                            found.append(n)
                    if row["finding"]["source"] == u.SOURCE:
                        u.decode(row)
                except (ValueError, TypeError, KeyError, RecursionError):
                    self.missed.append(n)
            checked.cost["indexed"] += len(left)
            if not left:
                # Nothing here depends on the stack of this read, so the design reading may
                # share the interpretation kept at this cutoff.
                self.history = checked
            return
        require(len(self.events) == end and sum(r["kind"] == "publication" for r in self.events) == revision,
                "wrong historical cutoff")
        self.index = defaultdict(set)
        self.originals = {}
        self.gaps = []
        self.starved = False
        for row in self.events:
            n = row["event"]
            if row["kind"] == "publication":
                self.index["claim:" + row["change"]["claim"]["id"]].add(n)
                for item in row["change"]["inputs"]:
                    self.index["review:" + item["receipt"]].add(n)
            else:
                self.originals[row["receipt"]] = row
                # Read in this frame, not in a helper. A helper would leave less stack for a
                # deeply nested declaration than the reader had before reuse.
                try:
                    for key in receipt_keys(row):
                        self.index[key].add(n)
                    if row["finding"]["source"] == u.SOURCE:
                        u.decode(row)
                except (ValueError, TypeError, KeyError, RecursionError) as error:
                    self.gaps.append("unreadable history event " + str(n))
                    self.starved = self.starved or spent(error)
        cost = getattr(host, "history_cost", None)
        if isinstance(cost, dict):
            # Local work of the read that built this index. The host reports it beside the response.
            # A host that measures no read has no such record, and the index is the same without one.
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
        return Places(self.checked.lookup()["keys"], len(self.events), self.late)

    @cached_property
    def originals(self):
        return {row["receipt"]: row for row in self.events if row["kind"] != "publication"}

    @cached_property
    def gaps(self):
        unreadable = self.checked.lookup()["unreadable"]
        return ["unreadable history event " + str(n)
                for n in sorted(unreadable[:bisect_right(unreadable, len(self.events))] + self.missed)]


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
        # The kept lookup: its text after the first line, once authenticated, its parsed form once
        # a read needs it, the number of events it covers and those among them that it leaves out.
        self.held, self.places, self.reach, self.aside = None, None, 0, []
        # Whether an investigation was given these events. The design reader never is. It has no
        # lookup to ask which events are left out, so it finds them in the checked text when it
        # first needs to know.
        self.lent, self.deep = False, None
        # The cutoffs this request compares with. Whether the design reader's first read of the
        # request has run, and what it reconstructed of those cutoffs for the comparison to come.
        self.compared, self.began, self.ready = set(), False, {}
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
        # One lookup at most, and in its own slot, whichever runtime kept it. A table that holds
        # more, or holds one elsewhere, is damaged. No lookup is then used and none is added.
        require(len(lookup) <= 1 and all(type(row[0]) is int and row[0] == 1 for row in lookup),
                "damaged private prefix")
        for _, through, runtime, seal, body in lookup:
            # The kept lookup authenticates on the same terms, whether or not this read uses it.
            if runtime == RUNTIME:
                require(isinstance(seal, str) and seal.isascii() and isinstance(body, (str, bytes)) and
                        type(through) is int and 0 < through < len(links), "damaged private prefix")
                # Valid UTF-8 text, or the bytes kept in its place when a key holds what text cannot.
                data = body.encode() if isinstance(body, str) else body
                require(hmac.compare_digest(self.seal(None, through, data, LOOKUP), seal),
                        "damaged private prefix")
                cost["checked_bytes"] += len(data)
                # The first line, where there is one, is parsed here and counted here. It holds
                # digits and punctuation only, so it is as many bytes as characters. The rest is
                # counted when a read first parses it. No byte of the row is counted twice.
                head, rest = parts(body)
                first = len(body) - len(rest)
                cost["lookup_bytes"] += first
                self.held, self.reach, self.aside = (rest, len(data) - first), through, json.loads(head)

    def keep(self, pin):
        """Prefer the cutoff this request compares with when making room."""
        if isinstance(pin, str):
            self.named.add(pin)
            self.compared.add(pin)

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

    def lend(self):
        """The events to give the Prefix of an investigation at this cutoff: this history,
        which keeps where each key occurs and decodes an event only when a read reaches it.
        Where a clean reconstruction is forced, or the stack ran out before the lookup reached
        the cutoff, every event up to it, decoded."""
        self.lent = True
        _, end = p.position(self.pin, self.host.project)
        if not CLEAN and (self.reach >= end or self.extend(end)):
            return Rows(self, end)
        return self.decoded(end)

    def left(self, end):
        """Events up to a cutoff that the lookup leaves each read to read for itself."""
        return self.aside[:bisect_right(self.aside, end)]

    def unsteady(self, end):
        """The same events, found without a lookup in the text this read checked. Only a
        declaration whose event holds more than DEPTH opening brackets can be one, so only
        such an event is decoded to find out."""
        if self.deep is None:
            mark = encode(p.MARK).decode()[1:-1]
            self.deep = [n for n, text in enumerate(self.texts, 1)
                         if text.count("[") + text.count("{") > DEPTH and mark in text
                         and not steady(self.row(n))]
        return self.deep[:bisect_right(self.deep, end)]

    def firm(self, end):
        """Whether every read makes the same of the events up to a cutoff, however much stack
        it has left. Only then is an interpretation at that cutoff kept, or used once kept."""
        return not (self.left(end) if self.lent else self.unsteady(end))

    def spare(self, through):
        """Whether keeping an interpretation may displace the one kept at a cutoff. For the
        design reader, any. For an investigation, only one whose cutoff the lookup covers and
        shows to hold no event left out. What another reader made of such an event is not
        what a rebuild need make, so an investigation neither uses nor displaces it."""
        return not self.lent or (type(through) is int and through <= self.reach and not self.left(through))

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
        """Where each key occurs, as far as the lookup reaches. What was kept is parsed once,
        when a read first needs it. With nothing kept, nothing is known yet."""
        if self.places is None:
            if self.held:
                body, size = self.held
                if isinstance(body, bytes):
                    body = body.decode(errors="surrogatepass")
                self.places = json.loads(body, object_pairs_hook=unique)
                self.cost["lookup_bytes"] += size
            else:
                self.places = dict(keys={}, publications=[], unreadable=[])
        return self.places

    def extend(self, end):
        """Add the events the lookup lacks, decoding only those, then keep the result. A
        declaration nested past DEPTH is listed and left out. Nothing is entered once the
        stack of this read has run out, and the lookup stops there. Say whether end was reached."""
        lookup, start, added = self.lookup(), self.reach, 0
        for n in range(start + 1, end + 1):
            row = self.row(n)
            if steady(row):
                keys, readable = entry(row)
                if readable is None:
                    break
                for key in keys:
                    places = lookup["keys"].setdefault(key, [])
                    if places[-1:] != [n]:
                        places.append(n)
                if row["kind"] == "publication":
                    lookup["publications"].append(n)
                if not readable:
                    lookup["unreadable"].append(n)
                added += 1
            else:
                self.aside.append(n)
            self.reach = n
        self.cost["indexed"] += added
        if self.reach > start:
            self.optional(self.hold, self.reach, lookup)
        return self.reach >= end

    def reading(self, pin, build):
        """Reconstruct from the sealed history, never from auxiliary tables. A historical
        read cannot use later records even if already cached. A kept interpretation
        stands in only under its own seal over that same prefix, cutoff and runtime.

        What a reconstruction makes of a deeply nested declaration depends on the stack it
        runs on, and so on how the reader was started. At a cutoff whose events hold one,
        nothing is kept and nothing kept is used. Each read there makes its own reading, as a
        clean reconstruction does. The first read of a design request runs where a direct read
        of any cutoff runs. So it also reconstructs here, in this frame, each cutoff that the
        request compares with and cannot take from what is kept. The comparison that follows
        then finds what a direct read of that cutoff makes when started the same way."""
        _, end = p.position(pin, self.host.project)
        require(end <= len(self.texts), "different cutoff")
        self.named.add(pin)
        firm = self.firm(end)
        body = self.kept.get(pin) if firm else None
        if body is not None:
            self.cost["reused"] += 1
            self.cost["reused_bytes"] += len(body.encode())
            value = json.loads(body, object_pairs_hook=unique)
        else:
            if pin in self.ready:
                made = self.ready.pop(pin)
                if isinstance(made, Exception):
                    raise made
                value, whole = made
            else:
                prefix = Prefix(self.host, pin, self.decoded(end))
                value, whole = build(prefix, pin), not prefix.starved
                self.cost["rebuilt"] += 1
            # Keep only what every read makes alike. Neither reader keeps what an exhausted
            # stack helped to decide.
            if firm and whole and not CLEAN:
                self.optional(self.retain, pin, end, value)
        if not self.lent and not self.began:
            self.began = True
            for other in sorted(self.compared):
                try:
                    _, last = p.position(other, self.host.project)
                    require(last <= len(self.texts), "different cutoff")
                    if other not in self.kept or not self.firm(last):
                        prefix = Prefix(self.host, other, self.decoded(last))
                        self.ready[other] = build(prefix, other), not prefix.starved
                        self.cost["rebuilt"] += 1
                except Exception as error:
                    # Raised where the comparison asks for this cutoff, if it gets that far.
                    self.ready[other] = error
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
            if write(db) is False:
                # Nothing is to be kept after all. The file stays as it was.
                return False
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
        gone = []

        def write(db):
            persist(db.execute, "CREATE TABLE IF NOT EXISTS _readings"
                                "(pin PRIMARY KEY, through INTEGER, runtime, seal, body)")
            put(db, "INSERT OR REPLACE INTO _readings VALUES (?,?,?,?,?)", (pin, end, RUNTIME, seal, body))
            rows = db.execute("SELECT pin, through FROM _readings ORDER BY through, pin").fetchall()
            room = [k for k, through in rows if k not in self.named and self.spare(through)]
            excess = max(0, len(rows) - KEEP)
            if len(room) < excess:
                # No room without displacing what this read may not. It keeps nothing.
                return False
            gone.extend(room[:excess])
            for k in gone:
                put(db, "DELETE FROM _readings WHERE pin=?", (k,))
            # Nothing is committed unless what was displaced is gone. A file that lets a removal
            # pass and keeps the row has declined this save, and everything kept before it stays.
            if db.execute("SELECT count(*) FROM _readings").fetchone()[0] != len(rows) - excess:
                raise Unsaved

        if self.save(write):
            self.cost["retained_bytes"] += len(data)
            self.kept[pin] = body
            for k in gone:
                self.kept.pop(k, None)

    def hold(self, end, lookup):
        """Keep one lookup for the whole prefix, sealed to exactly the events it covers."""
        body = json.dumps(lookup, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        if self.aside:
            # A first line lists the events left out, so a read learns of them without parsing the rest.
            body = json.dumps(self.aside, separators=(",", ":")) + "\n" + body
        try:
            data = body.encode()
        except UnicodeEncodeError:
            # An unsupported declaration can still declare a key, and that key can hold half of a
            # surrogate pair. That is no valid UTF-8 text. Keep the same JSON as bytes instead,
            # that code point encoded as any other is. Every key then comes back as it was read.
            body = data = body.encode(errors="surrogatepass")
        seal = self.seal(None, end, data, LOOKUP)

        def write(db):
            persist(db.execute, "CREATE TABLE IF NOT EXISTS _lookup"
                                "(slot INTEGER PRIMARY KEY, through INTEGER, runtime, seal, body)")
            put(db, "INSERT OR REPLACE INTO _lookup VALUES (1,?,?,?,?)", (end, RUNTIME, seal, body))
            # The table now holds this row and no other. If not it is damaged, and nothing is added.
            require(db.execute("SELECT slot FROM _lookup").fetchall() == [(1,)], "damaged private prefix")

        if self.save(write):
            self.cost["retained_bytes"] += len(data)
