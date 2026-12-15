"""Read-only plan for one README commitment. No queue, replay or README writes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from impact import print_report
from support import ALIGNMENT, CATALOG, ORIGINAL, PROBE, ROOT, run, snapshot


ACCOUNT = CATALOG / "03-bootstrap.md"
ARRIVALS = ALIGNMENT / "arrivals.ndjson"
SAVED = ROOT / ALIGNMENT / "selection/current.json"
NOTE = ALIGNMENT / "selection.md"
CLAIMS = ("selection-example", "selection-summary")
EXPECTED = ["entailed", "entailed", "conflict", "open", "entailed"]
UNAVAILABLE = (OSError, subprocess.CalledProcessError, UnicodeError, ValueError, KeyError, TypeError)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read(path):
    return path.read_text(encoding="utf-8")


def original():
    """Reproduce behavior separately from checking the present-day citation."""
    with tempfile.TemporaryDirectory() as tmp:
        old = Path(tmp)
        snapshot(old, ORIGINAL, CATALOG.as_posix())
        result = json.loads(run(old / CATALOG, "-c", PROBE))
        return read(old / ACCOUNT), result


def historical(root, baseline, prior):
    # Missing access and evidence of a changed account have different remedies.
    # An unexplained reversion cannot dispose of a version nobody reviewed.
    pending = list(prior.get("unreviewed", ()))
    row = dict(source=ACCOUNT.as_posix(), revision=ORIGINAL, unreviewed=pending)
    if baseline is None:
        return dict(row, work="Recover the pinned account and reproduce the old run.")
    account, result = baseline
    row["observed"] = result
    if result != EXPECTED:
        return dict(row, work="Resolve the discrepancy with the original run before citing it.")
    try:
        current = read(root / ACCOUNT)
    except (OSError, UnicodeError):
        return dict(row, work="Recover or replace the missing citation and verify the account.")
    row["digest"] = digest(current)
    if current != account:
        if row["digest"] not in pending:
            pending.append(row["digest"])
        return dict(row, work="Inspect the changed document for a correction or withdrawal.")
    if pending:
        return dict(row, work="Check the intervening account and why it reverted before relying on the citation.")
    return dict(row, work=None)


def live(root, prior):
    """One invocation, so partial results from different runs can never combine."""
    row = dict(source=(ALIGNMENT / "impact.py").as_posix(), inputs=ARRIVALS.as_posix())
    try:
        files = [CATALOG / "check.py", CATALOG / "catalog.json", ALIGNMENT / "impact.py", ARRIVALS]
        row["basis"] = digest(json.dumps([read(root / path) for path in files]))
        # Only reuse one intact observation from this deterministic example.
        # Reapply the decision rule below. Never reuse a previous work verdict.
        # A failed or incomplete run has no result to reuse.
        result = observe(root, row["basis"], prior)
        row.update(result)
    except UNAVAILABLE + (AttributeError,):
        return dict(row, work="Recover a readable current impact report before claiming live behavior.")
    if not row["assumes_b"]:
        return dict(row, work="Recheck the premise about B before reusing the current description.")
    if row["pair"] != ["entailed", "entailed"]:
        return dict(row, work="Investigate the A/B result. Require both outcomes in one run or narrow the draft.")
    if row["fleet"] != ["entailed", "conflict"] or "enrollment-audit" not in row["conflict"]:
        return dict(row, work="Find the matching audit. Require both outcomes in one run or narrow the draft.")
    return dict(row, work=None)


def observe(root, basis, prior):
    runtime = f"{sys.implementation.name} {sys.version.split()[0]}"
    fields = ("runtime", "fleet", "pair", "conflict", "assumes_b")
    if (prior.get("basis") == basis and prior.get("runtime") == runtime
            and all(key in prior for key in fields)):
        return {key: prior[key] for key in fields}
    result = json.loads(run(root, ALIGNMENT / "impact.py"))
    fleet, pair = result["closed"], result["pair"]
    return dict(runtime=runtime, fleet=[fleet["before"], fleet["if_included"]],
                pair=[pair["before"], pair["if_included"]],
                conflict=fleet["direct_conflicts"].get("inventory", []),
                assumes_b=all("run_B" in x["premises"] for x in (fleet, pair)))


def assess(root, baseline, previous=None, *, refresh=False):
    """Check the two known passages, without inferring support for other text."""
    wording = digest(read(root / NOTE))
    if previous is not None and (previous["note"], previous["wording"]) != (NOTE.as_posix(), wording):
        raise ValueError("The commitment note changed. Review its meaning before reusing these checks.")
    prior = previous["claims"] if previous else {}
    claims = {c["id"]: c for c in json.loads(read(root / ALIGNMENT / "claims.json"))["claims"]}
    text = read(root / "README.md")
    rows = {CLAIMS[0]: historical(root, baseline, prior.get(CLAIMS[0], {})),
            CLAIMS[1]: live(root, {} if refresh else prior.get(CLAIMS[1], {}))}
    for key, row in rows.items():
        if text.count(claims[key]["anchor"]) != 1:
            row["location"] = "Reconcile the missing or ambiguous README passage before suggesting wording."
    return dict(note=NOTE.as_posix(), wording=wording, claims=rows)


def outstanding(record):
    """Stable work identities survive retries and a change of evidence."""
    work = {}
    for key in CLAIMS:
        row = record["claims"][key]
        if row["work"]:
            work[key] = row["work"]
        if "location" in row:
            work[key + "/location"] = row["location"]
    return work


def changes(previous, current):
    if (previous["note"], previous["wording"]) != (current["note"], current["wording"]):
        raise ValueError("The commitment note changed. Review its meaning before reusing these checks.")
    old, new = outstanding(previous), outstanding(current)
    return {key: ("start" if key not in old else "retire" if key not in new
                  else "continue" if old[key] == new[key] else "revise")
            for key in sorted(old.keys() | new.keys())}


def describe(previous, current):
    lines = ["Draft only. " + current["note"]]
    for key, row in current["claims"].items():
        state = "hold" if row["work"] or "location" in row else "supported"
        lines.append(f"{key} — {state} ({row['source']})")
    actions = outstanding(current)
    for key, change in changes(previous, current).items():
        lines.append(f"{change} {key} — {actions.get(key, 'this check now passes')}")
    if not actions:
        lines.append("No outstanding evidence or location work for these two claims.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, help="resume a trusted assessment of this same example")
    parser.add_argument("--fresh", action="store_true", help="rerun the demo even if inputs match")
    parser.add_argument("--snapshot", action="store_true", help="print the evidence record as JSON")
    args = parser.parse_args()
    try:
        baseline = original()
    except UNAVAILABLE:
        baseline = None
    previous = json.loads(read(args.previous or SAVED))
    try:
        current = assess(ROOT, baseline, previous, refresh=args.fresh or args.previous is None)
    except ValueError as error:
        parser.error(str(error))
    if args.snapshot:
        print_report(json.dumps(current, indent=2))
    else:
        print_report(describe(previous, current))


if __name__ == "__main__":
    main()
