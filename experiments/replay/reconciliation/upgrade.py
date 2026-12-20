"""Check a pinned SQLite upgrade with two trusted local Simplex executables."""

import argparse
import base64
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import time


COMMITS = {
    2: "399fda22a96130835ef83ecc4770c7549c922da8",
    3: "0ac234bbe97e12e1b98bb15b6c72c912fdabce43",
    4: "8bd92aa3e1274de58f189b19c6f6155d732f35e5",
}
REQUEST = "10000000-0000-4000-8000-000000000001"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def preserves(old, new, label):
    """Allow extra object fields, preserving types, values and list order."""
    require(type(old) is type(new), f"{label}: JSON type changed")
    if isinstance(old, dict):
        for key in old:
            require(key in new, f"{label}.{key}: missing")
            preserves(old[key], new[key], f"{label}.{key}")
    elif isinstance(old, list):
        require(len(old) == len(new), f"{label}: list length changed")
        for i, (a, b) in enumerate(zip(old, new)):
            preserves(a, b, f"{label}[{i}]")
    else:
        require(old == new, f"{label}: expected {old!r}, got {new!r}")


class Client:
    def __init__(self, binary, home):
        self.binary = binary.resolve(strict=True)
        self.build = sha256(self.binary.read_bytes()).hexdigest()
        self.home = home
        self.calls = 0

    def identify(self, schema):
        version = self.run("version")
        print(self.binary.name, json.dumps(version, sort_keys=True))
        preserves(dict(schema=schema, commit=COMMITS[schema], tree="clean", build=self.build),
                  version, self.binary.name)

    def run(self, *args, home=None, rejection=None):
        home = home or self.home
        tmp = str(home.parent)
        env = dict(SIMPLEX_HOME=str(home), HOME=str(home), USERPROFILE=str(home),
                   TMPDIR=tmp, TEMP=tmp, TMP=tmp)
        if os.name == "nt":
            env["SystemRoot"] = os.environ["SystemRoot"]
        require(sha256(self.binary.read_bytes()).hexdigest() == self.build,
                f"{self.binary}: executable changed")
        self.calls += 1
        result = subprocess.run(
            [self.binary, "--backend", "local", *args], env=env, cwd=tmp,
            capture_output=True, encoding="utf-8", timeout=30,
        )
        if rejection:
            require(result.returncode > 0 and rejection in result.stderr and not result.stdout,
                    f"{args}: expected rejection {rejection!r}, got {result}")
            print("REJECT", self.binary.name, result.stderr.strip())
            return
        require(result.returncode == 0, f"{args}: {result.stderr}")
        data = json.loads(result.stdout)
        preserves({"format": 1}, data, str(args))
        return data

    def project(self, project, *args, **options):
        result = self.run("--project", project, *args, **options)
        if args[0] == "note":
            require(result["client_build"] == self.build, "receipt came from another build")
        return result


def read_only(home):
    uri = (home / "simplex.sqlite").as_uri() + "?mode=ro"
    return closing(sqlite3.connect(uri, uri=True))


def backup(source, destination):
    destination.mkdir()
    with read_only(source) as src, closing(sqlite3.connect(destination / "simplex.sqlite")) as dst:
        src.backup(dst)


def snapshot(home):
    with read_only(home) as db:
        rows = db.execute("SELECT version, checksum FROM simplex_schema ORDER BY version")
        return rows.fetchall(), tuple(db.iterdump())


def publish(old, project, first, before):
    passage = "A and B"
    change = {
        "project": project,
        "base": before["revision"],
        "claim": {
            "id": "inventory",
            "text": "The preview inventory includes A and B.",
            "scope": "preview, build 8",
            "alternatives": ["Another enrollment path may list more servers."],
        },
        "inputs": [{
            "receipt": first["receipt"], "disposition": "incorporated",
            "reason": "Both names appear in the inventory.",
        }],
        "evidence": [{
            "source": "inventory.txt", "revision": "build-8", "passage": passage,
            "sha256": sha256(passage.encode()).hexdigest(),
        }],
        "reason": "Compared the finding with the inventory.",
        "holds": "Both names are listed.",
        "unknown": "Does the list cover the fleet?",
        "next": "Check the other enrollment path.",
    }
    file = old.home.parent / "change.json"
    file.write_text(json.dumps(change), encoding="utf-8")
    digest = old.project(project, "preview", file)["digest"]
    published = old.project(project, "publish", file, "--digest", digest)
    file.unlink()
    after = old.project(project, "view")
    history = old.project(project, "history")
    require((first["event"], before["through"], published["event"], after["through"])
            == (1, 1, 2, 2) and after["claims"]["inventory"]["change"] == change
            and len(history["revisions"]) == 1, "expected one receipt then one publication")
    return after, history


def evidence(client, project, note, content, **options):
    result = client.project(project, "evidence", note["receipt"], **options)
    preserves({
        "project": project, "receipt": note["receipt"], "bytes": len(content),
        "encoding": "base64", "content": base64.b64encode(content).decode("ascii"),
        "evidence": {"retained": True, "sha256": sha256(content).hexdigest()},
    }, result, "retained evidence")
    return result


def migrate(old, new, schema, project, restored):
    target = schema + 1
    original = snapshot(old.home)
    rows, _ = original
    require([version for version, _ in rows] == list(range(1, target)), "wrong old schema")
    backup(old.home, restored)
    backup(restored, new.home)
    require(snapshot(new.home) == snapshot(restored) == original, "SQLite backup differs")

    for args in [("--project", project, "view"), ("project", "create", "denied")]:
        new.run(*args, rejection=f"store schema {schema}; this client requires version {target}")
        require(snapshot(new.home) == original, "rejected command changed the old store")

    require(new.run("migrate")["schema"] == target, "wrong migration result")
    migrated = snapshot(new.home)
    versions, _ = migrated
    require(versions[:-1] == rows and versions[-1][0] == target,
            "expected old checksums and exactly one new migration")
    require(new.run("migrate")["schema"] == target, "wrong repeat migration result")
    require(snapshot(new.home) == migrated, "repeat migration changed SQL state")
    old.project(project, "view", home=new.home,
                rejection=f"incompatible store schema; this client requires version {schema}")
    require(snapshot(new.home) == migrated, "older client changed the upgraded store")
    print(f"PASS schema {schema} to {target}, refusal checks and repeat migration")
    return original


def lost_copy(client, project, receipt, view, history):
    """Delete only the fixture's single retained file in a new throwaway backup."""
    other = client.home.parent / "missing"
    backup(client.home, other)
    with closing(sqlite3.connect(other / "simplex.sqlite")) as db:
        rows = db.execute("DELETE FROM simplex_evidence WHERE project_id = ?", (project,))
        require(rows.rowcount == 1, "expected one file in the control")
        db.commit()
    preserves(view, client.project(project, "view", home=other), "view without file")
    preserves(history, client.project(project, "history", home=other), "history without file")
    preserves(receipt, client.project(project, "receipt", receipt["receipt"], home=other),
              "receipt without file")
    client.project(project, "evidence", receipt["receipt"], home=other,
                   rejection="evidence_unavailable")
    print("PASS loss control: only retrieval exposed the missing file")


def check(old, new, schema):
    old.identify(schema)
    new.identify(schema + 1)
    root = old.home.parent
    restored = root / "restored"
    project = old.run("project", "create", "inventory")["id"]
    source = root / "inventory.txt"
    content = b"A and B\x00\xff\r\n"
    source.write_bytes(content)
    retain = ["--retain", source] if schema == 3 else []
    first = old.project(project, "note", "The inventory lists A and B.", "--request", REQUEST,
                        "--source", source.name, "--revision", "build-8", *retain)
    source.unlink()
    if retain:
        saved = evidence(old, project, first, content)
    before = old.project(project, "view")
    after, history = publish(old, project, first, before)
    control = old.run("project", "create", "control")["id"]
    old.project(control, "note", "Unrelated control.")
    inbox = old.project(control, "inbox")
    require([row["event"] for row in inbox["receipts"]] == [1], "wrong control events")

    original = migrate(old, new, schema, project, restored)
    for view in (before, after):
        preserves(view, new.project(project, "view", "--at", view["pin"]), "old pin")
    preserves(after, new.project(project, "view"), "current view")
    preserves(history, new.project(project, "history"), "published history")
    preserves(first, new.project(project, "receipt", first["receipt"]), "old receipt")
    preserves(first, new.project(project, "receipt", "--request", REQUEST), "old request")
    preserves(inbox, new.project(control, "inbox"), "control inbox")
    preserves(after, old.project(project, "view", home=restored), "restored view")
    preserves(history, old.project(project, "history", home=restored), "restored history")
    print("PASS live view, both pins, history, receipt, request, control and restored backup")
    if retain:
        preserves(saved, evidence(new, project, first, content), "migrated evidence")
        preserves(saved, evidence(old, project, first, content, home=restored), "restored evidence")
        print("PASS prior retained bytes and digest after migration and restore")
        lost_copy(new, project, first, after, history)

    source = root / "retained.bin"
    content = b"inventory\x00\xff\r\n"
    source.write_bytes(content)
    note = new.project(project, "note", "Retained evidence after migration.",
                       "--source", source.name, "--revision", "build-9", "--retain", source)
    source.unlink()
    require(note["event"] == after["through"] + 1, "new event did not follow old history")
    evidence(new, project, note, content)
    new.project(project, "evidence", note["receipt"], "--at", after["pin"],
                rejection="not available at this pin")
    preserves(after, new.project(project, "view", "--at", after["pin"]), "pin after append")
    require(snapshot(restored) == original, "separate restored backup changed")
    print("PASS new evidence after source removal and exclusion by the old pin")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--from-schema", type=int, choices=(2, 3), default=2,
                        help="test 2 to 3 (default) or 3 to 4")
    args = parser.parse_args()
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="simplex-upgrade-") as tmp:
        root = Path(tmp).resolve()
        old, new = Client(args.old, root / "original"), Client(args.new, root / "upgrade")
        try:
            check(old, new, args.from_schema)
        finally:
            print(f"{old.calls + new.calls} CLI calls in {time.monotonic() - start:.2f}s")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, sqlite3.Error, subprocess.TimeoutExpired) as exc:
        raise SystemExit(f"FAIL {exc}")
