"""Trusted, one-invocation participation grant and durable note outbox."""
from contextlib import closing, contextmanager
from hashlib import sha256
import hmac
import os
from pathlib import Path
import re
import sqlite3
import sys

import basis
from compare import fields, require, text
from investigate import digest, encode
import projection
import stewardship
import upkeep


def private(name, directory=False):
    path = Path(text(name))
    require(path.is_absolute() and not path.is_symlink(), "private absolute path required")
    st = path.stat()
    require(path.is_dir() if directory else path.is_file() and st.st_nlink == 1, "private file required")
    if os.name == "posix":
        require(st.st_uid == os.geteuid() and not st.st_mode & 0o077, "protect private state")
    return path


def read(name):
    return basis.strict(private(name).read_bytes())


def checksum(path):
    require(path.is_absolute() and path.is_file() and not path.is_symlink(), "fixed executable required")
    result = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


class BuildMismatch(ValueError):
    pass


class Guard:
    """The operator owns the profile, current grants and isolates the subprocess."""
    def __init__(self, path):
        self.path = str(path)
        self.reads = 0
        self.profile = p = self.read(self.path)
        fields(p, "format program client build home backend project destination actor reporter audience grant "
               "permissions generation activity logging secret external",
               ["outbox", "view", "decision", "unattended", "entry"])
        require(type(p["format"]) is int and p["format"] == 1 and
                type(p.get("unattended", False)) is bool, "bad profile")
        if "entry" in p:
            from consultation import validate_entry
            validate_entry(p["entry"])
        for k in p.keys() - {"format", "permissions", "unattended", "entry"}:
            text(p[k])
        require(re.fullmatch("[a-f0-9]{64}", p["secret"]), "use a fresh private key")
        upkeep.strings(p["permissions"])
        self.permissions = set(p["permissions"])
        require({"catalog"} <= self.permissions <=
                {"catalog", "source-context", "sentence", "findings", "full-prefix", "decision", "record"},
                "invalid grant")
        require(("work" in p.get("entry", {})) == self.can("source-context") and
                ("view" in p) == self.can("full-prefix") and
                ("decision" in p) == self.can("decision") and
                (not self.can("decision") or self.can("full-prefix")) and
                (not self.can("record") or self.can("decision")) and
                ("outbox" in p) == bool(self.permissions & {"sentence", "findings", "record"}),
                "inconsistent permissions")
        self.actor = p["actor"]
        self.identity = digest(p)
        # Continuity across an approved client/archive upgrade is explicit:
        # same private key, grantee, audience, endpoint, grant and history.
        self.channel = digest([p[k] for k in ("destination", "project", "actor", "reporter",
                                             "grant", "generation", "audience", "secret")])
        self.possible = False
        self.grant = self.read(p["external"])
        fields(self.grant, "profile until", [k for k in ("view", "decision") if k in p])
        require(self.grant["profile"] == self.identity, "wrong external grant")
        upkeep.instant(self.grant["until"])
        self.view = self.decision = None
        if "view" in p:
            self.view = self.read(p["view"])
            require(all(p[k] == self.view[k] for k in
                        ("actor", "audience", "destination", "project", "grant", "generation")),
                    "wrong private view")
        if "decision" in p:
            self.decision = d = self.read(p["decision"])
            fields(d, "use question owner recipient route source revision authority until",
                   ["registration", "recorder", "returning", "results_through"])
            for k, v in d.items():
                if k == "results_through":
                    upkeep.receipt_id(d["question"])
                    require(type(v) is int and 0 <= v < 2**63, "invalid result count")
                elif k == "returning":
                    import resume
                    resume.validate(v)
                else:
                    text(v)
            upkeep.instant(d["until"])
            if "registration" in d:
                upkeep.receipt_id(d["registration"])
            if self.can("record"):
                require(self.actor in (d["owner"], d.get("recorder")), "no recording grant")
        self.outbox = private(p["outbox"], True) if "outbox" in p else None
        self.host = basis.Host(p["client"], p["backend"], p["project"], p["destination"],
                               reporter=p["reporter"], view=self.view, unattended=p.get("unattended", False))
        self.initial = self.verify()
        if self.view is not None:
            import focus
            root, _ = projection.config(self.host)
            require(self.outbox is None or root.resolve() != self.outbox.resolve(), "separate private roots")
            focus.policy(self.host)

    def read(self, name):
        self.reads += 1
        return read(name)

    def can(self, permission):
        return permission in self.permissions

    def authority(self):
        """Check live inputs as well as the snapshot used by this invocation."""
        p = self.profile
        require(p["activity"] == p["logging"] == "off" and
                os.environ.get("COMMONBASIS_ACTIVITY") == "off" and
                os.environ.get("COMMONBASIS_HOST_LOGGING") == "off" and
                os.environ.get("SIMPLEX_HOME") == p["home"] and Path(p["home"]).is_absolute(),
                "check host policy")
        require(digest(self.read(self.path)) == self.identity == digest(p) and
                digest(self.grant) == digest(self.read(p["external"])) and
                upkeep.clock() < self.grant["until"], "external grant changed or expired")
        for k in ("view", "decision"):
            if k in p:
                require(digest(self.read(p[k])) == self.grant[k] == digest(getattr(self, k)),
                        "authority or definitions changed")
        if self.outbox is not None:
            private(str(self.outbox), True)

    def verify(self, at=None):
        self.authority()
        p = self.profile
        if checksum(Path(sys.argv[0])) != p["program"] or checksum(Path(p["client"])) != p["build"]:
            raise BuildMismatch("unapproved build")
        head = self.host.head()
        require(head["actor"] == self.actor and (at is None or at == head["pin"]), "account or cutoff changed")
        projection.position(head["pin"], p["project"])
        self.authority()
        return head["pin"]

    def seal(self, purpose, body):
        identity = self.channel if purpose == "outbox" else self.identity
        return hmac.digest(bytes.fromhex(self.profile["secret"]), encode([identity, purpose, body]),
                           "sha256").hex()

    def authenticate(self, purpose, body, seal):
        require(hmac.compare_digest(self.seal(purpose, body), text(seal)), "refresh this request")

    @contextmanager
    def journal(self):
        """A process lock covers all transitions. A crash releases it, never the durable intent."""
        require(self.outbox, "no outbox grant")
        with closing(projection.store(self.outbox / "participation-lock.sqlite")) as lock:
            lock.execute("BEGIN IMMEDIATE")
            with closing(projection.store(self.outbox / "participation.sqlite")) as db:
                db.execute("PRAGMA synchronous=EXTRA")
                db.execute("CREATE TABLE IF NOT EXISTS notes("
                           "id TEXT PRIMARY KEY, profile TEXT, content TEXT, body BLOB, seal TEXT, "
                           "state TEXT, UNIQUE(profile,content))")
                db.execute("CREATE TABLE IF NOT EXISTS choices("
                           "id TEXT PRIMARY KEY, profile TEXT, body BLOB)")
                yield db

    def pending(self):
        require(self.outbox, "no outbox grant")
        if not (self.outbox / "participation.sqlite").exists():
            return dict(pending=[])
        with self.journal() as db:
            rows = db.execute("SELECT id,state FROM notes WHERE profile=? AND state IN "
                              "('reserved','possible','conflict') ORDER BY rowid", (self.channel,))
            return dict(pending=[dict(request=k, delivery="unknown" if v == "possible" else v)
                                 for k, v in rows])

    def pending_for(self, finding):
        """Inspect only this channel's exact payload. Dispatch checks again under the same lock."""
        if self.outbox and (self.outbox / "participation.sqlite").exists():
            with self.journal() as db:
                row = db.execute("SELECT id,state FROM notes WHERE profile=? AND content=? AND state IN "
                                 "('reserved','possible','conflict')", (self.channel, digest(finding))).fetchone()
                if row:
                    request, state = row
                    return dict(request=request, delivery="unknown" if state == "possible" else state)

    def close_unattempted(self, request):
        """A new confirmation can supersede only a demonstrably pre-dispatch stop."""
        with self.journal() as db:
            prior = self.reconcile(db, request)
            require(prior["delivery"] == "not_dispatched", "cannot release an attempted note")
            self.verify()
            db.execute("UPDATE notes SET state='closed',content=NULL WHERE id=? AND state='reserved'",
                       (request,))
            return prior

    def reconcile(self, db, request):
        """A quiet or failed receipt read never licenses resubmission."""
        row = db.execute("SELECT body,seal,state FROM notes WHERE id=? AND profile=?",
                         (upkeep.receipt_id(request), self.channel)).fetchone()
        require(row, "unavailable request")
        raw, seal, state = row
        ticket = basis.strict(raw)
        self.authenticate("outbox", ticket, seal)
        require((ticket["request"], ticket["project"], ticket["actor"], ticket["destination"]) ==
                (request, self.host.project, self.actor, self.host.destination), "wrong request")
        require(self.can(ticket["permission"]), "missing original permission")
        if state in ("reserved", "closed"):
            return dict(request=request, delivery="not_dispatched")
        try:
            found = self.host.native("receipt", "--request", request)
            result = basis.receipt_result(found, ticket)
            if found["run"] != ticket["reporter"] or found["client_build"] != ticket["build"]:
                result = dict(request=request, delivery="conflict")
            if result["delivery"] == "received":
                upkeep.receipt_id(result["receipt"])
                require(type(result["event"]) is int and result["event"] > 0, "bad receipt")
                result["finding"] = digest(ticket["finding"])
        except stewardship.INCOMPLETE:
            return dict(request=request, delivery="unknown")
        db.execute("UPDATE notes SET state=? WHERE id=?", (result["delivery"], request))
        return result

    def dispatch(self, finding, at, request, permission):
        """Commit 'possible' *before* calling leave. No automatic or delegated retries."""
        ticket = self.host.ticket(finding, actor=self.actor)
        ticket.update(request=upkeep.receipt_id(request), generation=self.profile["generation"],
                      grant=self.profile["grant"], pin=at, build=self.profile["build"],
                      profile=self.identity, permission=permission)
        with self.journal() as db:
            prior = db.execute("SELECT id FROM notes WHERE profile=? AND content=?",
                               (self.channel, digest(finding))).fetchone()
            if prior:
                return self.reconcile(db, prior[0])
            db.execute("INSERT INTO notes VALUES(?,?,?,?,?,'reserved')",
                       (request, self.channel, digest(finding), encode(ticket), self.seal("outbox", ticket)))
            self.verify(at)
            db.execute("UPDATE notes SET state='possible' WHERE id=?", (request,))
            self.possible = True
            result = self.host.send(ticket)
            if result["delivery"] == "received":
                actual = self.reconcile(db, request)
                if actual["delivery"] == "received" and any(
                        result[k] != actual[k] for k in ("receipt", "event", "reporter")):
                    return dict(request=request, delivery="conflict")
                return actual
            return result
