"""Offline reconstruction. Supply December 2017 and January 2018 Kafka dev mboxes."""
from email import policy
from email.parser import BytesParser
from hashlib import sha256
import json
from pathlib import Path
import re
from shutil import copyfile
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from flink import notices, utc

TASK = """You are giving a first design review at the instant the vote opens. What would you recommend, and why? Use the most consequential earlier evidence. Explain what should change or stay as it is, and what, if anything, needs checking before a decision. Cite the supporting message IDs. Use only the supplied sources. Do not assume the contents of linked pages. Maximum 250 words."""
KIP = re.compile(r"\bKIP[\s-]*(\d+)\b", re.I)
EXCLUDE = re.compile(r"\b(secur|authentic|authoriz|credential|password|access.control|permission|"
                     r"kerberos|ssl\b|sasl|access token|vulnerab|encrypt|acl\b|scram)", re.I)
CASES = {"229": "e203956826", "247": "32c3145b21", "145": "541a3f62ce"}


def history(paths):
    rows = []
    seen = set()
    for path in paths:
        for head, raw in notices(path):
            message = BytesParser(policy=policy.default).parsebytes(raw)
            t = max(utc(head["Date"]), utc(head["Received"].rsplit(";", 1)[-1]))
            at = t.isoformat().replace("+00:00", "Z")
            subject = " ".join(str(message["Subject"]).split())
            key = sha256(head["Message-ID"].encode()).hexdigest()[:10]
            if key in seen:
                raise ValueError("Duplicate message identifier")
            seen.add(key)
            body = message.get_body(preferencelist=("plain",))
            if body is None:
                raise ValueError("No plain body for " + key)
            rows.append((at, head["Message-ID"], key, subject, body.get_content()))
    return sorted(rows)


def choose(rows):
    earlier, voted = {}, set()
    for pos, (at, _, key, subject, body) in enumerate(rows):
        match = KIP.search(subject)
        if not match:
            continue
        number = match[1]
        prior = earlier.setdefault(number, [])
        if "[discuss]" in subject.lower():
            prior.append(body)
        if not subject.lower().startswith("[vote]") or number in voted:
            continue
        voted.add(number)
        if at < "2018" or len(prior) < 5:
            continue
        if not EXCLUDE.search("\n".join([subject, body, *prior])):
            yield number, pos


def build(rows, number, pos, note):
    keys = {}
    messages = {}
    for at, _, key, subject, body in rows[:pos+1]:
        messages[key] = f"{key} {at} {subject}\n{body}"
        for n in sorted(set(KIP.findall(subject + "\n" + body))):
            keys.setdefault(n, []).append(key)
    opening = rows[pos][2]
    if opening != CASES[number]:
        raise ValueError("Unexpected opening")
    citations = set(re.findall(r"\b[0-9a-f]{10}\b", note))
    if not citations or not citations <= messages.keys() - {opening}:
        raise ValueError("Prior note requires pre-opening sources")
    raw = dict(messages=messages, task=TASK, opening=opening)
    indexed = dict(raw, index=keys)
    return {"search": raw, "index": indexed, "notes": dict(indexed, note=note)}


def write(folder, view):
    folder.mkdir(mode=0o700)
    copyfile(HERE / "reader.py", folder / "reader.py")
    (folder / "view.json").write_bytes(json.dumps(view, ensure_ascii=False).encode())


def main(source, output):
    rows = history([source / "2017-12.mbox", source / "2018-01.mbox"])
    selected = list(choose(rows))[:3]
    if [n for n, _ in selected] != list(CASES):
        raise ValueError("Candidate selection changed")
    notes = json.loads((HERE / "notes.json").read_bytes())
    output.mkdir(mode=0o700)
    for n, pos in selected:
        views = build(rows, n, pos, notes[n])
        fingerprint = sha256(json.dumps(views["search"], ensure_ascii=False).encode()).hexdigest()
        print(n, pos + 1, rows[pos][0], fingerprint)
        for name, view in views.items():
            write(output / (n + "-" + name), view)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
