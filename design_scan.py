"""Opt-in design reading over a resumable, host-private event prefix."""
from collections import defaultdict
from contextlib import closing
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import basis
from compare import require, unique
from investigate import digest, encode
import projection as p
import stewardship
import upkeep as u


READER = "design-history/1"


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
        start = min(through, end)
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
            return dict(through=0, remaining=0, added=0, writes=0, **cost), []
        guard.authority()
        db.commit()
        progress = dict(through=min(end, through), remaining=max(0, end-through),
                        added=min(through, end)-start, writes=db.total_changes, **cost)
        if through < end:
            return progress, None

        # Reconstruct from the sealed history, never from secondary tables.
        # A historical read cannot use later records even if already cached.
        events = []
        checked = digest(host.project)
        for (raw,) in db.execute("SELECT raw FROM events ORDER BY event"):
            event = json.loads(raw, object_pairs_hook=unique)
            checked = digest([checked, event])
            if event["event"] <= end:
                events.append(event)
        require(checked == chain and len(events) == end, "damaged private prefix")
        return progress, events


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

    def read(self, at, keys=(), *, follow=False, proposal=None, projection=None):
        require(at == self.pin, "different cutoff")
        if proposal is not None:
            # The bounded catalog could fail on unrelated unindexed events.
            # Use the ordinary whole-project validators at the same cutoff.
            if projection is None:
                return self.host.native("workstream", "--event", str(proposal), "--at", at)
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / "projection.json"
                path.write_bytes(encode(projection))
                return self.host.native("reconcile", str(path), "--at", at)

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
