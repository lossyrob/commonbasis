"""Compare observed repository activity with the last assessed state.

Offline, single writer. Inputs are a Git object database, metadata from the
watcher and an optional saved Simplex view. Never open a backend or run
repository code. Operator state belongs outside the checkout.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as out:
        json.dump(data, out, sort_keys=True)
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name, path)


def git_env():
    """Use the named repository only, even when launched from a Git hook."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
    return env


def git_output(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), "--no-replace-objects", *args],
                                   env=git_env(), stderr=subprocess.PIPE)


def diff_paths(repo, before, head):
    names = git_output(repo, "diff-tree", "--no-ext-diff", "--no-renames", "-r", "--name-only",
                       "--no-commit-id", "-z", before, head, "--")
    # Match the UTF-8 names saved by the tree scanner regardless of host
    # locale. Preserve unrelated non-UTF-8 bytes in the intake trail.
    return [name.decode("utf-8", "surrogateescape") for name in names.split(b"\0") if name]


def commits(repo, start, end):
    """Include direct pushes and intermediate changes, even if later reverted."""
    for oid in (start, end):
        check(re.fullmatch("[0-9a-f]{40}", oid), "Expected full Git object IDs")
        check(git_output(repo, "cat-file", "-t", oid).strip() == b"commit", "Expected commits")
    if start == end:
        return []
    log = git_output(repo, "rev-list", "--first-parent", "--reverse", start + ".." + end).decode().split()
    check(log and git_output(repo, "rev-parse", log[0] + "^1").decode().strip() == start,
          "Main history diverged. Reconcile before moving the baseline.")
    result = []
    previous = start
    for oid in log:
        subject = git_output(repo, "show", "-s", "--format=%s", oid).decode().strip()
        result.append(dict(commit=oid, subject=subject, paths=diff_paths(repo, previous, oid)))
        previous = oid
    return result


# The standalone watcher keeps its original locator keys across the in-place
# rename. A saved reading can cite either spelling, including in a pinned URL.
ORIGINAL = "https://github.com/lossyrob/simplex"
RENAMED = "https://github.com/lossyrob/commonbasis"


def candidates(view, paths, locators, repository):
    """Suggest direct evidence and one-hop readers. Never infer a verdict."""
    if not view:
        return {}
    repository = repository.rstrip("/")

    def key_for(url):
        if repository in (ORIGINAL, RENAMED) and url.startswith(RENAMED + "/"):
            return ORIGINAL + url[len(RENAMED):]
        return url

    hits = {}
    prefix = key_for(repository + "/blob/")
    changed = {key_for(url) for url in locators}
    for key, row in view["claims"].items():
        for evidence in row["change"]["evidence"]:
            src = evidence["source"].split("#")[0]
            source = key_for(src)
            if source.startswith(prefix):
                # This project's tracked evidence uses one-segment refs or full SHAs.
                path = unquote(urlsplit(source[len(prefix):]).path.partition("/")[2])
                if path and path in paths:
                    hits.setdefault(key, set()).add(path)
            elif source in changed:
                hits.setdefault(key, set()).add(src)
    result = {}
    for claim in hits:
        readers = []
        for name, row in view["claims"].items():
            for link in row["change"]["claim"].get("links", []):
                if link["target"] == claim:
                    readers.append([name, link["kind"]])
        result[claim] = {"matched": sorted(hits[claim]), "linked_from": sorted(readers)}
    return result


def compare(old, current, repo, baseline, reading, repository):
    captured = datetime.fromisoformat(current["checked"].replace("Z", "+00:00"))
    check(captured.tzinfo, "Watcher time requires an offset")
    items = current["items"]
    branch, head, _ = items["default " + repository]
    check(items["heads " + branch] == head, "Inconsistent default head. Rescan.")
    if old:
        check(old["branch"] == branch, "Default branch changed")
        previous = datetime.fromisoformat(old["checked"])
        check(captured > previous or (captured == previous and items == old["items"]),
              "Older or conflicting activity snapshot")
        baseline = old["head"]
    check(baseline, "First pass requires --since COMMIT")
    before = old["items"] if old else items
    changed = sorted(k for k in set(items) | set(before) if items.get(k) != before.get(k))
    trail = commits(repo, baseline, head)
    paths = {p for entry in trail for p in entry["paths"]}
    locators = {key.partition(" ")[2].split("#")[0] for key in changed}
    pin = reading["pin"] if reading else None
    if old and old["pin"]:
        check(reading and reading["project"] == old["project"], "Missing or different project")
        check(reading["through"] >= old["through"], "Older project reading")
        check(reading["through"] > old["through"] or pin == old["pin"], "Inconsistent view pin")
    next_snapshot = dict(branch=branch, head=head, items=items, pin=pin,
                         checked=captured.isoformat(),
                         through=reading.get("through") if reading else None,
                         project=reading.get("project") if reading else None)
    report = {"activity_at": current["checked"], "from": baseline, "to": head, "commits": trail, "metadata": changed,
              "initial_inventory_only": old is None, "saved_reading_only": pin,
              "evidence_candidates": candidates(reading, paths, locators, repository),
              "view_changed": bool(old and pin != old["pin"])}
    return next_snapshot, report


def content(snapshot):
    """Keep capture time for freshness checks, not as evidence of activity."""
    return None if snapshot is None else {k: v for k, v in snapshot.items() if k != "checked"}


def review_context(repo, report, reviews):
    """Distinguish paths touched in this batch from differences since each review."""
    touched = {path for entry in report["commits"] for path in entry["paths"]}
    head = report["to"]
    endpoints = {head: set()}
    result = {}
    for name in sorted(reviews):
        saved = reviews[name]
        watch = set(saved["paths"])
        at, plan = saved["at"], saved["plan"]
        if at not in endpoints:
            endpoints[at] = None
            if re.fullmatch("[0-9a-f]{40}", at):
                try:
                    endpoints[at] = set(diff_paths(repo, at + "^{commit}", head))
                except subprocess.CalledProcessError:
                    # A missing older commit must not look like a clean comparison.
                    pass
        changed = endpoints[at]
        result[name] = dict(owner=plan["owner"], decision=plan["decision"], when=plan["when"],
                            reviewed_at=at, touched_in_batch=sorted(watch & touched),
                            changed_since_review=None if changed is None else sorted(watch & changed))
    return result


def scan(root, base, current, repo, baseline, reading, repository, *, with_reviews=False):
    """Keep observed changes in order even when the watcher advances mid-review."""
    path = root / "candidate.json"
    reviewed = base.get("snapshot")
    queue = []
    latest_checked = None
    if path.exists():
        prior = read(path)
        latest_checked = prior.get("latest_checked", prior["snapshot"]["checked"])
        # record() advances reviewed.json atomically. The candidate can still
        # contain that just-recorded batch followed by newer observations.
        if prior["token"] == base.get("token"):
            queue = prior.get("later", [])
        elif prior["base"] == base.get("token"):
            if content(prior["snapshot"]) != content(reviewed):
                later = prior.pop("later", [])
                queue = [prior, *later]
        else:
            raise ValueError("Candidate and reviewed state disagree. Reconcile before scanning.")

    last = queue[-1]["snapshot"] if queue else reviewed
    if last and latest_checked:
        # Quiet observations advance the clock without creating work.
        last = dict(last, checked=latest_checked)
    snapshot, report = compare(last, current, repo, baseline, reading, repository)
    if not queue or content(last) != content(snapshot):
        queue.append(dict(snapshot=snapshot, captured=stamp(), report=report))
    first, *later = queue
    report = dict(first["report"], still_owed=base.get("followups", {}),
                  last_assessed=base.get("assessed"), last_sweep=base.get("sweep"))
    # Identify saved judgments without repeating them as current advice.
    if base.get("reviews"):
        report["resume_caller_reviews"] = sorted(base["reviews"])
    token = first.get("token") or hashlib.sha256(
        json.dumps([base, first["snapshot"], report], sort_keys=True).encode()).hexdigest()
    output = dict(report, token=token, changed=content(reviewed) != content(first["snapshot"]),
                  rescan_after_review=bool(later))
    if with_reviews and base.get("reviews"):
        # Keep the optional reading out of the saved report and its token.
        output["caller_review_context"] = review_context(repo, report, base["reviews"])
    save(path, dict(first, token=token, base=base.get("token"), report=report,
                    latest_checked=snapshot["checked"], later=later))
    return output


def record(root, token, summary, keep, close, sweep=False, *, reviews=None):
    previous = read(root / "reviewed.json") if (root / "reviewed.json").exists() else {}
    pending = read(root / "candidate.json")
    check(pending["token"] == token and previous.get("token") == pending["base"],
          "A newer scan or review intervened. Read it before recording.")
    check(summary.strip(), "Give a disposition")
    check(not set(keep).intersection(close), "Choose a single disposition per item")
    check(all(x.strip() for x in [*keep, *keep.values(), *close, *close.values()]),
          "Supply a name and next check or closure evidence")
    open_work = dict(previous.get("followups", {}))
    for name in close:
        check(name in open_work, "Unknown follow-up " + name)
        del open_work[name]
    open_work.update(keep)
    # Optional context travels with the open item. A routine scan or a new
    # reminder must not erase the earlier evidence or silently mark it current.
    context = dict(previous.get("reviews", {}))
    for name in close:
        context.pop(name, None)
    if reviews:
        check(set(reviews) <= set(keep), "A review needs an open follow-up")
        context.update(reviews)
    now = stamp()
    log = previous.get("recent", [])[-29:]
    log.append(dict(activity_at=pending["snapshot"]["checked"], captured=pending["captured"],
                    assessed=now, summary=summary, kept=keep,
                    closed=close, head=pending["snapshot"]["head"], pin=pending["snapshot"]["pin"]))
    if reviews:
        log[-1]["reviews"] = reviews
    result = dict(token=token, snapshot=pending["snapshot"], followups=open_work,
                  assessed=now, recent=log, sweep=now if sweep else previous.get("sweep"))
    if context:
        result["reviews"] = context
    save(root / "reviewed.json", result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    actions = parser.add_subparsers(required=True, dest="action")
    look = actions.add_parser("scan")
    look.add_argument("--repo", type=Path, required=True)
    look.add_argument("--activity", type=Path, required=True)
    look.add_argument("--repository", default=ORIGINAL)
    look.add_argument("--since")
    look.add_argument("--view", type=Path)
    look.add_argument("--review-context", action="store_true",
                      help="show saved plans and path differences for open caller reviews")
    review = actions.add_parser("record")
    review.add_argument("token")
    review.add_argument("summary")
    review.add_argument("--keep", nargs=2, action="append", default=[], metavar=("ID", "CHECK"))
    review.add_argument("--close", nargs=2, action="append", default=[], metavar=("ID", "EVIDENCE"))
    review.add_argument("--sweep", action="store_true")
    status = actions.add_parser("status")
    status.add_argument("--followup", metavar="ID",
                        help="show one open reminder and any saved review without refreshing evidence")
    args = parser.parse_args()
    root = args.state
    try:
        if args.action == "record":
            record(root, args.token, args.summary, dict(args.keep), dict(args.close), args.sweep)
            return
        path = root / "reviewed.json"
        has_state = path.exists()
        state = read(path) if has_state else {}
        if args.action == "status":
            if args.followup is None:
                output = {k: v for k, v in state.items() if k != "snapshot"}
            else:
                check(has_state, "No reviewed.json in the state directory. Check --state.")
                # A closed ID can be reused. Only the open maps describe this item.
                followups = state.get("followups", {})
                check(args.followup in followups, f"Unknown open follow-up {args.followup!r}")
                output = dict(id=args.followup, current_reminder=followups[args.followup],
                              saved_review=state.get("reviews", {}).get(args.followup))
        else:
            reading = read(args.view) if args.view else None
            output = scan(root, state, read(args.activity), args.repo, args.since,
                          reading, args.repository, with_reviews=args.review_context)
        print(json.dumps(output, indent=2))
    except subprocess.CalledProcessError as exc:
        parser.error(f"Cannot read local Git history. Check the cache and requested commits. {exc}")
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
