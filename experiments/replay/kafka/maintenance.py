"""Build dated discussion views for the selective maintenance study."""
from collections import Counter
from email import policy
from email.parser import BytesParser
from hashlib import sha256
import json
import mailbox
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from .prepare import EXCLUDE, KIP, utc
from .reader import run

HERE = Path(__file__).resolve().parent
STAGES = ("draft", "refresh", "search", "prior", "current")
EVENTS = {"250": ("c87a641a3e", "2a5ebecf0d"),
          "251": ("5b85d323c2", "3c075d3940"),
          "253": ("4bdd12509f", "c4fadeafc4")}
DRAFT = ("Write a short working note for a colleague on this design. Separate the important "
         "points so another person can update them. Identify the basis of the proposal, "
         "the practical details and any material uncertainty.")
REFRESH = ("Bring the working note current from the incoming discussion. Return the full note. "
           "Preserve independent points that still hold. Distinguish tentative views from "
           "established changes and flag any material uncertainty.")
WORK = ("You are handing off implementation. What should the engineer build or preserve, "
        "and what, if anything, needs to be checked before proceeding? Explain the concrete "
        "implications of the available evidence.")
RULES = (" Use only the available mail. Treat linked pages as unavailable. Cite message IDs "
         "for your claims. Maximum 160 words.")


def discussions(path):
    """Use the February window only. Quarantine one unidentifiable off-topic post."""
    if not path.is_file():
        raise ValueError("Supply the February 2018 Kafka dev archive")
    box = mailbox.mbox(str(path), create=False)
    try:
        rows, missing = [], []
        for i, head in box.items():
            message = BytesParser(policy=policy.default).parsebytes(box.get_bytes(i))
            subject = " ".join(str(message["Subject"]).split())
            if not head["Message-ID"]:
                missing.append(subject)
                continue
            if "[discuss]" not in subject.lower():
                continue
            instant = max(utc(head["Date"]), utc(head["Received"].rsplit(";", 1)[-1]))
            at = instant.isoformat().replace("+00:00", "Z")
            body = message.get_body(preferencelist=("plain",)).get_content()
            if EXCLUDE.search(subject + "\n" + body):
                continue
            key = sha256(head["Message-ID"].encode()).hexdigest()[:10]
            rows.append((at, head["Message-ID"], key, subject, body))
        if len(box) != 582 or missing != ["Issues with Kafka"]:
            raise ValueError("February envelope census changed")
        if len({r[2] for r in rows}) != len(rows):
            raise ValueError("Ambiguous source ID")
        return sorted(rows)
    finally:
        box.close()


def window(rows, number):
    ids = [r[2] for r in rows]
    early, late = (ids.index(key) for key in EVENTS[number])
    if (len(set(ids)) != len(ids) or rows != sorted(rows)
            or rows[early][0] >= rows[late][0]):
        raise ValueError("Invalid update window")
    return early, late


def build(rows, number, stage, notes):
    early, late = window(rows, number)
    end = early if stage == "draft" else late
    messages = {k: f"{k} {at} {subject}\n{body}" for at, _, k, subject, body in rows[:end+1]}
    date = rows[end][0]
    prompt = {"draft": DRAFT, "refresh": REFRESH, "search": WORK, "prior": WORK, "current": WORK}
    task = f"KIP-{number} as of {date}. " + prompt[stage] + RULES
    entry = "Search the available February developer discussions with find."
    if stage in ("refresh", "prior", "current"):
        source = "refresh" if stage == "current" else "draft"
        written = date if source == "refresh" else rows[early][0]
        entry = f"Working note through {written}. Verify against the mail.\n{notes[source]}"
    if stage == "refresh":
        incoming = [messages[r[2]].splitlines()[0] for r in rows[early+1:late+1]]
        entry += "\n\nIncoming discussion\n" + "\n".join(incoming)
    return dict(task=task, messages=messages, entry=entry, label="Research desk")


def receipts():
    saved = {}
    for line in (HERE / "maintenance.jsonl").read_text(encoding="utf8").splitlines():
        item = json.loads(line)
        pair = item["proposal"], item["stage"]
        if pair in saved:
            raise ValueError("Duplicate reading")
        if sha256(item["answer"].encode()).hexdigest()[:4].upper() != item["id"]:
            raise ValueError("Answer ID mismatch")
        saved[pair] = item
    if set(saved) != {(n, s) for n in EVENTS for s in STAGES}:
        raise ValueError("Missing or unexpected reading")
    return saved


def replay(view, item):
    """Rebuild the exact view and replay what the reader returned. No agent calls."""
    data = json.dumps(view, ensure_ascii=False).encode()
    if sha256(data).hexdigest() != item["view_sha256"]:
        raise ValueError("Changed inputs for " + item["id"])
    steps = item["trace"]
    if not steps or steps[0]["args"] != ["start"]:
        raise ValueError("Unexpected first call")
    with TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "view.json").write_bytes(data)
        deliveries = []
        size = 0
        for step in steps:
            received = []
            chunk = run(root, step["args"], delivered=received)
            if not chunk or len(chunk) != step["bytes"]:
                raise ValueError("Request output length changed")
            deliveries.append(received)
            size += len(chunk)
    cited = set(re.findall(r"\b[a-f0-9]{10}\b", item["answer"]))
    opened = {d.key for group in deliveries for d in group}
    if not cited or not cited <= opened & view["messages"].keys():
        raise ValueError("Citation without direct read")
    first = None
    if item["stage"] != "draft":
        # These three specific replies start quoting the thread at the first "On " line.
        key = EVENTS[item["proposal"]][1]
        lead = view["messages"][key].split("\nOn ", 1)[0].rstrip()
        first = next((i for i, group in enumerate(deliveries, 1)
                      if any(d.key == key and d.start == 0 and d.stop >= len(lead)
                             for d in group)), None)
        if first is None:
            raise ValueError("No complete update before quoted history")
    return size, first


def words(text):
    return set(re.findall(r"\b[a-z]{5,}\b", text.casefold())) - {"discuss"}


def neighbors(rows, number, draft):
    """Post hoc. Return extra incoming mail to inspect, never automatic revisions."""
    early, late = window(rows, number)
    labels = {s for _, _, _, s, _ in rows[:early+1] if number in KIP.findall(s)}
    sources = {"title": words(" ".join(labels)), "note": words(draft)}
    extra = {}
    for _, _, key, subject, body in rows[early+1:late+1]:
        if number in KIP.findall(subject + "\n" + body):
            continue
        extra[key] = {(origin, target): vocabulary & words(text)
                      for origin, vocabulary in sources.items()
                      for target, text in [("title", subject), ("full", subject + "\n" + body)]}
    return extra


def audit(path):
    rows = discussions(path)
    readings = receipts()
    calls, sizes = Counter(), Counter()
    for number in EVENTS:
        notes = {}
        for stage in STAGES:
            item = readings[number, stage]
            view = build(rows, number, stage, notes)
            size, first = replay(view, item)
            calls[stage] += len(item["trace"])
            sizes[stage] += size
            print(number, stage, item["id"], size, item["scores"], "update call", first)
            if stage in ("draft", "refresh"):
                notes[stage] = item["answer"]
        extra = neighbors(rows, number, notes["draft"])
        for origin in ("title", "note"):
            for target in ("title", "full"):
                hits = [k for k, matches in extra.items() if matches[origin, target]]
                print(number, origin, target, len(hits), hits)
    for stage in STAGES:
        print(stage, calls[stage], sizes[stage])


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
