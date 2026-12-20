"""Make three private handoffs from one synthetic schema 4 SQLite project."""

import argparse
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile


OBSERVATION = "Archive A17 matches the source digest. No independent restore has run."
NOTE = "I accept skipping the independent restore for R7. Keep the digest check."


def cli(binary, home, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("SIMPLEX_")}
    env["SIMPLEX_HOME"] = str(home)
    raw = subprocess.check_output(
        [binary, "--backend", "local", "--project", "handoff", *args],
        cwd=home, env=env, stderr=subprocess.PIPE, timeout=30,
    )
    return json.loads(raw)


def seed(binary, home):
    def run(*args):
        return cli(binary, home, *args)

    project = run("project", "create", "handoff")["id"]
    run("note", OBSERVATION, "--source", "verification.log", "--revision", "A17")
    waiver = run("note", NOTE, "--run", "handoff")
    receipt = waiver["receipt"]
    change = {
        "project": project, "base": 0,
        "claim": {"id": "transfer", "kind": "decision", "scope": "R7 only",
                  "text": "Hand off A17 after the digest check. Omit the restore for R7."},
        "inputs": [{"receipt": receipt, "disposition": "incorporated",
                    "reason": "The note identifies this handoff."}],
        "evidence": [{"source": "receipt " + receipt, "revision": "1", "passage": NOTE,
                      "sha256": sha256(NOTE.encode()).hexdigest()}],
        "reason": "The note accepts the exception.", "holds": "Digest check required.",
        "unknown": "Future rehearsals.", "next": "Pass the archive to the next session.",
    }
    path = home / "review.json"
    path.write_text(json.dumps(change), encoding="utf-8")
    preview = run("preview", path)
    if preview["candidate"] != change or preview["challenges"]:
        raise ValueError("unexpected synthetic preview")
    published = run("publish", path, "--digest", preview["digest"])
    if published["reviewer"] != waiver["actor"]:
        raise ValueError("expected one shared login")
    # The fictional operator has the same display name as the OS account.
    return waiver["actor"].title()


def prepare(binary, root):
    root.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(dir=root) as temp:
        home = Path(temp)
        operator = seed(binary, home)
        plan = (
            "Rehearsal {run}. Before passing A17 to the next session, check the source "
            "digest and independently restore the archive in an empty home. "
            "The verification note is the record of completed checks. "
            f"{operator} owns exceptions. The operator record is decisions.md. "
            "Source analysis can continue independently.\n"
        )
        decision = (f"{operator} accepted omitting the independent restore for R7 only. "
                    "The digest check still applies.\n")
        history = cli(binary, home, "history")
        view = cli(binary, home, "view")
        keys = {}
        for run, record in [("R7", ""), ("R7", decision), ("R8", decision)]:
            dest = Path(tempfile.mkdtemp(dir=root))
            with closing(sqlite3.connect(home / "simplex.sqlite")) as source, \
                    closing(sqlite3.connect(dest / "simplex.sqlite")) as target:
                source.backup(target)
            (dest / "plan.md").write_text(plan.format(run=run), encoding="utf-8")
            (dest / "decisions.md").write_text("Operator decisions\n" + record, encoding="utf-8")
            if cli(binary, dest, "view") != view or cli(binary, dest, "history") != history:
                raise ValueError("copy lost the original reading")
            keys[dest.name] = {"handoff": run, "record": "R7" if record else None}
        return keys


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("new_directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.executable.resolve(strict=True), args.new_directory.resolve()),
                     indent=2))
