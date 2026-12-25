"""Reconstruct a local decision from pinned public source, without running it.

The visits, assessment and delivery route are supplied for this replay.
"""
import argparse
import json
from pathlib import Path
import sys
import tempfile

from replay import ORIGINAL, REPAIRED, LATER, MOVED

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import intake
import caller_review


# Synthetic scan times, not observations of anyone's actual workflow.
VISITS = [
    (ORIGINAL, "2024-11-03T02:00:00Z",
     "Original callers fail against Click 0e0c003. Dropping the argument passes there.",
     "The simple edit loses stderr on the supported 8.1.3 floor. The control passes.",
     "Flask CLI reviewer, check both versions before accepting a patch."),
    (REPAIRED, "2024-11-07T20:00:00Z",
     "Keep the fallback. All four checks pass on 0e0c003 and 8.1.3.",
     "Three literal matches remain. The exception handlers now retry without the argument.",
     "At the Click release, the CLI reviewer should recheck both ends. No repeat request."),
    (LATER, "2025-05-10T22:20:00Z",
     "Keep the fallback. Four pass on both Click 8.2.0 and 8.1.3.",
     "The new release alone also accepts the constructor without the argument.",
     "On a dependency change, verify the support floor before simplifying the tests."),
    (MOVED, "2025-05-13T16:00:00Z",
     "Keep the fallback. Update the minimum-version reference to pyproject.toml line 207.",
     "The requirements file is gone. The floor remains 8.1.3 and both versions pass.",
     "CLI reviewer, revisit when the floor or stream contract changes."),
]


def visit(state, app, lib, plan, index, pin, checked, finding, counter, reminder):
    url = plan["consumer"]
    activity = dict(checked=checked, items={"default " + url: ["main", pin, None], "heads main": pin})
    old = intake.read(state / "reviewed.json") if index else {}
    batch = intake.scan(state, old, activity, app, ORIGINAL, None, url)
    select = {"resume": plan["id"]} if index else {"start": plan}
    draft = caller_review.draft(state, app, lib, **select)
    evidence = draft["evidence"]
    paths = evidence["constraints"][pin]["hits"]
    intake.check(len(evidence["sites"]) == len(evidence["later_sites"]) == 3, "Call count")
    intake.check(len(evidence["tests"]) == 3, "Test count")
    intake.check(all(bool(t["handlers"]) == bool(index) for t in evidence["tests"]), "Handlers")
    if pin == MOVED:
        intake.check("requirements/tests-min.in" not in paths and 207 in paths["pyproject.toml"],
                     "Expected relocated floor")
        intake.check("requirements/tests-min.in" in draft["previous"]["changed_paths"],
                     "Missing change to the earlier source")
    else:
        intake.check(paths["requirements/tests-min.in"] == [5], "Expected original floor")
    if index:
        intake.check(batch["resume_caller_reviews"] == [plan["id"]]
                     and batch["still_owed"][plan["id"]] == VISITS[index-1][-1]
                     and draft["previous"]["assessment"]["finding"] == VISITS[index-1][2],
                     "Previous decision did not reach the next visit")

    response = dict(draft, assessment=dict(finding=finding, counterevidence=counter, next_check=reminder))
    # Re-read independently, as --record would do in another process.
    current = caller_review.draft(state, app, lib, **select)
    caller_review.record(state, current, response, "Replay scoped to CLI stream tests. " + finding)
    source_bytes = sum(v["bytes"] for group in ("coverage", "constraints")
                       for v in evidence[group].values())
    print(pin[:7], len(batch["commits"]), "commits,", source_bytes, "input bytes per reading,",
          len((json.dumps(draft, indent=2) + "\n").encode()), "draft bytes")
    if index:
        print("  Received", batch["still_owed"][plan["id"]])
    print("  Kept", finding, reminder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("flask")
    parser.add_argument("click")
    args = parser.parse_args()
    plan = intake.read(Path(__file__).with_name("plan.json"))
    with tempfile.TemporaryDirectory() as directory:
        for i, row in enumerate(VISITS):
            visit(Path(directory), args.flask, args.click, plan, i, *row)


if __name__ == "__main__":
    main()
