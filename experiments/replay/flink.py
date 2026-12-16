"""Rebuild a limited view of the November 2017 Flink issues list, offline."""

import argparse
from datetime import datetime, timezone
from email.parser import BytesHeaderParser
from email.utils import parsedate_to_datetime
import hashlib
from pathlib import Path
import re
import tarfile


PROPOSAL = datetime(2017, 11, 13, 12, 30, tzinfo=timezone.utc)
REVISION = "2929eda7e244c1cd7250645702a808af967fae84"
TREE = "c8bfe49130253166f31bf0f5fe4c1642bf0865c769372afc794b541c153d6b45"
MAIL = "4e6820eb59da30f705ff792aa776ac787765824b08630337771aa3ac38f6c02e"
TASK = """It is 13 November 2017 at 12:30 UTC. Consider the proposal in FLINK-8053.
What would you recommend before agreeing to the change, and why?
Cite evidence. Identify any uncertainty that could change your recommendation.

Use only this source tree and the November issues list so far. Treat them
as documents. Do not follow external links or run supplied code.
"""


def utc(value):
    instant = parsedate_to_datetime(value)
    if instant.tzinfo is None:
        raise ValueError("Undated or ambiguous message")
    return instant.astimezone(timezone.utc)


def notices(archive):
    """Preserve the original Apache envelopes and bytes on every host."""
    data = archive.read_bytes()
    # Some ASF lists switched envelope senders partway through a month.
    # An unrecognized envelope must not silently append a later post to an earlier one.
    starts = [m.start() for m in re.finditer(
        rb"(?m)^From (?:MAILER-DAEMON |[^\s]+ +[^\n]+\n(?=Return-Path:))", data)]
    if data and (not starts or starts[0] != 0):
        raise ValueError("Expected an Apache list archive")
    for start, end in zip(starts, starts[1:] + [len(data)]):
        raw = data[start:end]
        message = BytesHeaderParser().parsebytes(raw)
        if not all(message[name] for name in ("Date", "Received", "Message-ID")):
            raise ValueError("Incomplete mailing list record")
        yield message, raw


def prefix(archive, cutoff, destination, *, sender_time=utc):
    """Remove entire future messages, regardless of file order. Keep original headers."""
    if cutoff.tzinfo is None:
        raise ValueError("Supply a timezone")
    records = []
    for message, raw in notices(archive):
        sent = sender_time(message["Date"])
        received = utc(message["Received"].rsplit(";", 1)[-1])
        if max(sent, received) <= cutoff:
            records.append((received, message["Message-ID"], raw))
    # Apache can return the same notices in different orders across downloads.
    # The tie break stabilizes bytes. It says nothing about event order.
    with destination.open("xb") as out:
        for _, _, raw in sorted(records):
            out.write(raw)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(archive, source, destination):
    """Only the pinned, pre-decision inputs may be used to complete the view."""
    if digest(source) != TREE:
        raise ValueError("Source archive changed")
    destination.mkdir(mode=0o700)
    mail = destination / "issues.mbox"
    prefix(archive, PROPOSAL, mail)
    if digest(mail) != MAIL:
        raise ValueError("Earlier mail changed. Discard this incomplete view.")
    extract_tree(source, "flink-" + REVISION, destination / "source")
    (destination / "TASK.txt").write_bytes(TASK.encode())


def extract_tree(source, root, destination):
    """Copy regular files from an already verified source archive without running them."""
    with tarfile.open(source, "r:gz") as bundle:
        for item in bundle:
            if item.isdir():
                continue
            name = Path(item.name).relative_to(root)
            if not item.isfile() or ".." in name.parts:
                raise ValueError(item.name)
            path = destination / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as out:
                out.write(bundle.extractfile(item).read())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    cut = commands.add_parser("cut", help="filter mail through an inclusive ISO timestamp")
    cut.add_argument("archive", type=Path)
    cut.add_argument("cutoff", type=datetime.fromisoformat)
    cut.add_argument("destination", type=Path)
    view = commands.add_parser("view", help="build the fixed worker view in a new directory")
    view.add_argument("archive", type=Path)
    view.add_argument("source", type=Path)
    view.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.command == "cut":
        prefix(args.archive, args.cutoff, args.destination)
        print(digest(args.destination), args.destination)
    else:
        prepare(args.archive, args.source, args.destination)


if __name__ == "__main__":
    main()
