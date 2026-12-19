"""Read two disposable export directories and vary only the proposed reasoning in memory."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import loop
import project


def inspect(root, state):
    work = json.loads((root / "work.json").read_text())
    items = loop.schedule(work)[0]
    facts = project.observations(root, state)
    result = project.derive(state, facts, items, [])
    selected = next(row for row in result["rows"] if row["id"] == "challenge")
    return {"facts": len(facts),
            "changed": [k for k, v in facts.items() if v["status"] != "unchanged"],
            "basis": len(selected["basis"]), "needs_check": selected["stale"],
            "kind": selected["kind"], "advice": selected["action"]}


def digest(root, filename):
    return hashlib.sha256((root / filename).read_bytes()).hexdigest()


def exercise(full, absent):
    state = project.load(full)
    held = {file: digest(full, file) for file in ["project.py", "loop.py", "project.json", "NEXT.md"]}
    result = {"input": held, "as_seen": inspect(full, state),
              "earlier_view_without_study": inspect(absent, state)}
    goal = state["commitments"]["challenge"]
    for name, source, observed in [
        ("callerStudy", "README.md", "All twelve participants wrote a check for a mode their assigned callers reached."),
        ("callerReplays", "broker.txt", "The archive records the stock, relevant, unrelated and equivalent variants."),
    ]:
        path = "experiments/replay/pilot/callers/" + source
        state["facts"][name] = {"source": path, "observed": observed,
                                "sha256": project.fingerprint(full, path)}
        goal["basis"].append(name)
    result["linked_only"] = inspect(full, state)
    goal.update(
        assessment="The named-caller comparison was attempted under #85. It left the deployed caller unresolved.",
        gap="An omitted mode was found in test automation. A deployed use remains unestablished.",
        step="Reopen the caller comparison only for a materially different use or unsupported decision."
    )
    result["interpreted"] = inspect(full, state)
    result["if_study_withdrawn"] = inspect(absent, state)
    if held != {file: digest(full, file) for file in held}:
        raise ValueError("unexpected input change")
    return result


if __name__ == "__main__":
    print(json.dumps(exercise(Path(sys.argv[1]), Path(sys.argv[2])), indent=2))
