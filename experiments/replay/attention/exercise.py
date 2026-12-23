"""Optional end-to-end return check against a trusted, schema 4 CLI build."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from attention.recovery import recover


def require(ok, message):
    if not ok:
        raise ValueError(message)


def exercise(executable, home, count, together):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("SIMPLEX_")}
    env["SIMPLEX_HOME"] = str(home)
    args = []
    sizes = []

    def cli(*command):
        output = subprocess.check_output(
            [executable, "--backend", "local", *args, *command],
            cwd=home, env=env, stderr=subprocess.PIPE, timeout=60)
        sizes.append(len(output))
        return json.loads(output)

    version = cli("version")
    require(version["schema"] == 4, "expected schema 4")
    project = cli("project", "create", "exercise")["id"]
    args.extend(["--project", project])
    args.extend(["--expect-destination", cli("destination")["destination"]])

    def change(base, name, text, receipt, target=None):
        claim = {"id": name, "scope": "test", "text": text,
                 "kind": "work" if name == "start" else "proof"}
        if target:
            claim["links"] = [{"kind": "depends_on", "target": target, "revision": base,
                               "reason": "Needed before enabling the new writer"}]
        return {"project": project, "base": base, "claim": claim,
                "inputs": [{"receipt": receipt, "disposition": "incorporated", "reason": text}],
                "evidence": [{"source": name, "revision": "1", "passage": text, "sha256": "auto"}],
                "reason": "Read the lab report", "holds": text, "unknown": "Current reader",
                "next": "Verify before enabling"}

    file = home / "draft.json"

    def publish(item):
        file.write_text(json.dumps(item), encoding="utf-8")
        preview = cli("preview", file)
        cli("publish", file, "--digest", preview["digest"])

    key = cli("note", "Reader opened the map")["receipt"]
    publish(change(0, "reader", "Reopen passed", key))
    run = cli("note", "Run finished")["receipt"]
    start = cli("note", "Enable the writer")["receipt"]
    pair = [change(1, "run", "Run finished", run, "reader"),
            change(2, "start", "Enable the writer", start, "run")]
    if together:
        file.write_text(json.dumps(pair), encoding="utf-8")
        digest = cli("preview-set", file)["digest"]
    cli("note", "The two readers were both version 4", "--corrects", key)
    before = cli("view", "--limit", "1")
    if together:
        cmd = ("publish-set", file, "--digest", digest)
        receipt = cli(*cmd)
        require(cli(*cmd) == receipt, "retry differed")
    else:
        for item in pair:
            publish(item)

    gap = recover(cli, before)
    require([e["kind"] for e in gap["events"]] == ["publication"] * 2, "lost publications")
    require(not cli("inbox", "--after", str(before["through"]))["receipts"], "unexpected arrival")
    saved = cli("view", "--limit", "1")
    quiet = recover(cli, saved, budget=1)
    first = quiet["focus"]["inspect"][0]
    require(not quiet["events"] and first["claim_id"] == "reader"
            and first["paths"][0][-1]["from"] == "start", "lost an unchanged consumer")

    # Arrivals while the reader is paging belong to its next interval.
    for i in range(count):
        cli("note", f"Other report {i}")

    def concurrent(*params):
        result = cli(*params)
        if params[0] == "view":
            cli("note", "Arrived after the cut")
        return result

    batch = recover(concurrent, saved)
    require(len(batch["events"]) == count and len(batch["pending"]) == count + 1, "bad cutoff")
    cutoff = cli("view", "--at", batch["pin"], "--limit", "1")
    later = recover(cli, cutoff)
    require(len(later["events"]) == 1 and later["events"][0]["record"]["finding"]["note"]
            == "Arrived after the cut", "lost late arrival")
    # Start a fresh interval after the design drops the proof link.
    new = cli("note", "New readers only")["receipt"]
    publish(change(3, "run", "New readers only", new))
    other = cli("note", "New client")["receipt"]
    control = change(4, "alternate", "Enable new client", other, "run")
    control["claim"]["kind"] = "work"
    publish(control)
    current = cli("view", "--limit", "1")
    from_here = len(sizes)
    focus = recover(cli, current)["focus"]
    scope_bytes = sum(sizes[from_here:])
    routes = focus["inspect"][0]["paths"]
    require(len(routes) == 1 and routes[0][-1]["from"] == "start"
            and focus["earlier"][0]["revision"] == 2, "lost historical dependency")
    done = cli("note", "Adopt new design")["receipt"]
    moved = change(5, "start", "Adopt new design", done, "run")
    moved["claim"]["links"][0]["revision"] = 4
    publish(moved)
    final = cli("view", "--limit", "1")
    require(not recover(cli, final)["focus"]["inspect"][0]["paths"], "kept old consumer")
    return {"quiet_bytes_with_prior_basis": scope_bytes,
            "commit": version["commit"], "sets": together, "publications": len(gap["events"]),
            "pending": len(batch["pending"]), "later": len(later["events"]),
            "calls": len(sizes), "stdout_bytes": sum(sizes)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("--sets", action="store_true", help="use preview-set and publish-set")
    parser.add_argument("--pages", action="store_true", help="add 501 reports to cross page boundaries")
    options = parser.parse_args()
    with TemporaryDirectory() as tmp:
        print(json.dumps(exercise(options.executable.resolve(strict=True), Path(tmp),
                                  501 if options.pages else 1, options.sets)))
