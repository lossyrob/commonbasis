"""Reconstruct the period 4 owner handoff offline, optionally on a trusted CLI."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from .upgrade import Client, require
else:
    from upgrade import Client, require

RECORDS = Path(__file__).resolve().parent / "records"
HISTORY = "28116de256084be40663168b4f63e778966d3bb84a2c4c29f9f20185a30d0db4"
DECISION = "7e9421bc4836ad3f279813c62bd0ee3768a7b5614a488692145b560b4afab807"
PLAN = "notes/validation.md"


def digest(data):
    return sha256(data).hexdigest()


def plan_versions(final):
    """Both later writers inserted a block immediately below the original title."""
    title = final.split(b"\n", 1)[0]
    initial = title + final[final.index(b"\n\n**Initial recommendation.**"):]
    maintained = title + final[final.index(b"\n\n## Maintenance review for "):]
    return initial, maintained, final


def load_records(folder=RECORDS):
    raw = (folder / "history.json").read_bytes()
    require(digest(raw) == HISTORY, "unexpected event archive")
    events = json.loads(raw)
    versions = plan_versions((folder / "plan.txt").read_bytes())
    files = {3: versions[0], 4: (folder / "recovery.txt").read_bytes(),
             5: (folder / "upgrade.txt").read_bytes(), 10: (folder / "adoption.txt").read_bytes()}
    for n, data in files.items():
        require(digest(data) == events[n - 1]["finding"]["source_revision"],
                f"wrong retained file at event {n}")
    for event in events:
        for item in event.get("change", {}).get("evidence", []):
            require(digest(item["passage"].encode()) == item["sha256"], "wrong passage")
    ref, = (e for e in events[5]["change"]["evidence"] if e["source"] == PLAN)
    require(digest(versions[1]) == ref["revision"], "wrong reviewed plan")
    require(digest(versions[2]) == DECISION, "wrong owner plan")
    return events, versions, files, ref


def compare(plan, receipt, review):
    """These two specific revisions were recorded as full-file SHA-256 digests."""
    return dict(matches_submission=digest(plan) == receipt["source_revision"],
                matches_review=digest(plan) == review["revision"],
                quotation_present=review["passage"].encode() in plan)


def expected_finding(finding, views):
    result = dict(finding, relation=None)
    if "basis" in result:
        revision, event = result["basis"]
        require(views[event]["revision"] == revision, "wrong review basis")
        result["basis"] = views[event]["pin"]
    if "retained" in result:
        result["evidence"] = {"retained": result.pop("retained"), "sha256": result["source_revision"]}
    return result


def check_view(view, receipts, findings, claims):
    """Compare the current reading to the submitted material, not just an earlier read."""
    require(view["next_cursor"] is None, "expected a complete view")
    require(len(view["threads"]) == len(receipts), "wrong thread count")
    actual = {}
    for thread in view["threads"]:
        note = thread["original"]
        require(not thread["replies"], "unexpected reply")
        n = note["event"]
        require(note["receipt"] == receipts.get(n), f"wrong receipt at {n}")
        actual[n] = note["finding"]
    require(actual == findings, "view differs from the submitted findings")
    require({k: v["change"] for k, v in view["claims"].items()} == claims,
            "view differs from the published readings")


def replay(client, schema, events, versions, files):
    """Only write to a new temporary local store. Keep historical locators as data."""
    client.identify(schema)
    project = client.run("project", "create", "handoff")["id"]
    home = client.home

    def run(*args):
        return client.project(project, *args)

    receipts, views, findings, claims = {}, {}, {}, {}
    plan = home.parent / PLAN
    plan.parent.mkdir()
    plan.write_bytes(versions[0])
    # The last two reviews use the proposed decision and link fields.
    timeline = events if schema == 4 else events[:9]
    for row in timeline:
        n = row["event"]
        if n == 6:
            plan.write_bytes(versions[1])
            cited, = (e for e in row["change"]["evidence"] if e["source"] == PLAN)
            require(cited["revision"] == digest(plan.read_bytes()),
                    "review does not identify the current plan")
        if "finding" in row:
            f = row["finding"]
            args = ["note", f["note"], "--source", f["source"], "--revision", f["source_revision"]]
            findings[n] = expected_finding(f, views)
            if "basis" in f:
                args.extend(["--basis", findings[n]["basis"]])
            if f.get("retained"):
                file = home / f"input-{n}"
                file.write_bytes(files[n])
                args.extend(["--retain", file])
            elif "retained" in f:
                args.extend(["--sha256", f["source_revision"]])
            result = run(*args)
            require(result["finding"] == findings[n], f"wrong finding at {n}")
            receipts[n] = result["receipt"]
        else:
            change = dict(deepcopy(row["change"]), project=project)
            for item in change["inputs"]:
                item["receipt"] = receipts[item["receipt"]]
            request = home / "review.json"
            request.write_text(json.dumps(change), encoding="utf-8")
            preview = run("preview", str(request))
            result = run("publish", str(request), "--digest", preview["digest"])
            require(result["change"] == change, "publication differs from the case")
            claims[change["claim"]["id"]] = change
        require(result["event"] == n, "event order changed")
        if n in (5, 6, 9, 12):
            view = views[n] = run("view")
            require(view["through"] == n, "different cutoff")
            check_view(view, receipts, findings, claims)
        if n == 6:
            plan.write_bytes(versions[2])
            require(run("view") == views[6], "a file edit changed the project view")
            require(run("evidence", receipts[3])["content"].encode() == versions[0],
                    "the first receipt should still return the proposal")
    for n, view in views.items():
        require(run("view", "--at", view["pin"]) == view, f"history changed at {n}")
    for n in (4, 5):
        require(run("evidence", receipts[n])["content"].encode() == files[n],
                f"wrong retained report at {n}")
    if schema == 4:
        hits = [run("find", "--source", PLAN, "--at", v["pin"])["ids"] for v in (views[5], views[6], views[9])]
        require(hits == [[], ["coordination"], []], "check source lookup at events 5, 6, 9")
        print("Reviewed source lookup at 5, 6, 9:", hits)
        require(run("find", "--source", "board/84.md", "--at", views[9]["pin"])["ids"] ==
                ["coordination"], "decision was cited via the issue")
        require(run("find", PLAN, "--at", views[9]["pin"])["ids"] == ["coordination"],
                "the plan is still mentioned even when it is no longer a cited source")
        for term in ("399fda2", "0ac234b", "independent fixture anchor"):
            require(run("find", term, "--at", views[6]["pin"])["ids"] == ["coordination"],
                    f"the reviewed reason for {term} was missed")
        latest = views[12]["pin"]
        trace = run("trace", "coordination", "--at", latest)
        route, = trace["outgoing"]
        require(route["link"]["target"] == "candidate-validation" and
                route["link"]["revision"] == 4 and not route["target_changed"],
                "wrong target for the local comparison")
        require(run("evidence", receipts[10], "--at", latest)["content"].encode() == files[10],
                "candidate decision does not match its source")
    print(f"Verified {len(views)} views in {client.calls} local calls.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", nargs="?", type=Path, help="trusted schema 3 or 4 executable")
    parser.add_argument("--schema", type=int, choices=(3, 4), default=3,
                        help="choose the pinned main (3) or #99 (4) build")
    args = parser.parse_args()
    events, versions, files, review = load_records()
    for label, plan in zip(("submitted", "reviewed", "decided"), versions):
        print(label, compare(plan, events[2]["finding"], review))
    for event in (6, 9, 12):
        print(f"Archived next step at event {event}:", events[event - 1]["change"]["next"])
    if args.binary:
        with TemporaryDirectory() as tmp:
            replay(Client(args.binary, Path(tmp).resolve() / "store"), args.schema, events, versions, files)


if __name__ == "__main__":
    main()
