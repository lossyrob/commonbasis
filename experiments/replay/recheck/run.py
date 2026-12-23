"""Synthetic writes to a fresh local SQLite fixture only. No inherited credentials."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess

import sys


class Lab:
    def __init__(self, tmp, binary):
        self.home = Path(tmp)
        self.env = {"HOME": tmp, "SIMPLEX_HOME": str(self.home / "sqlite"), "TMPDIR": tmp}
        self.calls = []
        self.args = [binary, "--backend", "local"]
        self.version = self("version")
        assert self.version["schema"] == 4
        self.project = self("project", "create", "lab")["id"]
        self.args.extend(["--project", self.project])
        self.args.extend(["--expect-destination", self("destination")["destination"]])
        self.head = 0

    def __call__(self, *args):
        raw = subprocess.check_output(self.args + list(args), cwd=self.home, env=self.env,
                                      stderr=subprocess.PIPE, timeout=60)
        self.calls.append((args[0], len(raw)))
        return json.loads(raw)

    def change(self, name, kind="proof", targets=(), receipt=None, text=None):
        if not receipt:
            receipt = self("note", name)["receipt"]
        claim = {"id": name, "kind": kind, "text": text or name, "scope": "fixture"}
        if targets:
            claim["links"] = [{"kind": "depends_on", "target": target, "revision": revision,
                               "reason": "Use this version"} for target, revision in targets]
        return {"project": self.project, "claim": claim,
                "inputs": [{"receipt": receipt, "disposition": "incorporated", "reason": "checked"}],
                "evidence": [{"source": name, "revision": "1", "passage": name, "sha256": "auto"}],
                "reason": "Checked", "holds": "Tested", "unknown": "Deployment", "next": "Recheck"}

    def publish(self, *changes):
        for i, change in enumerate(changes):
            change["base"] = self.head + i
        path = self.home / "changes.json"
        path.write_text(json.dumps(changes), encoding="utf-8")
        digest = self("preview-set", path)["digest"]
        self("publish-set", path, "--digest", digest)
        self.head += len(changes)

    def view(self):
        return self("view", "--limit", "1")


BASE = "1311f9ec96f6c3285e1771aa5b374315d0247be3"
HEAD = "351cb271fc09a9f853a070151e75f02646d0c60e"
TREE = "d72d5c81954ad37c512871c56fbe37caa6982a67"
SCENARIOS = ("quiet", "base", "head", "withdraw", "test", "noise", "unlinked", "external")
PHASES = ("preview", "after", "late")


def exercise(cli, scenario, phase):
    owner = cli("note", "Simulated owner permits next local rehearsal on " + BASE)["receipt"]
    other = cli("note", "Second room's venue confirmed")["receipt"]
    permit = cli.change("permit", "proof", (), owner, "Permission for local rehearsal")
    venue = cli.change("venue", "proof", (), other, "Room two")
    cli.publish(permit, venue)
    assert cli.view()["revision"] == 2
    result = cli("note", "Pair passed " + TREE)["receipt"]
    proof = cli.change("check", "proof", (), result, f"{BASE} + {HEAD} -> {TREE}")
    plan = cli.change("plan", "work", (("permit", 1), ("check", 3)),
                      text="Schedule the local rehearsal")
    draft = cli.home / "next.json"
    proof["base"], plan["base"] = 2, 3
    draft.write_text(json.dumps([proof, plan]), encoding="utf-8")
    token = cli("preview-set", draft)["digest"]

    def arrive():
        if scenario in ("quiet", "external"):
            # Identical local state. An external withdrawal is a thought experiment.
            return
        if scenario == "unlinked":
            cli("note", "Permission revoked for rehearsal")
            return
        line, target = {
            "base": ("Main advanced to 8804bad7db239c9970c07f005c8f6f884303c5ad", owner),
            "head": ("Candidate replaced", owner),
            "withdraw": ("Owner withdrew permission", owner),
            "test": ("Result retracted", result),
            "noise": ("Room two changed venue", other),
        }[scenario]
        cli("note", line, "--challenges", target)

    if phase == "preview":
        arrive()
    publish = ("publish-set", draft, "--digest", token)
    try:
        saved = cli(*publish)
    except subprocess.CalledProcessError as error:
        if b"review_changed" not in error.stderr:
            raise
        view = cli.view()
        assert view["revision"] == 2
        return dict(published=False, at=view["through"], calls=len(cli.calls) + 1)

    if phase == "after":
        arrive()
    retry = cli(*publish)
    assert retry == saved
    now = cli.view()
    pin = now["pin"]
    scope = cli("trace", "plan", "--at", pin)
    pending = cli("reports", "--pending", "--at", pin)
    lookups = [cli("reports", key, "--at", pin) for key in (owner, result)]
    if phase == "late":
        arrive()
    end = cli.view()
    assert all(r["pin"] == pin and not r["next_cursor"] for r in lookups + [pending])
    assert scope["pin"] == pin
    direct = [r["reports"][0] for r in lookups]
    links = {key: len(scope["records"][key]["challenges"]) for key in ("permit", "check")}
    assert all(count == len(now["claims"][key]["challenges"]) for key, count in links.items())
    return dict(published=True, at=now["through"], end=end["through"],
                published_cut=int(saved["pin"].rsplit(":", 1)[1]),
                direct=[(r["coverage"], r["open_challenges"]) for r in direct],
                pending=[r["open_challenges"] for r in pending["reports"]],
                changed=[r["target_changed"] for r in scope["outgoing"]],
                plan=len(scope["records"]["plan"]["challenges"]), links=links,
                calls=len(cli.calls), size=sum(n for _, n in cli.calls))


def run(binary):
    for phase in PHASES:
        for case in SCENARIOS:
            with TemporaryDirectory() as tmp:
                result = exercise(Lab(tmp, binary), case, phase)
                print(json.dumps(dict(attempt=phase, scenario=case, **result)), flush=True)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        sys.exit("Use python3 -B run.py /path/to/trusted/simplex with assertions enabled")
    run(Path(sys.argv[1]).resolve(strict=True))
