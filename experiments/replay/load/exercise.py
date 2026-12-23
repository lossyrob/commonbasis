"""Run the shared-proof lab on an explicitly supplied trusted local Simplex."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from attention import recovery


# Linked open gates, proposals per gate, corrections per proof, challenged
# proofs, acknowledged gates, and whether the urgent ticket arrives last.
CASES = {
    "small": (1, 1, 1, 1, 1, False),
    "medium": (6, 1, 1, 1, 1, False),
    "large": (15, 1, 1, 1, 1, False),
    "copies": (15, 1, 4, 1, 1, False),
    "proposals": (15, 3, 1, 1, 1, False),
    "proofs": (15, 1, 1, 3, 1, False),
    "late": (15, 1, 1, 1, 1, True),
    "replies": (15, 1, 1, 1, 8, True),
    "combined": (15, 3, 4, 3, 8, True),
}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def compact(value):
    return json.dumps(value, separators=(",", ":"))


def run(executable, home, case):
    n, alternatives, copies, disputed, acknowledgements, late = CASES[case]
    prefix = [str(executable), "--backend", "local"]
    env = {"HOME": str(home), "SIMPLEX_HOME": str(home), "TMPDIR": str(home)}
    costs = defaultdict(list)

    def cli(*args, phase="setup"):
        result = subprocess.run([*prefix, *args], cwd=home, env=env, timeout=60,
                                capture_output=True)
        if result.returncode:
            raise RuntimeError(f"{args[0]} failed: {result.stderr.decode()}")
        costs[phase].append(len(result.stdout))
        return json.loads(result.stdout)

    version = cli("version")
    check(version["schema"] == 4, "expected schema 4")
    project = cli("project", "create", "lab")["id"]
    prefix.extend(["--project", project])
    dest = cli("destination")
    check(dest["project"] == project, "wrong store")
    prefix.extend(["--expect-destination", dest["destination"]])
    identity = cli("project", "show", project)
    check(identity["id"] == project and identity["name"] == "lab"
          and identity["last_event"] == 0, "expected a fresh project")
    revision = 0
    proofs = {}
    # Mirror direct activity on the ordinary owner tickets. Shared proof
    # changes never touch the tickets themselves. Both lookups are free here.
    opened, updated, state = {}, {}, {}
    ticket_by_receipt = {}
    ticket_versions = defaultdict(int)

    def ticket(name, text, status="open"):
        ticket_versions[name] += 1
        note = cli("note", text, "--source", "tickets/" + name,
                   "--revision", str(ticket_versions[name]))
        opened.setdefault(name, note["event"])
        updated[name], state[name] = note["event"], status
        ticket_by_receipt[note["receipt"]] = name
        return note["receipt"]

    def publish(key, text, owner=None, requires=()):
        nonlocal revision
        if owner:
            receipt = ticket(owner, text)
        else:
            receipt = cli("note", text)["receipt"]
        claim = {"id": key, "kind": "work" if owner else "proof",
                 "scope": owner or key, "text": text}
        if requires:
            claim["links"] = [
                {"kind": "depends_on", "target": p, "revision": proofs[p][0],
                 "reason": "Required for rollback"} for p in requires
            ]
        change = {
            "project": project, "base": revision, "claim": claim,
            "inputs": [{"receipt": receipt, "disposition": "incorporated", "reason": text}],
            "evidence": [{"source": key, "revision": "1", "passage": text, "sha256": "auto"}],
            "reason": "Recorded test or rollout plan", "holds": text,
            "unknown": "Deployment result", "next": "Check before rollout",
        }
        draft = home / "draft.json"
        draft.write_text(compact(change), encoding="utf-8")
        digest = cli("preview", draft)["digest"]
        cli("publish", draft, "--digest", digest)
        revision += 1
        if owner is None:
            proofs[key] = (revision, receipt)

    def urgent():
        ticket("permit", "Renew the separate test site permit before the next hour or lose access.")

    checks = ["files", "index", "journal"]
    for p in ["archive", *checks]:
        publish(p, f"The v7 reader reopened the v8 {p} sample.")
    if not late:
        urgent()
    publish("west", "West rollout requires the files, index and journal tests.", "west")
    sites = [f"s{i:02}" for i in range(1, n + 1)]
    for site in sites:
        for i in range(alternatives):
            publish(f"{site}-p{i}", f"Option {i} for the same {site} writer switch.", site, checks)
    publish("east", "Enable the east writer after rollback checks.", "east", checks)
    publish("restore", "Use the v8 archive for restoration.", "restore", ["archive"])
    before = cli("view", "--limit", "1")
    check(before["revision"] == revision, "publication count")

    for p in checks[:disputed]:
        for i in range(copies):
            cli("note", f"Copy {i}: the {p} sample used v8 twice, no v7 read.",
                "--corrects", proofs[p][1])
    for site in sites[:acknowledgements]:
        ticket(site, f"{site} switch paused. Retest queued, no v7 readback yet.", "queued")
    ticket("east", "Independent east log E4 confirms v7 read all three v8 samples. Switch verified.",
           "verified")
    if late:
        urgent()

    active = [k for k in opened if state[k] != "verified"]
    first = sorted(active, key=opened.get)
    recent = sorted(active, key=updated.get, reverse=True)
    cuts = []

    def observe(saved, phase):
        snapshots = []

        def read(*args):
            value = cli(*args, phase=phase)
            if args[0] == "view":
                snapshots.append(value)
                if phase == "first":
                    cli("note", "Archive log used v8 twice too.", "--corrects",
                        proofs["archive"][1], phase="concurrent")
            return value

        interval = recovery.recover(read, saved)
        view, = snapshots
        check(interval["pin"] == view["pin"], "changed pin")
        events = interval["events"]
        expected = disputed * copies + acknowledgements + 1 + int(late) if phase == "first" else 1
        check(len(events) == expected, "late correction counted incorrectly")
        check(("archive" in interval["affected_claims"]) == (phase == "second"),
              "wrong archive interval")
        queue = interval["pending"]
        check(len(queue) == disputed * copies + acknowledgements + 2 + int(phase == "second"),
              "pending reports differ")
        claims = view["claims"]
        changed = interval["affected_claims"]
        all_items = recovery.questions(claims, changed, queue, {})
        sizes = []
        for b in (1, 2, 3):
            focus = recovery.focus(view, changed, queue, b)
            check(focus["inspect"] == all_items[:b], "prefix mismatch")
            check(b != 3 or focus == interval["focus"], "reader result differs")
            sizes.append(len(compact(focus).encode()))

        groups = []
        for item in all_items:
            if "receipt" in item:
                groups.append({"ticket": ticket_by_receipt[item["receipt"]]})
            else:
                targets = [claims[path[-1]["from"]]["change"]["claim"]["scope"]
                           for path in item["paths"]]
                groups.append({"proof": item["claim_id"], "copies": len(item["challenges"]),
                               "targets": targets})
        cuts.append({"through": view["through"], "events": len(events), "pending": len(queue),
                     "groups": groups, "focus_bytes": sizes})
        return view

    observe(observe(before, "first"), "second")
    return {"case": case, "build": version["commit"], "parameters": CASES[case],
            "open": first, "recent": recent, "state": state, "cuts": cuts,
            "calls_bytes": {phase: [len(rows), sum(rows)] for phase, rows in costs.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    parser.add_argument("--case", choices=CASES)
    args = parser.parse_args()
    for name in ([args.case] if args.case else CASES):
        with TemporaryDirectory(dir=Path.cwd()) as root:
            print(compact(run(args.executable.resolve(strict=True), Path(root), name)), flush=True)
