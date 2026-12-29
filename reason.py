"""Derive a workstream reading and reconcile its outcomes at one full pin."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import uuid

from compare import load, require, unique
from geometry import project
from investigate import digest, encode


def read(args, command, *options):
    # The client and destination come only from the operator. Files cannot
    # supply a command, path, selector, project, credential or write request.
    call = [args.client, "--backend", args.backend, "--project", args.project,
            "--expect-destination", args.expect_destination, "--operation-id", args.operation]
    if args.unattended_keychain:
        call.append("--unattended-keychain")
    result = subprocess.run([*call, command, *options, "--at", args.at],
                            env=dict(os.environ, COMMONBASIS_ACTIVITY="off"),
                            capture_output=True, timeout=60)
    require(not result.returncode and not result.stderr, f"{command} failed or warned, check client directly")
    data = json.loads(result.stdout)
    require(data["format"] == 1 and data["pin"] == args.at, "unexpected client response")
    return data


def select(checks, source):
    keys = []
    for key, check in checks.items():
        if (source in check["inputs"] or source in check["rules"]
                or source == (check["use"] or {}).get("source")
                or set(check["requires"]).intersection(keys)):
            keys.append(key)
    return keys


def derive(args):
    prefix, project_id, revision, event = args.at.split(":")
    require(prefix == "at" and str(uuid.UUID(args.project)) == project_id == args.project
            and 0 <= int(revision) <= int(event), "full project pin required")
    require(args.client.is_absolute() and args.client.is_file(), "give an absolute trusted client path")
    data = dict(model=load(args.model)[0], evidence=load(args.evidence)[0],
                libraries=[load(path)[0] for path in args.library])
    replacements = []
    for position, path in enumerate(args.change, 1):
        amendment = load(path)[0]
        require(isinstance(amendment, dict) and set(amendment) <= {
            "target", "checks", "report_scopes", "challenges", "origins"}, "invalid change")
        model = data["model"]
        if "challenges" in amendment and model.get("challenges"):
            replacements.append(dict(change=position, previous=model["challenges"]))
        for key, values in amendment.pop("checks", {}).items():
            model["checks"][key].update(values)
        model.update(amendment)
    policy = load(args.policy)[0] if args.policy else None
    page = read(args, "workstream", "--event", str(args.proposal))
    require(page["selector"] == {"event": args.proposal}, "unexpected selector")
    row, = [r for r in page["entries"] if r["event"] == args.proposal]
    require(row["receipt"] == str(args.receipt), "wrong proposal receipt")
    identity = dict(project=args.project, destination=args.expect_destination,
                    proposal=args.proposal, receipt=row["receipt"])
    previous = before = None
    if args.before:
        raw = args.before.read_bytes()
        require(len(raw) <= 16000000, "oversized earlier reading")
        old = json.loads(raw, object_pairs_hook=unique)
        before = old.pop("digest")
        require(before == digest(old) and old["binding"] == identity and old["format"] == 1,
                "changed or unrelated earlier reading")
        previous = old["checks"]
    checks, plan = project(page, args.proposal, policy=policy, previous=previous, **data)
    # Re-use the native comparison and its review checks, including historical
    # claim mappings. The temporary plan contains only a conditional reading.
    with TemporaryDirectory() as directory:
        path = Path(directory).resolve() / "projection.json"
        path.write_bytes(encode(plan))
        compared = read(args, "reconcile", path)
    require(compared["plan"] == plan, "returned plan changed")
    for key, check in checks.items():
        owed = compared["consumers"][key]["unproven"]
        require((not owed) == (check["route"]["state"] == "supported"),
                "workstream and outcome obligations disagree")
        check["owed"] = owed
        if previous:
            check["changes"]["now_owed"] = sorted(set(owed) - set(previous[key]["owed"]))
            check["changes"]["spared"] = sorted(set(previous[key]["owed"]) - set(owed))
    answer = dict(format=1, binding=identity, pin=args.at, before=before, inputs=data,
                  policy=policy, workstream=page, checks=checks, reconciliation=compared,
                  replaced_challenges=replacements,
                  scope="Conditional evidence only. Verify native reports, challenges, gaps and ownership. "
                        "No adoption, readiness, execution or disposition inferred.")
    return dict(answer, digest=digest(answer))


def summary(answer, keys):
    lines = []

    def line(*items):
        lines.append(" ".join(map(str, items)))

    line(answer["scope"])
    line("Proposal", answer["binding"]["proposal"], "at", answer["pin"])
    for row in answer["replaced_challenges"]:
        line("Check scope. Change", row["change"], "replaced the prior challenge list.")
    if not keys:
        line("No declared route. Search beyond the supplied links.")
    for key in keys:
        check = answer["checks"][key]
        use = check["use"] or {}
        citation = check["citation"]
        line(key, use.get("source", "(native)"), "→", check["priority"]["attention"])
        line("  goal", check["goal"]["state"], "· citation",
              use.get("cite", ""), citation["state"] if citation else "—",
              "· owed", ", ".join(check["owed"]) or "none under these premises")
        line("  signals", ", ".join(check["signals"]))
        if check["changes"]:
            line("  changes", json.dumps(check["changes"], ensure_ascii=False))
        line("  verify", check["draft"]["next"])
    line("Use --json for full premises, exclusions, raw prompts, draft actions and native comparison.")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("model", "evidence"):
        p.add_argument(name, type=Path)
    p.add_argument("--library", action="append", type=Path, required=True)
    for name in ("backend", "project", "expect-destination", "at"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--proposal", required=True, type=int)
    p.add_argument("--receipt", required=True, type=uuid.UUID)
    p.add_argument("--client", required=True, type=Path)
    p.add_argument("--unattended-keychain", action="store_true")
    p.add_argument("--policy", type=Path)
    p.add_argument("--change", type=Path, action="append", default=[])
    p.add_argument("--before", type=Path)
    p.add_argument("--json", action="store_true")
    selector = p.add_mutually_exclusive_group()
    selector.add_argument("--source")
    selector.add_argument("--check")
    args = p.parse_args()
    args.operation = "reason-" + str(uuid.uuid4())
    try:
        answer = derive(args)
        keys = list(answer["checks"])
        if args.check is not None:
            require(args.check in keys, "unknown check")
            keys = [args.check]
        elif args.source is not None:
            keys = select(answer["checks"], args.source)
        if args.json:
            answer.pop("digest")
            answer["matched"] = keys
            raw = encode(dict(answer, digest=digest(answer)))
            require(len(raw) <= 16000000, "incomplete reading, split the question")
            sys.stdout.buffer.write(raw + b"\n")
        else:
            sys.stdout.buffer.write(summary(answer, keys).encode("utf-8"))
    except (ValueError, AttributeError, KeyError, IndexError, OSError, OverflowError, TypeError,
            RecursionError, subprocess.TimeoutExpired) as ex:
        p.exit(1, f"Incomplete reading ({args.operation}): {ex}\n")


if __name__ == "__main__":
    main()
