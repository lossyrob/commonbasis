"""Operator-only proposal and separate approval of a packed participant route."""
import argparse
import os
from pathlib import Path
import secrets
import subprocess
import sys

import basis
from compare import fields, require, text
from consultation import validate_entry
from investigate import digest, encode
from participate_guard import checksum, private, read
from stewardship import INCOMPLETE
import upkeep


REQUIRED = "client backend home project destination actor reporter audience grant generation"
OPTIONAL = ["unattended", "view", "decision", "permissions", "entry"]
POLICY = dict(COMMONBASIS_ACTIVITY="off", COMMONBASIS_HOST_LOGGING="off")


def write(path, value):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
        stream.write(encode(value))
        stream.flush()
        os.fsync(stream.fileno())


def check(profile, until, *, creating=False):
    p = profile
    for k in REQUIRED.split():
        text(p[k])
    require(p["activity"] == p["logging"] == "off" and
            all(os.environ.get(k) == v for k, v in POLICY.items()) and
            os.environ.get("SIMPLEX_HOME") == p["home"] and Path(p["home"]).is_absolute(),
            "verify native home and logging")
    require(type(p.get("unattended", False)) is bool, "check unattended")
    upkeep.instant(until)
    require(upkeep.clock() < until, "expired grant")
    upkeep.strings(p["permissions"])
    permissions = set(p["permissions"])
    require({"catalog"} <= permissions <=
            {"catalog", "source-context", "sentence", "findings", "full-prefix", "decision", "record"}
            and ("work" in p.get("entry", {})) == ("source-context" in permissions)
            and ("view" in p) == ("full-prefix" in permissions)
            and ("decision" in p) == ("decision" in permissions)
            and ("decision" not in permissions or "view" in p)
            and ("record" not in permissions or "decision" in p)
            and ("outbox" in p) == bool(permissions & {"sentence", "findings", "record"}), "inconsistent grant")
    if "entry" in p:
        validate_entry(p["entry"])
    if "outbox" in p and not creating:
        private(p["outbox"], True)
    require(checksum(Path(sys.argv[0])) == p["program"] and checksum(Path(p["client"])) == p["build"],
            "changed executable")
    grant = dict(profile=digest(p), until=until)
    for key in ("view", "decision"):
        if key in p:
            grant[key] = digest(read(p[key]))
    return grant


def previous(path):
    """Retain an approved channel without executing the former program or minting a new key."""
    p = read(path)
    auth = read(p["external"])
    require(auth["profile"] == digest(p), "old grant unavailable")
    return p, auth


def proposal(path, request, upgrade):
    require(path.is_absolute() and path.name not in ("approval.json", "proposal.json", "outbox"),
            "use an absolute path in a new directory")
    if upgrade:
        fields(request, "client")
        old, auth = previous(upgrade)
        p = dict(old, client=request["client"])
        until = auth["until"]
    else:
        fields(request, REQUIRED + " until", OPTIONAL)
        p = dict(request)
        until = p.pop("until")
        p.setdefault("permissions", ["catalog"])
        p.update(format=1, secret=secrets.token_hex(32), activity="off", logging="off")
        if set(p["permissions"]) & {"sentence", "findings", "record"}:
            p["outbox"] = str(path.parent / "outbox")
    p.update(program=checksum(Path(sys.argv[0])), build=checksum(Path(text(p["client"]))),
             external=str(path.parent / "approval.json"))
    grant = check(p, until, creating=not upgrade)
    if upgrade:
        require(auth == dict(grant, profile=digest(old)), "changed grant or definitions")
    path.parent.mkdir(mode=0o700)
    if not upgrade and "outbox" in p:
        Path(p["outbox"]).mkdir(mode=0o700)
    write(path, p)
    write(path.parent / "proposal.json", dict(grant=grant, upgrade=upgrade))
    return inspect(path)


def inspect(path):
    private(str(path.parent), True)
    p = read(str(path))
    draft = read(str(path.parent / "proposal.json"))
    grant, prior = draft["grant"], draft["upgrade"]
    require(check(p, grant["until"]) == grant and p["external"] == str(path.parent / "approval.json"),
            "review inputs again")
    if prior:
        old, auth = previous(prior)
        require(auth == dict(grant, profile=digest(old)) and
                p == dict(old, **{k: p[k] for k in ("program", "client", "build", "external")}),
                "channel or former grant changed")
    # Return only operator-reviewed fields. Never serialize private keys or view/decision contents.
    shown = {k: p[k] for k in REQUIRED.split() + OPTIONAL +
             ["program", "build", "activity", "logging", "outbox"] if k in p}
    summary = dict(path=str(path), profile=shown, grant=grant, upgrade=prior,
                   access="Project catalog including linked reports and review history",
                   retention=dict(whole_prefix="view" in p, private_journal="outbox" in p,
                                  private_choices="record" in p["permissions"]))
    if "work" in p.get("entry", {}):
        summary["access"] += (" and native source context, including project-wide thread reads and margin "
                              "previews for the approved repository and history")
    return dict(summary, approve=digest(summary))


def authorize(path, token):
    result = inspect(path)
    require(result["approve"] == token, "changed proposal")
    write(path.parent / "approval.json", result["grant"])
    return dict(authorized=token, next="Validate, register and exercise in the isolated host.")


def exercise(guard, registration, *, history=False):
    """Send a harmless choice through the actual registered argv and environment."""
    def send(command):
        run = subprocess.run(registration["argv"], env=dict(os.environ, **registration["env"]),
                             input=encode(command), capture_output=True, timeout=180)
        require(not run.returncode and not run.stderr, "exercise failed")
        answer = basis.strict(run.stdout)
        require(answer["at"] == guard.initial, "changed exercise")
        return answer

    answer = send(dict(op="consult", question="What should we check before a design change?"))
    require(answer["entry_version"] == digest(guard.profile.get("entry", {})) and answer["reads"],
            "incomplete exercise")
    if history:
        require(guard.can("full-prefix"), "verify private history retention")
        step, = [r for r in answer["reads"] if r.get("history")]
        page = send(step)
        progress = page["progress"]
        require(progress["remaining"] == 0 or page["hold"] and page["next"] == step, "check continuation")
        return dict(exercised=True, at=guard.verify(guard.initial), progress=progress, gaps=page["gaps"],
                    next=page["next"] if progress["remaining"] else None,
                    scope="One registered history read only. Inspect coverage and isolation separately.")
    # Head metadata alone cannot show the registered tool can read catalog records.
    literal = next((r for r in answer["reads"] if r["op"] == "locate"),
                   dict(op="locate", source="commonbasis/participant-exercise", at=guard.initial))
    page = send(literal)
    require(page["total"] is not None and not page["gaps"], "incomplete lookup")
    return dict(exercised=True, at=guard.verify(guard.initial), entry_version=answer["entry_version"],
                gaps=answer["gaps"], matches=page["total"],
                scope="Registered read only. Verify actual host isolation separately.")


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--profile", required=True, type=Path)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--upgrade", metavar="OLD_PROFILE")
    options.add_argument("--authorize", metavar="APPROVED_DIGEST")
    options.add_argument("--inspect", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.authorize is not None:
            result = authorize(args.profile, args.authorize)
        elif args.inspect:
            result = inspect(args.profile)
        else:
            data = basis.strict(sys.stdin.buffer.read(basis.CAP + 1))
            result = proposal(args.profile, data, args.upgrade)
    except INCOMPLETE:
        parser.exit(1, "Setup incomplete. Check private inputs, fresh directory, logging, approval and expiry.\n")
    sys.stdout.buffer.write(encode(result) + b"\n")
