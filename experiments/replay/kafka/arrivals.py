"""Reconstruct the dated issue handoffs from public Kafka developer mail."""
from email import policy
from email.parser import BytesParser
from hashlib import sha256
import json
import mailbox
from pathlib import Path
import re

from .prepare import EXCLUDE, utc

HERE = Path(__file__).resolve().parent
CASES = {"6783": ("e530084c78", "90a1b9d0a9"),
         "6838": ("ae9fe5942e", "0745873653"),
         "6884": ("5d81f75015", "2c6a663e12")}
TITLE = re.compile(r"^\[jira\] \[\w+\] \(KAFKA-(\d+)\) (.+)$")
DRAFT = ("Write a dated working note for future use on this issue. State the goal or "
         "reported problem, the evidence and the important uncertainty. Maximum 110 words.")
TASK = ("You are taking over this issue today. Hand off a concrete implementation plan to "
        "an engineer. What should they do next, what should they preserve or verify, and why? "
        "Distinguish reports, proposals and established results. Maximum 180 words.")
RULES = (" Cite the ten-character message IDs for your claims. Use only the available issue "
         "mail. Linked pages, code and attachments are unavailable.")


def issues(root):
    rows = []
    for month in ("2018-04", "2018-05"):
        path = root / (month + ".mbox")
        if not path.is_file():
            raise ValueError("Supply " + path.name)
        box = mailbox.mbox(str(path), create=False)
        try:
            for i, head in box.items():
                message = BytesParser(policy=policy.default).parsebytes(box.get_bytes(i))
                subject = " ".join(str(message["Subject"]).split())
                if "[jira]" not in subject.lower():
                    continue
                body = message.get_body(preferencelist=("plain",)).get_content()
                if EXCLUDE.search(subject + "\n" + body):
                    continue
                if not TITLE.fullmatch(subject):
                    raise ValueError("Unexpected issue subject " + subject)
                instant = max(utc(head["Date"]), utc(head["Received"].rsplit(";", 1)[-1]))
                at = instant.isoformat().replace("+00:00", "Z")
                key = sha256(head["Message-ID"].encode()).hexdigest()[:10]
                rows.append((at, head["Message-ID"], key, subject, body))
        finally:
            box.close()
    if len({r[2] for r in rows}) != len(rows):
        raise ValueError("Ambiguous message identifier")
    return sorted(rows)


def title_words(title):
    return set(re.findall(r"\b[a-z]{5,}\b", title.casefold()))


PAIR = r"(?<![\w.])([A-Za-z_]\w*\.[A-Za-z_]\w*)(?!\w|\.\w)"
CALL = re.compile(PAIR + r"\s*\(")
MENTION = re.compile(PAIR)


def leads(opening, incoming, *, calls=False, history=False):
    """Return (latest notice, reason to inspect). Workers only saw the latest notice."""
    number, title = TITLE.fullmatch(opening[3]).groups()
    terms = title_words(title)
    tokens = set(CALL.findall(opening[4])) if calls else set()
    same, groups = [], {}
    for row in incoming:
        other = TITLE.fullmatch(row[3])[1]
        if other == number:
            same.append((row, row))
        else:
            groups.setdefault(other, []).append(row)

    def evidence(row):
        shared = tokens.intersection(MENTION.findall(row[4])) if tokens else set()
        words = terms & title_words(TITLE.fullmatch(row[3])[2])
        return len(shared), len(words), row

    scored = []
    for group in groups.values():
        count, overlap, reason = max(map(evidence, group if history else group[-1:]))
        if count or overlap:
            scored.append((count, overlap, group[-1], reason))
    return same + [(latest, reason) for _, _, latest, reason in sorted(scored, reverse=True)[:5]]


def build(rows, number, stage, note=None, *, short=False):
    keys = [r[2] for r in rows]
    early, late = (keys.index(k) for k in CASES[number])
    if len(keys) != len(set(keys)) or rows != sorted(rows) or rows[early][0] >= rows[late][0]:
        raise ValueError("Bad chronology")
    if stage not in ("draft", "search", "note", "titles", "calls"):
        raise ValueError("Unknown study condition")
    end = early if stage == "draft" else late
    messages = {k: f"{k} {at} {subject}\n{body}" for at, _, k, subject, body in rows[:end+1]}
    task = f"KAFKA-{number} as of {rows[end][0]}. " + (DRAFT if stage == "draft" else TASK) + RULES
    entry = "Search the available April and May issue mail with find."
    if stage in ("note", "titles", "calls"):
        if not note:
            raise ValueError("Expected an earlier reading")
        entry = f"Working note through {rows[early][0]}. Verify against the mail.\n{note}"
    if stage in ("titles", "calls"):
        hits = leads(rows[early], rows[early+1:late+1], calls=stage == "calls")
        label = "shared title words" if stage == "titles" else "shared title words or calls"
        entry += f"\n\nNew mail by issue number or {label}. Relevance unknown.\n"
        entry += "\n".join(messages[r[2]].splitlines()[0] for r, _ in hits) or "No matches."
    view = dict(messages=messages, task=task, entry=entry, label="Research desk")
    if short:
        view["short"] = True
    return view
