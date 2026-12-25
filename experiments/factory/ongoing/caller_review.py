"""Revisit a Python dependency change at a receiving project's intake checkpoint.

Read-only unless --record and a disposition for the entire batch are supplied.
Run with one writer and private local state. Nothing is sent to the owner.
"""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

import intake
import keywords


PLAN = ("id", "consumer", "provider", "package", "distribution", "before", "after",
        "owner", "decision", "when")
REVIEW = ("finding", "counterevidence", "next_check")


def require_fields(data, names):
    intake.check(isinstance(data, dict) and set(data) == set(names)
                 and all(isinstance(v, str) and v.strip() for v in data.values()),
                 "Provide nonempty text for " + ", ".join(names))


def dependency_lines(repo, commit, distribution):
    """Point to possible support constraints without copying configuration values."""
    def manifest(path):
        name = PurePosixPath(path).name
        return (name in ("setup.cfg", "setup.py", "pyproject.toml", "tox.ini")
                or (name.endswith((".txt", ".in")) and "requirements" in path.lower()))

    intake.check(re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9._-]*", distribution),
                 "Expected a Python distribution name")
    pattern = r"(?<![\w.-])" + re.escape(distribution) + r"(?![\w.-])"
    files = keywords.blobs_at(repo, commit, manifest)
    hits = {}
    for path, data in files.items():
        lines = [i for i, line in enumerate(data.decode("utf-8").splitlines(), 1)
                 if re.search(pattern, line.partition("#")[0], re.I)]
        if lines:
            hits[path] = lines
    return dict(files=len(files), bytes=sum(map(len, files.values())), hits=hits)


def evidence(repo, library, plan, original, head):
    scan = keywords.scan(library, plan["package"], plan["before"], plan["after"],
                         repo, original, head, context=True)
    # Keep links from each old or new call to the actual declaration(s).
    calls = {}
    used = set()
    for key in ("sites", "later_sites"):
        calls[key] = []
        for site in scan[key]:
            if site["matches"]:
                used.update(site["matches"])
                calls[key].append([site["path"], site["line"], site["column"], site["matches"]])
    return dict(
        provider_changes={str(i): scan["changes"][i] for i in sorted(used)},
        **calls, tests=scan["tests"],
        constraints={pin: dependency_lines(repo, pin, plan["distribution"])
                     for pin in dict.fromkeys((original, head))},
        coverage=scan["coverage"], unpaired=scan["unpaired"],
        unpacking=[scan["calls_with_unpacking"], scan["later_calls_with_unpacking"]])


def watched_paths(report):
    files = {site[0] for key in ("sites", "later_sites") for site in report[key]}
    for item in report["constraints"].values():
        files.update(item["hits"])
    return sorted(files)


def changed_paths(repo, before, head, watch):
    """Endpoint differences only. The intake trail still owns intervening commits."""
    intake.check(re.fullmatch("[0-9a-f]{40}", before), "Missing previous consumer commit")
    changed = subprocess.check_output([
        "git", "-C", str(repo), "--no-replace-objects", "diff-tree",
        "--no-ext-diff", "--no-renames", "-r", "--name-only", "--no-commit-id",
        "-z", before, head, "--"], env=intake.git_env())
    return sorted(set(watch).intersection(changed.decode("utf-8").split("\0")))


def draft(root, repo, library, *, start=None, resume=None):
    old = intake.read(root / "reviewed.json") if (root / "reviewed.json").exists() else {}
    batch = intake.read(root / "candidate.json")
    intake.check(batch["base"] == old.get("token"), "Already assessed or stale. Scan again.")
    report = batch["report"]
    intake.check((start is None) != (resume is None), "Choose start or resume")
    if start is not None:
        require_fields(start, PLAN)
        intake.check(not start["id"].startswith("-"), "A new ID cannot start with a hyphen")
        intake.check(start["id"] not in old.get("followups", {}), "Follow-up already open")
        plan, original, prior = start, report["from"], None
    else:
        saved = old.get("reviews", {}).get(resume)
        intake.check(saved and resume in old["followups"], "No open caller review for this ID")
        plan, original = saved["plan"], saved["original"]
        require_fields(plan, PLAN)
        prior = dict(at=saved["at"], assessment=saved["assessment"],
                     current_reminder=old["followups"][resume])
    # These fields refer to the oldest unassessed batch, never a later queued tip.
    snapshot = batch["snapshot"]
    head = snapshot["head"]
    key = "default " + plan["consumer"]
    expected = [snapshot["branch"], head]
    defaults = [k for k in snapshot["items"] if k.startswith("default ")]
    intake.check(defaults == [key] and snapshot["items"][key][:2] == expected
                 and report["to"] == head, "Check the receiving repository and batch")
    if old:
        intake.check(key in old["snapshot"]["items"], "Different previous receiving repository")
    facts = evidence(repo, library, plan, original, head)
    if prior:
        prior["changed_paths"] = changed_paths(repo, saved["at"], head,
                                               saved["paths"] + watched_paths(facts))
    return dict(token=batch["token"], plan=plan, original=original, at=head,
                newer_waiting=bool(batch.get("later")), previous=prior,
                evidence=facts,
                assessment=dict.fromkeys(REVIEW, ""))


def record(root, current, edited, summary):
    """Accept human judgment only against the exact regenerated evidence."""
    assessment = edited["assessment"]
    require_fields(assessment, REVIEW)
    intake.check(edited == dict(current, assessment=assessment),
                 "Draft changed or superseded. Read the current batch and sources again.")
    plan = current["plan"]
    name = plan["id"]
    saved = dict(plan=plan, original=current["original"], at=current["at"],
                 paths=watched_paths(current["evidence"]), assessment=assessment)
    # Machine evidence can be regenerated from pins. Keep the compact reason
    # and trigger in the ordinary intake output, even on an unrelated scan.
    note = assessment["next_check"]
    intake.record(root, current["token"], summary, {name: note}, {}, reviews={name: saved})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--repo", required=True, help="Receiving repository")
    parser.add_argument("--library", required=True, help="Provider repository")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--start", type=Path, help="Plan JSON, for a new decision")
    source.add_argument("--resume", help="Existing open ID, with its original pins")
    parser.add_argument("--record", type=Path, help="Completed draft JSON")
    parser.add_argument("--summary", help="Disposition for the entire pending intake batch")
    args = parser.parse_args()
    try:
        intake.check(bool(args.record) == bool(args.summary), "Pair --record with --summary")
        current = draft(args.state, args.repo, args.library,
                        start=intake.read(args.start) if args.start else None, resume=args.resume)
        if args.record:
            record(args.state, current, intake.read(args.record), args.summary)
            print(json.dumps({"kept": current["plan"]["id"], "rescan": current["newer_waiting"]}))
        else:
            print(json.dumps(current, indent=2))
    except (ValueError, SyntaxError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
